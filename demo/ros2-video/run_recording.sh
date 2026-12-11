#!/usr/bin/env bash
# Recording-only wrapper. Never edits the textbook checkout.
set -euo pipefail
repository_dir="$(cd -- "${1:?Pass the textbook checkout}" && pwd)"
output_arg="${2:?Pass a fresh output directory}"
helpers_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p -- "$output_arg"
output_dir="$(cd -- "$output_arg" && pwd)"
if [[ -e "$output_dir/camera-frames.csv" ]]; then
  echo 'Use a fresh output directory to keep camera/telemetry runs separate.' >&2
  exit 2
fi
set +u
source /opt/ros/jazzy/setup.bash
set -u
for program in colcon ros2 gz ffmpeg ffprobe setsid; do command -v "$program" >/dev/null; done
export LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-1}"
export EGL_PLATFORM="${EGL_PLATFORM:-surfaceless}"
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-43}"
if [[ -n "${GITHUB_SHA:-}" ]]; then
  NEAI_SOURCE_COMMIT="$GITHUB_SHA"
else
  NEAI_SOURCE_COMMIT="$(git -C "$repository_dir" rev-parse HEAD)"
fi
export NEAI_SOURCE_COMMIT
export NEAI_RECORDING_RUNTIME="$output_dir/runtime"
workspace_dir="$(mktemp -d /tmp/neai-gazebo-video.XXXXXXXX)"
camera_pid=''
launch_pid=''
validator_pid=''

cleanup() {
  touch "$output_dir/stop-camera-recording"
  if [[ -n "$camera_pid" ]] && kill -0 "$camera_pid" 2>/dev/null; then
    kill -INT -- "-$camera_pid" 2>/dev/null || true
    # The recorder encodes the captured frames even when validation failed.
    for attempt in {1..550}; do
      if ! kill -0 "$camera_pid" 2>/dev/null; then break; fi
      sleep .1
    done
    kill -TERM -- "-$camera_pid" 2>/dev/null || true
  fi
  for pid in "$validator_pid" "$launch_pid"; do
    if [[ -n "$pid" ]]; then kill -INT -- "-$pid" 2>/dev/null || true; fi
  done
  for attempt in {1..30}; do
    if [[ -z "$launch_pid" ]] || ! kill -0 "$launch_pid" 2>/dev/null; then break; fi
    sleep .1
  done
  for pid in "$validator_pid" "$launch_pid"; do
    if [[ -n "$pid" ]]; then kill -TERM -- "-$pid" 2>/dev/null || true; fi
  done
  rm -rf -- "$workspace_dir"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

python3 "$helpers_dir/prepare_recording.py" "$repository_dir" "$output_dir"
{
  echo "recording_branch_commit=$NEAI_SOURCE_COMMIT"
  echo 'base_textbook_commit=51b4d23e78bb825599a75991da06ddd22dc5d116'
  echo "ROS_DISTRO=$ROS_DISTRO"
  python3 --version
  ffmpeg -version
  dpkg-query -W -f='${Package} ${Version}\n' | sort
} > "$output_dir/software-versions.txt"
colcon --log-base "$workspace_dir/log" build \
  --base-paths "$repository_dir/ros2/neai_lidar_loop" \
  --build-base "$workspace_dir/build" --install-base "$workspace_dir/install" \
  --event-handlers console_direct+ > "$output_dir/build.log" 2>&1
set +u
source "$workspace_dir/install/setup.bash"
set -u
installed_world="$(python3 -c 'from ament_index_python.packages import get_package_share_directory; from pathlib import Path; print(Path(get_package_share_directory("neai_lidar_loop")) / "worlds" / "closed_loop.sdf")')"
# Default colcon copies data files; refuse a surprising symlink into source.
python3 - "$installed_world" "$repository_dir" <<'PY'
from pathlib import Path
import sys
world, repository = map(lambda value: Path(value).resolve(), sys.argv[1:])
assert not world.is_relative_to(repository), 'Refusing to alter a source-tree SDF.'
PY
cp -- "$output_dir/runtime/closed_loop.sdf" "$installed_world"
export NEAI_RECORDING_WORLD="$installed_world"

setsid python3 "$helpers_dir/record_camera.py" "$output_dir" > "$output_dir/camera.log" 2>&1 &
camera_pid=$!
for attempt in {1..100}; do
  if [[ -f "$output_dir/camera-recorder-ready" ]]; then break; fi
  if ! kill -0 "$camera_pid" 2>/dev/null; then cat "$output_dir/camera.log"; exit 1; fi
  sleep .1
done
[[ -f "$output_dir/camera-recorder-ready" ]]

setsid ros2 run neai_lidar_loop validate_closed_loop --ros-args \
  -p use_sim_time:=true -p "output_dir:=$output_dir" > "$output_dir/validation.log" 2>&1 &
validator_pid=$!
setsid python3 "$helpers_dir/recording_launch.py" > "$output_dir/launch.log" 2>&1 &
launch_pid=$!

ready=false
for attempt in {1..40}; do
  nodes="$(ros2 node list 2>/dev/null || true)"
  services="$(gz service -l 2>/dev/null || true)"
  if [[ -f "$output_dir/camera-bridge-connected" && "$nodes" == *'/neural_controller'* && "$nodes" == *'/scan_gate'* && "$nodes" == *'/closed_loop_validator'* && "$services" == *'/world/neai_closed_loop/control'* ]]; then
    ready=true
    break
  fi
  if ! kill -0 "$launch_pid" 2>/dev/null; then cat "$output_dir/launch.log"; exit 1; fi
  sleep .25
done
if [[ "$ready" != true ]]; then echo 'Recorder/ROS/Gazebo readiness failed before unpause.' >&2; exit 1; fi
gz service -s /world/neai_closed_loop/control --reqtype gz.msgs.WorldControl \
  --reptype gz.msgs.Boolean --timeout 5000 --req 'pause: false' | tee "$output_dir/unpause.log"

set +e
wait "$validator_pid"
validation_status=$?
validator_pid=''
gz service -s /world/neai_closed_loop/control --reqtype gz.msgs.WorldControl \
  --reptype gz.msgs.Boolean --timeout 3000 --req 'pause: true' > "$output_dir/pause.log" 2>&1
touch "$output_dir/stop-camera-recording"
wait "$camera_pid"
camera_status=$?
camera_pid=''
cat "$output_dir/validation.log"
cat "$output_dir/camera.log"
python3 "$helpers_dir/finalize_recording.py" "$repository_dir" "$output_dir"
summary_status=$?
set -e
if (( validation_status || camera_status || summary_status )); then
  echo "Recording preserved; validation=$validation_status camera=$camera_status evidence=$summary_status" >&2
  exit 1
fi
echo "Actual Gazebo camera recording and measured evidence saved to $output_dir"
