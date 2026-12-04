---
title: "Chapter 6 · Inertial Sensing and Vibration Encoding"
---

(id-7-1-learning-objectives)=
## 6.1 Learning objectives

An inertial measurement unit (IMU) provides information about a robot's acceleration and rotation, but its readings also depend on sensor orientation, gravity, and measurement bias. This chapter introduces those measurements and shows how to build a causal vibration detector for the course's associative-learning robot. The vibration cue serves as the unconditioned stimulus (US) and must be detected from a sensor signal, not supplied as a hidden simulation flag.

By the end of this chapter, you should be able to:

- Distinguish acceleration, angular velocity, and orientation, including their units and sensor reference frames.
- Explain when gravity compensation or baseline calibration is needed for inertial measurements.
- Implement a causal vibration detector from accelerometer measurements.
- Calculate and interpret the latency introduced by the detector's analysis window.
- Explain how a detected vibration becomes an input cue for the robot's associative-learning experiment.

(id-7-2-what-does-an-imu-measure)=
## 6.2 What does an IMU measure?

An accelerometer measures specific force in its sensor frame. A common idealized model is $\mathbf f_b=\mathbf R_{wb}^{\top}(\mathbf a_w-\mathbf g_w)+\mathbf b+\boldsymbol\epsilon$, where $\mathbf R_{wb}$ rotates body-frame vectors into the world frame, $\mathbf a_w$ is translational acceleration, $\mathbf g_w$ is gravity, and $\mathbf b$ is bias. A stationary, upward-facing z axis can read approximately $+9.81$ m/s². ROS IMU acceleration uses m/s² and angular velocity uses rad/s [[1]](#imu-ref-1).

A gyroscope measures angular velocity, not absolute heading. Integrating yaw rate accumulates bias and drift. An orientation estimate may be provided by a fusion system; it is not guaranteed by the presence of an IMU message. Document the sensor's frame and whether the reported acceleration includes gravity.

(id-7-3-worked-example-causal-vibration-rms)=
## 6.3 Worked example — causal vibration RMS

For the fixed-orientation synthetic experiment, estimate the stationary z baseline $b$ during a calibration interval, subtract it, and compute a trailing root-mean-square feature:

$$
r[n]=\sqrt{\frac{1}{W}\sum_{j=0}^{W-1}(a_z[n-j]-b)^2}.
$$

First collect 0.3 s of stationary data to estimate the baseline. Detection results are returned only from 0.3 s onward, once calibration is complete. Each RMS value uses a trailing window, which may include calibration samples, and is available when the last sample in that window arrives. With $f_s=200$ Hz and $W=20$, the window spans 100 ms of sampling time. No future samples are needed once the baseline is available; onset detection still incurs a signal-dependent delay. Thresholding at $0.4$ m/s² is a chosen teaching detector, not a sensor specification.

```python
import numpy as np
fs = 200.0
window = 20

# z_acceleration is a 1-D array in m/s²; first 0.3 s must be stationary.
def vibration_rms(z_acceleration):
    z = np.asarray(z_acceleration, dtype=float)
    calibration_samples = int(0.3 * fs)
    if len(z) <= calibration_samples or len(z) < window:
        raise ValueError("Supply calibration data and enough samples for detection.")
    baseline = z[:calibration_samples].mean()
    rms = np.sqrt(np.convolve((z-baseline)**2,
                             np.ones(window)/window, mode="valid"))
    time_s = np.arange(window-1, len(z))/fs
    ready = time_s >= calibration_samples / fs
    return time_s[ready], rms[ready]
```

The teaching signal in the figure below adds a 20 Hz vibration of amplitude 1 m/s² from 0.8 to 1.6 s to a 9.81 m/s² stationary offset and seeded noise. For an ideal window spanning full cycles, the sinusoidal RMS is $1/\sqrt2\approx0.707$ m/s². The quiet baseline remains well below the example threshold. Apply the same calculation to a robot crossing two speed bumps in [Lab 4](../notebooks/vibration_encoding.ipynb#lab-4-speed-bumps).

```{figure} ../assets/sensor-course-imu.png
:label: fig-sensor-imu
:alt: Synthetic z acceleration containing gravity offset and vibration, with a separate trailing RMS detector panel
:width: 100%

Original synthetic signal and causal feature. The baseline subtraction assumes fixed orientation; tilting the robot invalidates that simple compensation.
```

(id-7-4-from-vibration-to-a-neural-input)=
## 6.4 From vibration to a neural input

Choose either $u=\mathbf1[r>0.4]$ for the Chapter 3 trial-level example or a graded $z_U=\operatorname{clip}(r/r_{\mathrm{scale}},0,1)$ for a current encoder. State $r_{\mathrm{scale}}$ in m/s². Adding a US current is a model construction; it does not establish a biological mechanoreceptor response.

The [speed bump exercise in Lab 4](../notebooks/vibration_encoding.ipynb#lab-4-lif-encoding) uses a linear RMS-to-current gain to drive a LIF neuron through a whole robot run. At 0.40 m/s², the encoder supplies 150 pA, the boundary current for sustained spiking under the lab's LIF parameters.

Changing sampling rate without changing $W$ changes the physical window duration. A 20 Hz input sampled at 30 Hz aliases; no neural encoder can recover the original waveform from those samples alone. For moving and tilting robots, transform acceleration using a validated orientation estimate or use an appropriate frequency-selective detector and test its failure conditions. Slow turns, bumps, and motor vibration are useful negative controls.

(id-7-5-exercises)=
## 6.5 Exercises

1. Change $W$ from 20 to 40. Compare onset delay, smoothing, and physical window length.
2. Keep 100 ms while changing the sampling rate to 100 Hz. What is the new $W$?
3. Explain why subtracting 9.81 from an arbitrary IMU z axis can be wrong.
4. Add a slow orientation-induced change to the synthetic trace and measure false detections.

## Additional Reading Materials

Read the course's MEMS accelerometer and gyroscope material, then inspect the units, covariance conventions, and unavailable-orientation flag in [[1]](#imu-ref-1). Continue to [Chapter 8](09-nengo-ros-gazebo.md) for timestamps and message contracts before consuming live measurements.

## References

(imu-ref-1)=

[1] ROS 2 contributors, “Imu message,” *sensor_msgs*, Jazzy distribution. [Online]. Available: [Official message definition](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Imu.msg).
