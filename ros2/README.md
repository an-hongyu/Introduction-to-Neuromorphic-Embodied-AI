# LiDAR → LIF events → Gazebo motion

This first ROS project closes the loop from a real Gazebo GPU LiDAR message to a
physics-simulated differential-drive robot. It reuses the book's Lab 3 distance-to-rate
equation and LIF parameters. The controller reads only the forward LiDAR ray and
the simulation clock. Odometry is observed separately for evaluation; it never
enters the encoder or motor policy.

The controller is reactive and has no learned synapses, camera, IMU, place cells,
or Nengo dependency. The nine-ray sensor supplies one selected center ray to the
neuron. This deliberately small first experiment is not a general collision
avoidance system.

## Validation status

The pure Python equation, event-window, failure-recovery, and acceptance tests
run locally without ROS. The `ROS 2 closed-loop validation` workflow separately
builds and runs the actual world in ROS 2 Jazzy / Gazebo Harmonic. Treat the ROS
runtime as validated only when that workflow is green for the source revision
you are using; the measured results are its `ros2-closed-loop-evidence` artifact.
The run's `validation.json` must contain `"passed": true`.

## Run on Ubuntu 24.04

Install ROS 2 Jazzy using the
[official Ubuntu installation guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html),
then install the bridge, simulator, build tools, and software-rendering libraries:

```bash
sudo apt-get update
sudo apt-get install ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge \
  python3-colcon-common-extensions python3-pytest \
  libegl1 libegl-mesa0 libgl1-mesa-dri
```

From the repository root:

```bash
PYTHONPATH=ros2/neai_lidar_loop python3 -m unittest discover \
  -s ros2/neai_lidar_loop/test -v
bash ros2/run_closed_loop.sh "$PWD/_build/ros2-closed-loop/baseline"
```

The runner builds the package in a temporary workspace, starts a fresh world,
executes the acceptance protocol, saves the evidence, and stops its ROS/Gazebo
processes. A failed check returns a nonzero exit status and retains its logs.
It runs 30 **simulation seconds** after the first telemetry message, with a
180-second wall-clock timeout for missing or stalled simulation data.

## Run in the supplied container

From the repository root, with Docker available:

```bash
docker build -f ros2/Dockerfile \
  --build-arg SOURCE_COMMIT="$(git rev-parse HEAD)" -t neai-lidar-loop .
mkdir -p _build/ros2-closed-loop/container
docker run --rm --shm-size=1g \
  -v "$PWD/_build/ros2-closed-loop/container:/output" neai-lidar-loop
```

The official `ros:jazzy-ros-base-noble` tag and apt packages are mutable supported
distribution baselines, not a digest-pinned image. Every run records its source
commit and all installed Debian package versions in `software-versions.txt`.
The container uses OGRE2/EGL with Mesa software rendering, so no desktop or host
GPU is required by the configured headless path. Actual sensor frames are a
required acceptance check; launching the simulator process alone cannot pass.

## Manual build and launch

To keep the workspace for inspection instead of using the temporary runner:

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p _build/ros2-workspace
colcon --log-base _build/ros2-workspace/log build \
  --base-paths ros2/neai_lidar_loop \
  --build-base _build/ros2-workspace/build \
  --install-base _build/ros2-workspace/install
source _build/ros2-workspace/install/setup.bash
LIBGL_ALWAYS_SOFTWARE=1 EGL_PLATFORM=surfaceless \
  ros2 launch neai_lidar_loop closed_loop.launch.py
```

In another sourced terminal, run the same acceptance protocol:

```bash
ros2 run neai_lidar_loop validate_closed_loop --ros-args \
  -p use_sim_time:=true -p "output_dir:=$PWD/_build/ros2-closed-loop/manual"
```

For a desktop Gazebo window, launch with `headless:=false`. Manual validation
does not create the runner's software manifest or launch log; use the runner for
a complete saved experiment. A model parameter comparison requires a fresh run:
edit a `Parameters` default in `model.py`, rebuild, and restart. Dynamic parameter
updates are not applied to the running model.

## Signal path and equations

| Signal | Type and use |
| --- | --- |
| `/clock` | Gazebo simulation time → ROS clock |
| `/scan_raw` | Bridged `sensor_msgs/LaserScan`, 20 Hz, nine rays over ±0.2 rad |
| `/scan` | The same messages forwarded by a controllable transport gate |
| `/neural_state` | `std_msgs/String` JSON with actual parameters, voltage, new event times, rolling count, mode, and command |
| `/cmd_vel` | `geometry_msgs/Twist` → Gazebo DiffDrive |
| `/odom` | `nav_msgs/Odometry` → evaluator and experiment log only |
| `/scan_gate/enabled` | `std_srvs/SetBool`, forwards or drops actual scan messages |

The world uses local primitive geometry: walls with inner faces at x = −2 and
4 m, y = −3 and 3 m; the robot starts at (0, 0), facing +x. The scan frame is
`base_scan`; odometry uses `odom` and child `base_link`.

For a finite center ray in 0.08–5 m, the Lab 3 target is

\[
f(d)=5+45(1-d/5)\;\mathrm{Hz},\qquad
I(f)=\frac{g_L(V_{\mathrm{th}}-V_{\mathrm{rest}})}
{1-\exp[-(1/f-t_{\mathrm{ref}})/\tau_m]}.
\]

The parameters are τ = 20 ms, g = 10 nS, rest/reset = −65 mV, threshold = −50 mV,
and refractory time = 2 ms. The ROS update interval is 10 ms; passive membrane
evolution and within-step threshold crossings are calculated in at most 1 ms
steps. Thus the policy uses actual threshold events, not the target rate as a
substitute for event counting.

A complete 0.5 s event window is required before movement. With at least 17
events, the robot turns left at 0.8 rad/s with zero forward command. It resumes
forward motion at 0.25 m/s when the count falls to at most 13. Missing, nonfinite,
out-of-range, or future-stamped center observations stop the command. Scans older
than 0.25 s stop the command and clear the neuron and rolling event history.
Fresh data must fill a new window before motion resumes. Clock rewinds also
clear the old sensor epoch so a new correctly stamped stream can recover.

## Measured acceptance and saved results

The validator closes the scan gate at 20 s and reopens it at 22 s, relative to
the first neural telemetry. It independently subscribes to LiDAR, actual
`/cmd_vel`, and odometry. The required checks include:

- At least 100 raw, forwarded, and valid forward sensor frames; at least 400
  telemetry rows and 100 emitted LIF events.
- Logged current/rate values agree with the Lab 3 equations, event counts reach
  the turn threshold, and published commands remain at configured bounds.
- Odometry records more than 1.5 m traveled and 0.35 rad accumulated turning;
  minimum observed forward clearance remains above 0.4 m.
- Throughout the outage after the stale timeout plus 0.15 s transport allowance,
  both the controller state and independently observed commands are zero.
- After settling, measured outage motion is below 0.04 m, linear speed below
  0.04 m/s, and angular speed below 0.08 rad/s.
- After reopening and warming up, odometry records more than 0.2 m of renewed
  travel.

The pure acceptance tests intentionally inject false commands, missing sensor
frames, missing motion, and a missing outage to verify that those cases fail.
Those synthetic fixtures never feed the actual ROS validation run.

| Output | Contents |
| --- | --- |
| `experiment.json` | `neai.experiment.v1` envelope with source/configuration/protocol, full neural telemetry, odometry, validation, and limitations |
| `telemetry.csv` | Time-aligned logged neural state, actual subscribed commands, and latest odometry sample |
| `validation.json` | Every acceptance check, numeric metrics, frame counts, and actual gate timestamps |
| `software-versions.txt` | Source commit, runtime settings, Python version, installed Debian package versions |
| `launch.log` | Gazebo, bridge, gate, and neural-node output |
| `validation.log` | Evaluator output and measured acceptance summary |
| `build.log` | Package build output |

Odometry here is Gazebo DiffDrive wheel odometry, not independent motion-capture
ground truth. A single ray and this room do not prove collision avoidance in
other scenes. No artificial sensor noise is enabled; exact physical trajectories
can still vary with simulator/package versions and scheduling.

## Primary implementation references

- [Gazebo Harmonic: headless OGRE2/EGL rendering](https://gazebosim.org/api/sim/8/headless_rendering.html).
- [Gazebo Harmonic: GPU LiDAR sensor configuration](https://gazebosim.org/docs/harmonic/sensors/).
- [Gazebo Harmonic: differential-drive robot tutorial](https://gazebosim.org/docs/harmonic/moving_robot/).
- [Gazebo Sim 8 DiffDrive system parameters](https://gazebosim.org/api/sim/8/classgz_1_1sim_1_1systems_1_1DiffDrive.html).
- [ROS–Gazebo bridge, official Jazzy source and YAML configuration](https://github.com/gazebosim/ros_gz/blob/jazzy/ros_gz_bridge/README.md).
- [Official ROS image tag definitions](https://github.com/docker-library/official-images/blob/master/library/ros).
