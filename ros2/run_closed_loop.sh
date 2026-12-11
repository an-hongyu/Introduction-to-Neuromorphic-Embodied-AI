#!/usr/bin/env bash
# Build and validate a fresh ROS 2 Jazzy / Gazebo Harmonic experiment.
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
output_dir="${1:-$project_dir/_build/ros2-closed-loop}"
mkdir -p -- "$output_dir"
output_dir="$(cd -- "$output_dir" && pwd)"
if [[ ! -f /opt/ros/jazzy/setup.bash ]]; then
  echo 'ROS 2 Jazzy is required. See ros2/README.md or use ros2/Dockerfile.' >&2
  exit 2
fi
set +u
source /opt/ros/jazzy/setup.bash
set -u
for executable in colcon gz ros2; do
  if ! command -v "$executable" >/dev/null; then
    echo "Missing required executable: $executable. See ros2/README.md." >&2
    exit 2
  fi
done

workspace_dir="$(mktemp -d /tmp/neai-closed-loop.XXXXXXXX)"
launch_pid=''
cleanup() {
  if [[ -n "$launch_pid" ]]; then
    kill -INT -- "-$launch_pid" 2>/dev/null || true
    for attempt in {1..30}; do
      if ! kill -0 "$launch_pid" 2>/dev/null; then break; fi
      sleep .1
    done
    kill -TERM -- "-$launch_pid" 2>/dev/null || true
    wait "$launch_pid" 2>/dev/null || true
  fi
  rm -rf -- "$workspace_dir"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

export LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-1}"
export EGL_PLATFORM="${EGL_PLATFORM:-surfaceless}"
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-42}"
export NEAI_SOURCE_COMMIT="${NEAI_SOURCE_COMMIT:-${GITHUB_SHA:-}}"
if command -v git >/dev/null && git -C "$project_dir" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  NEAI_SOURCE_COMMIT="$(git -C "$project_dir" rev-parse HEAD)"
  export NEAI_SOURCE_COMMIT
fi
{
  echo "source_commit=$NEAI_SOURCE_COMMIT"
  echo "ROS_DISTRO=$ROS_DISTRO"
  echo "LIBGL_ALWAYS_SOFTWARE=$LIBGL_ALWAYS_SOFTWARE"
  echo "EGL_PLATFORM=$EGL_PLATFORM"
  python3 --version
  dpkg-query -W -f='${Package} ${Version}\n' | sort
} > "$output_dir/software-versions.txt"
python3 - "$output_dir/software-versions.txt" <<'PY'
from pathlib import Path
import sys
for line in Path(sys.argv[1]).read_text().splitlines():
    if '=' in line or line.startswith(('Python ', 'ros-jazzy-ros-gz', 'libegl', 'libgl1-mesa')) or (line.startswith('ros-jazzy-gz-') and '-vendor ' in line):
        print(line, flush=True)
PY

colcon --log-base "$workspace_dir/log" build \
  --base-paths "$project_dir/ros2/neai_lidar_loop" \
  --build-base "$workspace_dir/build" --install-base "$workspace_dir/install" \
  --event-handlers console_direct+ > "$output_dir/build.log" 2>&1
set +u
source "$workspace_dir/install/setup.bash"
set -u

setsid ros2 launch neai_lidar_loop closed_loop.launch.py \
  headless:=true > "$output_dir/launch.log" 2>&1 &
launch_pid=$!
ros2 run neai_lidar_loop validate_closed_loop --ros-args \
  -p use_sim_time:=true -p "output_dir:=$output_dir" 2>&1 | tee "$output_dir/validation.log"
cat "$output_dir/validation.json"
echo "Experiment and validation records: $output_dir"
