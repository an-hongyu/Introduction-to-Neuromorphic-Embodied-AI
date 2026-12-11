---
title: "ROS 2 Project · LiDAR-to-LIF Closed Loop"
---

(ros2-lidar-loop)=
# ROS 2 Project · LiDAR-to-LIF Closed Loop

This companion to [Chapter 8](09-nengo-ros-gazebo.md) connects the one-beam calculation in [Lab 3](../notebooks/lidar_encoding.ipynb) to a moving robot in Gazebo. A simulated laser supplies a distance, that distance supplies current to a LIF neuron, emitted events select a velocity command, and the resulting motion changes the next laser measurement. Odometry records whether the simulated robot actually moved as commanded.

> **Validation and evidence.** The repository supplies the ROS package, room, launch configuration, and automated acceptance procedure described here. The [ROS 2/Gazebo acceptance workflow](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/actions/workflows/ros2-closed-loop.yml) identifies the tested revision, job result, and saved artifacts. Assess an integrated run from its `validation.json`, telemetry, software versions, and logs. Numerical model checks establish a separate part of that evidence; every claim about robot motion needs the matching measured response.

The project implements one bounded obstacle-response experiment. It has no learned policy or spatial-cell network. It uses the physical-unit LIF equations directly in a small ROS node, so Nengo is not a dependency of this controller. Chapter 8.2's normalized Nengo example remains a separate exercise.

(ros2-lidar-prerequisites)=
## 1. Preparation and environment

Complete Lab 1, Lab 3, and Chapter 7's `LaserScan` discussion first. You should be able to convert seconds, metres, millivolts, picoamperes, and hertz; explain threshold/reset/refractory behavior; and distinguish a velocity command from a measured displacement. Basic ROS topic and terminal use is helpful.

The fixed teaching profile is **Ubuntu 24.04, ROS 2 Jazzy, and Gazebo Harmonic**. This remains an officially supported ROS/Gazebo pairing [[1]](#ros-loop-ref-1). Record the installed package versions; the distribution names alone do not pin every package revision. Use a matching Ubuntu environment rather than mixing installation commands from different ROS distributions.

After installing ROS 2 Jazzy from its official Ubuntu installation instructions [[2]](#ros-loop-ref-2) and enabling the ROS package repository, install the integration, build, and headless-rendering dependencies used by this project:

```bash
sudo apt-get install ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge \
  python3-colcon-common-extensions python3-pytest \
  libegl1 libegl-mesa0 libgl1-mesa-dri
```

The project source is in `ros2/neai_lidar_loop`. The package uses ROS messages and Python's standard library for the neural model and logging. It does not require the notebook's NumPy, Matplotlib, or Nengo environment to run the controller. The headless wrapper defaults to software rendering with `LIBGL_ALWAYS_SOFTWARE=1` and `EGL_PLATFORM=surfaceless`; it does not require an X display.

(ros2-lidar-loop-contract)=
## 2. The closed-loop contract

```{mermaid}
flowchart TD
    W["Gazebo room and robot"] --> S["LaserScan bridge and gate"]
    S --> N["Forward range and LIF state"]
    N --> C["Event-window controller"]
    C -->|cmd_vel| W
    W -->|odom| L["Acceptance log"]
    N -->|neural_state| L
    C -->|command| L
```

The robot starts near $(x,y)=(0,0)$, facing the room's forward wall. The wall's inner face is at $x=4$ m, the side walls are at $y=\pm3$ m, and the back wall is at $x=-2$ m. These dimensions define the simulated scene. The encoder obtains its input from the actual laser message; it never computes distance by subtracting the robot's known position from the wall coordinate.

| Interface | Type | Role and units |
|---|---|---|
| `/scan_raw` | `sensor_msgs/msg/LaserScan` | Gazebo sensor data delivered through `ros_gz_bridge`; ranges in m and angles in rad |
| `/scan` | `sensor_msgs/msg/LaserScan` | The same message after the test gate; the controller's only sensor input |
| `/clock` | `rosgraph_msgs/msg/Clock` | Simulation time for nodes using `use_sim_time` |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Forward `linear.x` in m/s and yaw `angular.z` in rad/s |
| `/neural_state` | `std_msgs/msg/String` | JSON telemetry: range, scan age, current, membrane voltage, events, controller mode, and command |
| `/odom` | `nav_msgs/msg/Odometry` | Measured simulator response for the validator; not an input to the encoder or controller |
| `/scan_gate/enabled` | `std_srvs/srv/SetBool` service | Enables or suppresses forwarding of real scan messages for the outage test |

The feedback used for control is **motion changing the next scan**. The separate odometry record checks that the simulator responded. ROS odometry reports pose in `header.frame_id` and velocity in `child_frame_id` [[3]](#ros-loop-ref-3). The supplied world uses `odom` and `base_link`, respectively. This is the Gazebo differential-drive system's odometry, not an independent motion-capture measurement.

### Select one valid forward ray

For a scan with minimum angle $\alpha_{\min}$ and angular increment $\Delta\alpha$, the controller selects the sample nearest zero bearing. ROS defines zero bearing along the sensor's positive $x$ axis, with positive angles about $+z$ [[4]](#ros-loop-ref-4). The supplied sensor is mounted facing the robot's forward direction.

The supplied sensor produces nine horizontal rays from −0.2 to +0.2 rad at 20 scans/s; only its central ray enters this controller. The selected sample must be finite, within the message's declared range limits, and within the model's **0.08–5 m** range. A missing or invalid forward ray stops the controller even if adjacent rays are valid. It is not replaced by a nearby ray, the smallest range in the whole scan, or an invented measurement at maximum range. This is the one-beam experiment; Chapter 7 and Lab 9 separately teach sector aggregation and nearest-boundary responses.

(ros2-lidar-neural-model)=
## 3. Reuse Lab 3's distance-to-current calculation

For valid forward range $d$, the chosen steady firing-rate target is

$$
r(d)=5+45\left(1-\frac{d}{5\ \mathrm{m}}\right)\ \mathrm{Hz}.
$$

This is the teaching calibration from Lab 3. To produce it with a LIF neuron, first solve for the charging time $T_c$ and steady membrane voltage $V_\infty$:

$$
T_c=\frac{1}{r(d)}-\tau_{\mathrm{ref}},\qquad
V_\infty=V_{\mathrm{reset}}+
\frac{V_{\mathrm{th}}-V_{\mathrm{reset}}}{1-\exp(-T_c/\tau_m)},\qquad
I=g_L(V_\infty-E_L).
$$

The node then integrates the membrane dynamics and emits threshold events:

$$
\tau_m\frac{dV}{dt}=-(V-E_L)+\frac{I}{g_L}.
$$

| Parameter | Value |
|---|---|
| Membrane time constant $\tau_m$ | 20 ms |
| Leak conductance $g_L$ | 10 nS |
| Rest and reset $E_L=V_{\mathrm{reset}}$ | −65 mV |
| Threshold $V_{\mathrm{th}}$ | −50 mV |
| Refractory period $\tau_{\mathrm{ref}}$ | 2 ms |
| Maximum neural integration step | 1 ms |
| Rolling event window | 0.5 s |

In the implementation, nS multiplied by mV gives pA. The passive membrane update is exponential, and a threshold crossing is located within an integration step. The neuron holds reset during the refractory period. A 10 ms ROS update advances the neural model through smaller steps; a sensor callback is not treated as one neural step.

As analytical checks, constant distances of 4, 2, and 1 m imply target rates of 14, 32, and 41 Hz and currents of approximately 154.81, 195.23, and 222.70 pA. These are predictions for held inputs, not measured outcomes from a robot run. The actual telemetry records events under the changing distance and the retained membrane state.

Lab 3's approach animation redraws independent constant-distance probes. Here, voltage, refractory state, and recent events persist during a valid moving trial. The current is recalculated as fresh range measurements arrive. This also differs from Chapter 7's separate affine distance-to-current model: use the same encoder equation and parameters when comparing results.

(ros2-lidar-controller)=
## 4. Turn, stop, and recover

Let $N(t)$ count emitted events in the preceding 0.5 s. After a complete fresh window has accumulated, the controller uses the following fixed rule:

| Condition | Controller mode | Velocity command |
|---|---|---|
| Fresh valid data; not turning; $N(t)<17$ | `forward` | 0.25 m/s forward, zero yaw rate |
| Fresh valid data; $N(t)\geq17$ | `turning` | Zero forward speed, +0.8 rad/s yaw rate |
| Already turning; $13<N(t)<17$ | Remain `turning` | Keep the turn command |
| Already turning; $N(t)\leq13$ | Return to `forward` | Resume the forward command |
| Startup or recovery has less than 0.5 s of fresh data | `warming_up` | Zero command |
| Missing/invalid required range or scan age above 0.25 s | `invalid_scan` or `stale_scan` | Zero command and reset recent neural state |
| Simulation time moves backward or jumps forward beyond the age bound | `clock_reset` | Zero command and reset recent neural state |

The separated turn/release thresholds create hysteresis. They prevent a single count near the boundary from repeatedly reversing the decision. The event-window duration also creates memory and delay: $17/0.5=34$ Hz is a useful count-rate scale, but it is not an exact distance threshold during motion. Finite event counts, initial charging, and recent ranges affect the transition.

After missing input, the neuron and event window are reset. Resuming valid scans must rebuild the full 0.5 s window before motion resumes. Scan age is computed from the message timestamp using simulation time; ROS's time design permits simulated time to pause or jump, so the time source and reset rule are part of the experiment [[5]](#ros-loop-ref-5).

(ros2-lidar-run)=
## 5. Run the headless acceptance experiment

From the repository root in the prepared Jazzy/Harmonic environment:

```bash
source /opt/ros/jazzy/setup.bash
bash ros2/run_closed_loop.sh "$PWD/_build/ros2-closed-loop/baseline"
```

The wrapper builds the `neai_lidar_loop` package, launches the simulator and ROS bridge, and runs the acceptance recorder. The package's launch entry point is `ros2 launch neai_lidar_loop closed_loop.launch.py`; the wrapper supplies the build environment and captures the logs needed for a reproducible headless run.

The run lasts 30 simulated seconds relative to its first telemetry sample. The validator disables scan forwarding at 20 s and restores it at 22 s. The laser continues to produce `/scan_raw` while the gate suppresses `/scan`, so this tests a missing input stream rather than a prerecorded distance sequence.

Read the saved checks together with the time series. The evidence should establish that:

1. Valid laser messages produce the stated current and emitted LIF events.
2. Forward commands correspond to measured translation; an event-triggered turn corresponds to measured yaw change.
3. Dropping scans causes a stale-input stop, with small measured motion after the stopping transient.
4. Restoring scans first rebuilds the neural window and then allows motion to resume.

The baseline acceptance requires more than 1.5 m of measured path, more than 0.35 rad of cumulative absolute yaw change, and valid forward ranges above 0.4 m. During the settled part of the outage, it requires less than 0.04 m of measured travel, linear speed below 0.04 m/s, and angular speed below 0.08 rad/s. The report also checks data quantity, actual emitted events, the logged current formula, command bounds, event-triggered turning, and fresh-data recovery. These are explicit teaching acceptance thresholds for this world; the single ray does not establish collision avoidance in arbitrary environments.

Do not infer robot displacement by integrating `/cmd_vel` alone. Contact, acceleration, and simulator dynamics can make commanded and observed motion differ. An assertion result without the matching telemetry is also insufficient to explain why a run failed or passed.

### Recorded reference run

The first headless acceptance run on December 11, 2026 passed all **13 integrated checks** [[6]](#ros-loop-ref-6). It used the same 30-second protocol and model described above. The archived report associates the run with PR head `0ac19d4` and the tested merge checkout `55ca7ce3`.

| Observed quantity | Reference-run result |
|---|---:|
| Raw / forwarded valid LiDAR frames | 601 / 561 |
| Neural telemetry rows / odometry samples | 3,004 / 1,502 |
| Traveled path from odometry | 5.689 m |
| Cumulative absolute yaw change | 2.610 rad |
| Minimum measured forward range | 1.868 m |
| Travel during the settled scan outage | 0.000 m |
| Travel after scan recovery | 1.632 m |

These are measurements from that simulator run, rounded for display; they are not universal targets for every platform or parameter setting. The exact [reference summary](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/ros2/reference-run-2026-12-11.json) retains the checks and timestamps. The workflow evidence includes the complete telemetry and software manifest. Compare a new run using the declared acceptance checks and explain any differences in timing or trajectory.

(ros2-lidar-artifacts)=
## 6. Saved artifacts and student submission

| Artifact in the chosen output directory | What to inspect |
|---|---|
| `telemetry.csv` | Neural updates joined to the latest observed command and odometry, retaining the odometry timestamp |
| `experiment.json` | The `neai.experiment.v1` record with configuration, protocol, results, and provenance |
| `validation.json` | Acceptance checks and their measured quantities |
| `software-versions.txt` | Installed software and package versions |
| `build.log` | Package build output and dependency errors |
| `launch.log` | Simulator, bridge, and node startup/runtime diagnostics |
| `validation.log` | Recorder and acceptance diagnostics |

Keep the complete output directory, including logs from a failed run. CSV rows retain the latest available odometry sample rather than interpolating it onto every neural update; use `odom_time_s` when assessing response timing. The JSON record also retains the odometry samples separately. Missing input, a valid zero spike count, and a failed acceptance check are different observations; do not replace one with another when making plots.

Submit the JSON record, acceptance report, and four aligned views: (1) forward range and scan age; (2) injected current and event count; (3) command and controller mode; and (4) odometry trajectory or yaw. Mark the 20–22 s input interruption. State whether the observed response supports each acceptance claim and identify any missing evidence.

For a parameter comparison, edit one default in `Parameters` in `ros2/neai_lidar_loop/neai_lidar_loop/model.py`, keep the world and outage protocol fixed, and rerun the wrapper with a new output directory. The wrapper rebuilds and restarts the node; changing a ROS parameter after the node has constructed its model does not update this implementation's model. Predict the effect before running. For example, a longer event window changes both the amount of history retained and the meaning of an unchanged count threshold; report both rather than attributing every change to a different neuron. A successful version of this exercise demonstrates a sensor–neuron–motor loop in this particular simulator. Learned association, mapping, physical-robot transfer, and neuromorphic-hardware performance need their own experiments.

## References

(ros-loop-ref-1)=
[1] Gazebo contributors, “Installing Gazebo with ROS,” *Gazebo Harmonic documentation*. [Online]. Available: [Supported ROS/Gazebo pairings](https://gazebosim.org/docs/harmonic/ros_installation/).

(ros-loop-ref-2)=
[2] ROS 2 contributors, “Ubuntu (deb packages),” *ROS 2 Jazzy documentation*. [Online]. Available: [Official installation guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html).

(ros-loop-ref-3)=
[3] ROS 2 contributors, “Odometry.msg,” *common_interfaces*, Jazzy branch. [Online]. Available: [Official message definition](https://github.com/ros2/common_interfaces/blob/jazzy/nav_msgs/msg/Odometry.msg).

(ros-loop-ref-4)=
[4] ROS 2 contributors, “LaserScan.msg,” *common_interfaces*, Jazzy branch. [Online]. Available: [Official message definition](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/LaserScan.msg).

(ros-loop-ref-5)=
[5] T. Foote, “Clock and Time,” *ROS 2 design*. [Online]. Available: [ROS time design](https://design.ros2.org/articles/clock_and_time.html).

(ros-loop-ref-6)=
[6] H. An, “ROS 2 closed-loop validation, run 48878650166,” *GitHub Actions*, Dec. 11, 2026. [Online]. Available: [Measured acceptance log and archived evidence](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/actions/runs/48878650166).
