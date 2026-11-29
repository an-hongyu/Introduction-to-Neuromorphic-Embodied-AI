---
title: "Chapter 7 \u00b7 Neural Encoding for LiDAR Sensing"
---

(id-8-1-learning-objectives)=
## 7.1 Learning objectives

LiDAR measures returned light, not navigation decisions or biological spatial-cell responses. This chapter follows the supplied **Introduction to LiDAR** lecture to explain ranging, scanning hardware, sensor parameters, point clouds, and sensing limitations using its original figures, animations, and videos [[1]](#lidar-ref-1). It then develops a **36-channel neural encoder**, a LiDAR-to-LIF model, and interactive boundary-response robot experiments. These computational parameters are teaching choices, not specifications or biological findings from the lecture.

By the end of this chapter, you should be able to:

- Explain how a transmitted light signal and its return provide a range measurement.
- Identify the laser source, receiver, scanning mechanism, and timing electronics.
- Distinguish fixed-direction, planar, mechanical, and multibeam scanning configurations shown in the lecture.
- Interpret field of view, angular sampling, range resolution, intensity, and multiple returns.
- Read a point cloud while keeping geometry, colorization, semantic labels, and acquisition time separate.
- Explain how surface properties, weather, and motion can corrupt a scan.
- Compress valid planar ranges into 36 sectors of 10 degrees each and generate a declared neural representation.
- Explain and simulate LiDAR-to-LIF current encoding, including the case in which a weak valid range stays below spike threshold.
- Preserve missing-data masks and distinguish body-relative sensory activity from world-relative spatial-cell models.
- Derive a selected-wall response, check its world-frame rotation invariance, and run the square/circular LiDAR-to-LIF robot experiments.

(id-8-2-what-lidar-measures)=
## 7.2 What LiDAR measures

**LiDAR** stands for **Light Detection and Ranging**. In the lecture's pulsed ranging example, the instrument emits light, receives some of the light reflected by a target, and measures its round-trip delay. Associating range with beam direction produces geometric observations of the environment [[1]](#lidar-ref-1), slides 2-9.

The vehicle, handheld-device, and airborne examples illustrate different deployments of the same broad sensing idea. They do not imply that these systems have the same range, resolution, field of view, or scanning architecture.

```{figure} ../assets/lidar-lecture/lidar-applications.png
:label: fig-lidar-lidar-applications
:alt: LiDAR on vehicles, consumer devices, and airborne platforms; original media from the supplied LiDAR lecture
:width: 100%

**LiDAR on vehicles, consumer devices, and airborne platforms.** The source photographs illustrate different deployment platforms, not equal sensor capabilities. Source: lecture slide(s) 3 [[1]](#lidar-ref-1). Slide credit: Uber, Apple, Xiaomi, DJI.
```

(id-8-2-1-lecture-video-lidar-in-a-scene)=
### 7.2.1 Lecture video: LiDAR in a scene

The following is the original video linked on slide 2, **Lidar 101 from Velodyne Lidar**. Its title and poster come from the PowerPoint's online-media object. While watching, distinguish the physical scene from the point-cloud visualization and from any object labels added by a perception algorithm.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/lidar-lecture-media.html?v=NZKvf1cXe8s
:label: lidar-video-nzkvf1cxe8s
:class: lidar-video-player
:title: Lidar 101 from Velodyne Lidar
:width: 100%
```

[Watch the original video on YouTube](https://www.youtube.com/watch?v=NZKvf1cXe8s) | Lecture slide 2 [[1]](#lidar-ref-1).

**Viewing question.** Which part of the display is a measurement of geometry, and which part is an interpretation of that geometry? A colored cluster or bounding box is not itself a raw optical time-of-flight measurement.

(id-8-3-from-light-propagation-to-a-distance)=
## 7.3 From light propagation to a distance

(id-8-3-1-round-trip-time-of-flight)=
### 7.3.1 Round-trip time of flight

Let $\Delta t$ be the elapsed time between emission and reception of a return. Under the ideal propagation model used in the lecture,

$$
d=\frac{c\Delta t}{2}.
$$

Here $d$ is the one-way distance in metres and $c$ is the propagation speed in metres per second. In air, the following examples use $c\approx3\times10^8$ m/s. The factor of two is essential: the light travels to the target and back. Slides 4-7 and 34 connect the geometry with delayed transmitted and received pulses [[1]](#lidar-ref-1).

```{figure} ../assets/lidar-lecture/time-of-flight.png
:label: fig-lidar-time-of-flight
:alt: From a transmitted pulse to a delayed return; original media from the supplied LiDAR lecture
:width: 100%

**From a transmitted pulse to a delayed return.** The transmitted and received pulse sequences illustrate the delay associated with the outward and return path. Source: lecture slide(s) 6 [[1]](#lidar-ref-1).
```

The horizontal separation between an emitted pulse and its corresponding return measures the round-trip travel time. A larger separation corresponds to a more distant target under this model. The interval between successive emitted pulses instead describes the repetition period.

**Worked examples.** A 20 ns delay gives $d=(3\times10^8)(20\times10^{-9})/2=3$ m. A 100 ns delay gives 15 m. Conversely, a target 0.8 m away has an ideal round-trip delay of approximately 5.33 ns. These are calculations, not measured data.

The lecture also shows a phase-shift drawing on slides 5 and 7. It illustrates comparing transmitted and received signals, but does not provide a complete phase-ranging algorithm, modulation-frequency specification, or ambiguity-resolution procedure. The numerical examples here therefore use the explicitly stated time-of-flight equation rather than treating all LiDAR architectures as identical.

(id-8-3-2-three-different-clocks)=
### 7.3.2 Three different clocks

Keep the following intervals separate:

| Interval | Meaning | Role in this chapter |
|---|---|---|
| Optical round-trip delay $\Delta t$ | Travel to a target and back | Converts to distance |
| Time between rays or scans | Sampling the environment over time | Matters for motion distortion and data freshness |
| Neural encoding delay or response window | A software/model design parameter | Determines when encoded events are emitted or counted |

A neural encoder that emits an earlier spike for a nearer obstacle uses an **additional chosen latency rule**. Its millisecond-scale response is not the nanosecond optical flight time. Likewise, a 10 Hz scan update and a 40 Hz neural firing rate describe different processes.

(id-8-4-components-and-scanning-mechanisms)=
## 7.4 Components and scanning mechanisms

(id-8-4-1-follow-the-signal-through-the-hardware)=
### 7.4.1 Follow the signal through the hardware

The lecture separates four roles: the laser source produces the outgoing light; transmit optics direct it; receive optics and a detector collect the return; and timing/readout electronics convert that response into a measurement. Its block diagram distinguishes transmit optical paths, receive optical paths, and electrical connections [[1]](#lidar-ref-1), slides 15-17.

```{figure} ../assets/lidar-lecture/lidar-components.png
:label: fig-lidar-lidar-components
:alt: Transmitter, receiver, timing, and processing paths; original media from the supplied LiDAR lecture
:width: 100%

**Transmitter, receiver, timing, and processing paths.** Blue and red paths identify transmit and receive optics; green paths identify electrical connections. Source: lecture slide(s) 15, 16, 17 [[1]](#lidar-ref-1).
```

The transmit and receive apertures may share an optical path or use separate paths, as discussed under the lecture's monostatic/bistatic terminology. The important modeling question is what measurement and coordinate convention the complete instrument delivers. The neural encoder does not need to simulate every optical component, but it must respect that measurement contract.

(id-8-4-2-fixed-direction-planar-and-multibeam-measurements)=
### 7.4.2 Fixed-direction, planar, and multibeam measurements

A fixed-direction measurement reports distance along a particular line of sight. A planar scanner changes azimuth and produces a sequence of range-angle samples in a plane. A multibeam system additionally samples several elevation directions. The lecture's rotating mechanism and its labeled elevation channels make this distinction visible [[1]](#lidar-ref-1), slides 8-9 and 18-19.

```{figure} ../assets/lidar-lecture/planar-scan-animation.gif
:label: fig-lidar-planar-scan-animation
:alt: A planar scanner builds up angular range samples; original media from the supplied LiDAR lecture
:width: 50%

**A planar scanner builds up angular range samples.** The original animation shows the changing beam direction and the accumulation of samples. Source: lecture slide(s) 8, 18 [[1]](#lidar-ref-1).
```

As the beam sweeps across the scene, successive intersections produce a sequence of range samples. A scan is therefore assembled over time, and the completed set of points represents measurements acquired at different instants. This timing matters when the sensor or objects in the scene move during acquisition.

```{figure} ../assets/lidar-lecture/mechanical-and-multibeam.png
:label: fig-lidar-mechanical-and-multibeam
:alt: Mechanical scanning and multiple elevation channels; original media from the supplied LiDAR lecture
:width: 100%

**Mechanical scanning and multiple elevation channels.** The rotating mechanism and the separate elevation channels sample different directions. Source: lecture slide(s) 15, 18 [[1]](#lidar-ref-1). The multichannel illustration identifies a Hesai device.
```

(id-8-5-survey-applications-intensity-and-multiple-returns)=
## 7.5 Survey applications, intensity, and multiple returns

(id-8-5-1-airborne-terrestrial-and-mobile-systems)=
### 7.5.1 Airborne, terrestrial, and mobile systems

The lecture organizes deployment into airborne surveying, ground-based terrestrial surveying, and mobile systems mounted on vehicles. Topographic applications describe terrain, buildings, and vegetation; terrestrial and mobile examples connect this geometry to nearby structures and driving scenes [[1]](#lidar-ref-1), slides 10-11, 22-23, and 29.

Airborne data collection combines a laser scanner with platform position and attitude information. The lecture names GPS and an inertial measurement unit (IMU). A range alone is insufficient to place a point in a common geographical frame: the beam direction, sensor pose, and acquisition time also matter.

```{figure} ../assets/lidar-lecture/aerial-data-collection.png
:label: fig-lidar-aerial-data-collection
:alt: Airborne scanning combines range, platform position, and attitude; original media from the supplied LiDAR lecture
:width: 100%

**Airborne scanning combines range, platform position, and attitude.** The original diagram preserves the flight direction, scan line, footprint label, and GPS reference. Source: lecture slide(s) 23 [[1]](#lidar-ref-1).
```

In airborne scanning, the scan line sweeps across the scene as the aircraft moves forward. Each return must be associated with the platform position and orientation at acquisition. The illustrated footprint describes one example rather than a universal LiDAR spot size.

(id-8-5-2-return-intensity-is-not-range)=
### 7.5.2 Return intensity is not range

Slide 24 describes return intensity as a measure associated with received reflected energy. Surface reflection and absorption affect the signal. Range describes **where** a return is; intensity describes an aspect of **how strongly** it was received. Intensity can help characterize surfaces, but the lecture does not define a calibrated material classifier or a universal intensity-to-material equation [[1]](#lidar-ref-1).

Do not map point-cloud display colors directly to neural firing rates without reading the visualization's legend. Color may represent elevation, intensity, return order, a semantic label, or another assigned quantity. It need not represent visible surface color.

(id-8-5-3-why-a-pulse-can-have-multiple-returns)=
### 7.5.3 Why a pulse can have multiple returns

A beam footprint can encounter leaves, branches, and ground at different depths. Some light returns from an upper surface while other light passes through gaps and returns later. The lecture illustrates the resulting peaks and discretized returns [[1]](#lidar-ref-1), slides 25-27; its linked NEON tutorial explains the same waveform interpretation [[2]](#lidar-ref-4).

```{figure} ../assets/lidar-lecture/multiple-return-waveforms.png
:label: fig-lidar-multiple-return-waveforms
:alt: A pulse can produce several return peaks; original media from the supplied LiDAR lecture
:width: 100%

**A pulse can produce several return peaks.** The original illustrations associate return peaks with different depths and show a threshold for discrete returns. Source: lecture slide(s) 26 [[1]](#lidar-ref-1). Lecture source: NEON LiDAR basics tutorial.
```

An earlier peak corresponds to a shorter optical path in this example. The tallest peak is not necessarily the nearest surface. Recording only the first, strongest, or last return changes the information available to an encoder; the selected return policy must therefore be stated.

```{figure} ../assets/lidar-lecture/tree-return-classes.png
:label: fig-lidar-tree-return-classes
:alt: Tree points colored by return order; original media from the supplied LiDAR lecture
:width: 100%

**Tree points colored by return order.** The point colors indicate first, second, and third returns, not visible surface color. Source: lecture slide(s) 27 [[1]](#lidar-ref-1).
```

The return-order visualization uses red for the first return, yellow for the second, and green for the third. These colors encode return order rather than the tree's visible colors. A pulse may produce several returns, although the illustration does not establish that every instrument records all of them on every pulse.

(id-8-5-4-bathymetric-sensing)=
### 7.5.4 Bathymetric sensing

Bathymetric LiDAR targets water depth and submerged terrain. The lecture diagram distinguishes a water-surface return from a bottom return and emphasizes attenuation in water [[1]](#lidar-ref-1), slide 28.

```{figure} ../assets/lidar-lecture/bathymetric-lidar.png
:label: fig-lidar-bathymetric-lidar
:alt: Water-surface and bottom returns in bathymetric surveying; original media from the supplied LiDAR lecture
:width: 100%

**Water-surface and bottom returns in bathymetric surveying.** The source diagrams distinguish water-surface and bottom returns; see the wavelength clarification in the text. Source: lecture slide(s) 28 [[1]](#lidar-ref-1).
```

**Technical clarification beyond the slide wording.** Slide 28 describes the penetrating channel as shorter-wavelength near-infrared. The linked MathWorks overview instead identifies an additional **green laser** for transmission through the water column. The illustration is retained, but its general near-infrared wording is not used as an instrument specification [[3]](#lidar-ref-3). The air-path equation by itself is also not a complete water-depth model: the propagation path and speed in each medium must be accounted for.

(id-8-6-parameters-that-determine-what-the-encoder-can-see)=
## 7.6 Parameters that determine what the encoder can see

(id-8-6-1-field-of-view-and-angular-sampling)=
### 7.6.1 Field of view and angular sampling

**Field of view (FOV)** describes angular coverage. **Angular sampling/resolution** concerns the separation of sampled directions and the angular detail that can be distinguished. A wide field of view does not guarantee fine sampling. The lecture distinguishes horizontal and vertical quantities in its range/FOV diagram [[1]](#lidar-ref-1), slides 30-32.

```{figure} ../assets/lidar-lecture/field-of-view.png
:label: fig-lidar-field-of-view
:alt: Field of view, angular spacing, and range are different quantities; original media from the supplied LiDAR lecture
:width: 100%

**Field of view, angular spacing, and range are different quantities.** Horizontal and vertical angular coverage, angular spacing, range, and range resolution are labeled separately. Source: lecture slide(s) 30, 32 [[1]](#lidar-ref-1).
```

For an ideal circular sweep with $N$ distinct uniformly spaced samples, $\Delta\theta=2\pi/N$. A 360-sample sweep has 1-degree spacing; a 36-sector representation has 10-degree sectors. Those sectors are a deliberate compression of the scan, not an improvement of its optical resolution.

```{figure} ../assets/lidar-lecture/angular-resolution.png
:label: fig-lidar-angular-resolution
:alt: Angular sampling changes the detail captured on a distant object; original media from the supplied LiDAR lecture
:width: 100%

**Angular sampling changes the detail captured on a distant object.** The source grid illustrates how angular sampling affects object detail at a distance. Source: lecture slide(s) 31 [[1]](#lidar-ref-1). Slide credit: LIDAR for Autonomous System Design: Object Classification or Object Detection?
```

**Worked geometric example.** For two rays separated by $\Delta\theta$, the separation of two points at the same radial distance $d$ is

$$
s=2d\sin(\Delta\theta/2)\approx d\Delta\theta
$$

for small angles expressed in radians. At 10 m, a 1-degree separation is about 0.175 m; a 10-degree separation is about 1.74 m. This calculation explains why a thin obstacle can occupy only a small part of a neural sector. It is not an assertion that each 10-degree sector is sampled by only one physical beam.

(id-8-6-2-range-resolution-precision-and-maximum-range)=
### 7.6.2 Range resolution, precision, and maximum range

Slide 34 writes range, range resolution, and maximum range in terms of different timing quantities. If two returns can be separated in time by $\delta t$, their ideal range separation is

$$
\delta d=\frac{c\,\delta t}{2}.
$$

A 1 ns separation corresponds to 0.15 m using the stated value of $c$. Whether a real receiver resolves those returns depends on its pulse/receiver response and processing. A reported distance's quantization, repeatability, and absolute error are not automatically the same as its ability to resolve two surfaces.

**Clarification of the lecture's timing terms.** Slide 32 groups pulse duration and repetition rate in the resolution discussion. Keep their roles separate. Pulse/receiver timing limits relate to separating returns. Under the simplified rule that a return must arrive before the next identical pulse, a pulse period $T_p$ would impose an unambiguous-range bound $cT_p/2$. A 1 microsecond period gives 150 m under that assumption, not a guarantee of detecting a target at 150 m. This is a derived example, not a measured specification.

The short-, medium-, and long-range categories on slide 33 are descriptive lecture categories. Use the selected sensor's documented limits in code instead of converting those broad categories into fixed universal thresholds.

```{figure} ../assets/lidar-lecture/blind-spots.png
:label: fig-lidar-blind-spots
:alt: Coverage and mounting geometry leave blind spots; original media from the supplied LiDAR lecture
:width: 100%

**Coverage and mounting geometry leave blind spots.** The two configurations show how placement and coverage affect unobserved regions. Source: lecture slide(s) 33 [[1]](#lidar-ref-1).
```

(id-8-6-3-wavelength-and-safe-operation)=
### 7.6.3 Wavelength and safe operation

Slides 12-14 compare wavelength groups and discuss repetition rate, detection, and eye safety. They motivate asking how wavelength interacts with detector technology and the environment, but their "eye-safe" wording is not a safety certification for a complete device [[1]](#lidar-ref-1).

**Safety clarification.** Wavelength or visible brightness alone does not establish safe exposure. Use the instrument's specified hazard class, manufacturer instructions, and applicable laboratory safety procedures; do not look into a laser beam or defeat its protective features. This qualification follows FDA laser-safety guidance rather than the slide's wavelength-only shorthand [[4]](#lidar-ref-5).

For the simulated encoder below, no real laser is operated. Simulating a short range or increasing a neural firing-rate parameter does not authorize changing a physical laser's power.

(id-8-7-from-samples-to-point-clouds)=
## 7.7 From samples to point clouds

(id-8-7-1-geometry-and-attributes)=
### 7.7.1 Geometry and attributes

A point cloud is a collection of spatial points. The lecture lists coordinates $(X,Y,Z)$ and possible attributes such as intensity, return number, and positioning information [[1]](#lidar-ref-1), slide 35. A planar scan is a more restricted set of directions, even when plotted inside a three-dimensional viewer.

```{figure} ../assets/lidar-lecture/point-cloud-data.png
:label: fig-lidar-point-cloud-data
:alt: Planar mapping and a three-dimensional road point cloud; original media from the supplied LiDAR lecture
:width: 100%

**Planar mapping and a three-dimensional road point cloud.** A planar environment/trajectory view and a three-dimensional road view are different data representations. Source: lecture slide(s) 35 [[1]](#lidar-ref-1).
```

For a planar range $d$ at angle $\theta$ in the sensor frame,

$$
\mathbf p_s=\begin{bmatrix}d\cos\theta\\d\sin\theta\\0\end{bmatrix}.
$$

With azimuth $\theta$ and elevation $\phi$, an explicitly chosen spherical-coordinate convention is

$$
\mathbf p_s=\begin{bmatrix}
d\cos\phi\cos\theta\\
d\cos\phi\sin\theta\\
d\sin\phi
\end{bmatrix}.
$$

These equations are textbook geometry accompanying the lecture, not a claim about the packet layout of every LiDAR. A point cloud from a moving sensor must be transformed and aligned before successive observations can form a consistent map.

(id-8-7-2-a-ros-planar-scan-contract)=
### 7.7.2 A ROS planar-scan contract

For the robot exercises, use the actual `LaserScan` metadata rather than assuming that an array index already equals a bearing. In the message frame, zero angle points along positive x and angles increase about positive z. The header timestamp refers to the first ray [[5]](#lidar-ref-2).

| Field | Meaning to preserve |
|---|---|
| `header.frame_id`, `header.stamp` | Measurement frame and first-ray acquisition time |
| `angle_min`, `angle_increment` | Starting bearing and angular step, radians |
| `time_increment`, `scan_time` | Inter-ray interval and inter-scan time, seconds |
| `range_min`, `range_max` | Accepted measurement limits, metres |
| `ranges` | Range samples, metres |
| `intensities` | Optional values in device-specific units |

For sample $i$, a corresponding calculation is $\theta_i=\theta_{\min}+i\Delta\theta$ and $t_i=t_0+i\Delta t_{\mathrm{ray}}$. Confirm the sensor mounting before calling these robot-body coordinates. Read the driver contract for special values; an invalid measurement is not automatically a confirmed empty ray.

(id-8-8-advantages-limitations-and-failure-modes)=
## 7.8 Advantages, limitations, and failure modes

(id-8-8-1-geometry-complements-appearance)=
### 7.8.1 Geometry complements appearance

The lecture contrasts metric range geometry with a camera's two-dimensional image, wide horizontal coverage with a narrower illustrated camera view, and active ranging with a dark camera image [[1]](#lidar-ref-1), slides 36-38.

```{figure} ../assets/lidar-lecture/camera-and-lidar.png
:label: fig-lidar-camera-and-lidar
:alt: Image appearance and metric range geometry; original media from the supplied LiDAR lecture
:width: 100%

**Image appearance and metric range geometry.** Compare image appearance with the geometric samples shown in the source point-cloud view. Source: lecture slide(s) 36, 37 [[1]](#lidar-ref-1). Lecture image credits include KITTI, Apple, Cartographer, and NASA.
```

Read these as comparisons of the illustrated systems, not universal specifications. Not every LiDAR has a 360-degree view, and the slide's "no degradation at night" wording does not eliminate other sensing limitations. The practical benefit is that the sensor supplies its own illumination for ranging; acquisition still needs to be checked in the conditions of the intended task.

(id-8-8-2-reflective-and-transparent-surfaces)=
### 7.8.2 Reflective and transparent surfaces

Slide 39 warns about glass and reflective surfaces. Its own figure shows transmitted paths, reflected paths, and apparent points behind a glass surface [[1]](#lidar-ref-1). Thus "cannot detect" is better treated here as the slide's warning about **unreliable interpretation**, not as proof that every such surface always yields zero returns.

```{figure} ../assets/lidar-lecture/reflection-effects.png
:label: fig-lidar-reflection-effects
:alt: Glass can create transmitted, reflected, and misleading returns; original media from the supplied LiDAR lecture
:width: 100%

**Glass can create transmitted, reflected, and misleading returns.** Read the transmitted, reflected, and apparent paths instead of assuming that glass always produces no return. Source: lecture slide(s) 39 [[1]](#lidar-ref-1). Slide source label: Mapping with Reflection-Detection and Utilization of Reflection in 3D Lidar Scans.
```

For a neural controller, a spurious close return and a missing return have different consequences. The former may trigger avoidance; the latter should remain marked as unknown unless another validated measurement resolves it. Removing all unusual points without a documented rule can hide a real thin obstacle.

(id-8-8-3-weather-and-competing-returns)=
### 7.8.3 Weather and competing returns

The fog, snow, and target illustration shows how energy may return before the beam reaches the intended object. The lecture uses it to motivate weather-dependent attenuation and unwanted returns [[1]](#lidar-ref-1), slides 40-41.

```{figure} ../assets/lidar-lecture/weather-returns.png
:label: fig-lidar-weather-returns
:alt: Atmospheric particles can compete with the target return; original media from the supplied LiDAR lecture
:width: 100%

**Atmospheric particles can compete with the target return.** The figure contrasts returns from fog, snow, and the intended target; it is not a calibrated weather simulation. Source: lecture slide(s) 40 [[1]](#lidar-ref-1). Slide credit: Velodyne.
```

**Unit-reading note.** The printed wavelength on slide 40 is 1.5 mm, while the earlier wavelength discussion includes 1550 nm, which is 1.55 micrometres. Those values differ by roughly three orders of magnitude. This chapter uses the illustration qualitatively and does not turn the slide's particle-size statements or comparison table into a calibrated weather model.

In an evaluation, log the proportion of invalid sectors, unexpected near returns, and changes to the neural representation. A lower average firing rate alone does not prove improved perception: an encoder that discards difficult observations could simply be losing information.

(id-8-8-4-sequential-acquisition-and-motion-distortion)=
### 7.8.4 Sequential acquisition and motion distortion

The lecture calls the within-scan timing problem a **rolling shutter effect**: early and late beams observe the scene at different times. The moving-object example shows two positions separated by 100 ms [[1]](#lidar-ref-1), slides 42-44.

```{figure} ../assets/lidar-lecture/scan-motion-distortion.png
:label: fig-lidar-scan-motion-distortion
:alt: The scene changes while a sequential scan is acquired; original media from the supplied LiDAR lecture
:width: 100%

**The scene changes while a sequential scan is acquired.** Original slide geometry and time labels are retained. The two object positions are separated by 100 ms. Source: lecture slide(s) 43 [[1]](#lidar-ref-1).
```

**Worked example.** At a constant 1 m/s, a platform translates 0.1 m during a 100 ms sweep. At a constant 90 degrees/s, it rotates 9 degrees during that interval. These are kinematic calculations, not values measured in the video. Assigning a single pose to every ray can therefore change reconstructed boundaries. Retain ray times and pose estimates when evaluating spatial representations.

(id-8-9-worked-neural-encoder-36-angular-sectors)=
## 7.9 Worked neural encoder: 36 angular sectors

(id-8-9-1-state-exactly-what-each-channel-represents)=
### 7.9.1 State exactly what each channel represents

Retain the book's compact planar interface: **36 angular channels, each covering 10 degrees**. The number is a design choice for the robot model, not a claim about the number of biological border cells or the number of lasers in the instrument.

Wrap each body-relative angle into $[-\pi,\pi)$ and assign it to

$$
b(\theta)=\left\lfloor36\frac{\operatorname{wrap}(\theta)+\pi}{2\pi}\right\rfloor,
\qquad b\in\{0,\ldots,35\}.
$$

Sector $k$ covers $[-\pi+k\Delta\theta,-\pi+(k+1)\Delta\theta)$ with $\Delta\theta=2\pi/36$. Under this convention, sector 18 covers $[0,10^\circ)$; forward is a sector boundary, not a sector center. A centered-forward convention is also possible, but must be implemented consistently rather than silently shifting channel labels.

**Conventions differ in the interactive maze:** the executable square/circle example ray-casts **36 ray directions centered** at $\alpha_k=(k-18)10^\circ$; forward is exactly ray 18. The sector-aggregation Python example above remains edge-aligned. See [Section 7.9.6](#lidar-complete-parameter-derivation) for the explicit distinction and all simulation constants.

(id-8-9-2-aggregate-valid-measurements-before-encoding-them)=
### 7.9.2 Aggregate valid measurements before encoding them

For each sector, select the minimum finite range within the configured limits:

$$
d_k=\min_{i\in S_k,\,\mathrm{valid}(i)}d_i.
$$

The minimum preserves the nearest observed return but discards the sector's remaining geometry and is sensitive to a single spurious close return. The median is less sensitive to an isolated outlier but can suppress a thin obstacle. Neither choice is universally correct.

A sector with no accepted return has $m_k=0$ and an unknown distance. Keep that validity mask separate from its neural activity. In the conservative implementation below, `NaN`, infinity, out-of-limit values, and nonfinite angles are excluded; a particular driver may justify a more specific interpretation of infinity, but that requires its documented contract.

(id-8-9-3-the-existing-distance-to-rate-map)=
### 7.9.3 The existing distance-to-rate map

For valid sectors, the teaching map remains

$$
r_k=5+45\left(1-\frac{d_k}{d_{\max}}\right)\ \mathrm{Hz},
\qquad d_{\max}=5\ \mathrm{m}.
$$

Unknown sectors receive a computational placeholder rate of zero **and retain $m_k=0$**. At valid distances of 0.8, 1.5, 3, and 4 m, prescribed rates are 42.8, 36.5, 23, and 14 Hz. A valid maximum-range observation gives 5 Hz, not the same state as unknown.

The nominal scale is 5-50 Hz; with a positive minimum accepted range, the maximum attainable valid rate is slightly below 50 Hz. For example, a 0.05 m minimum gives 49.55 Hz. These are prescribed rates, not measured LIF output rates and not photodetector intensities.

```python
import numpy as np


def sector_encode(ranges, angles, range_min=0.05, range_max=5.0, sectors=36):
    """Return nearest ranges (m), prescribed rates (Hz), and a validity mask."""
    r = np.asarray(ranges, dtype=float)
    a = np.asarray(angles, dtype=float)
    if r.ndim != 1 or a.shape != r.shape:
        raise ValueError("ranges and angles must be matching one-dimensional arrays")
    if isinstance(sectors, (bool, np.bool_)) or not isinstance(sectors, (int, np.integer)) or sectors < 1:
        raise ValueError("sectors must be a positive integer")
    if not (np.isfinite(range_min) and np.isfinite(range_max)
            and 0 <= range_min < range_max):
        raise ValueError("require finite 0 <= range_min < range_max")
    good = np.isfinite(r) & np.isfinite(a) & (r >= range_min) & (r <= range_max)
    distance = np.full(sectors, np.inf)
    # Bin only valid angles: never cast NaN or infinity to an integer.
    wrapped = np.remainder(a[good] + np.pi, 2 * np.pi)
    bins = np.floor(wrapped * sectors / (2 * np.pi)).astype(int)
    bins = np.clip(bins, 0, sectors - 1)
    np.minimum.at(distance, bins, r[good])
    valid = np.isfinite(distance)
    distance[~valid] = np.nan
    rates = np.zeros(sectors)
    rates[valid] = 5.0 + 45.0 * (1.0 - distance[valid] / range_max)
    return distance, rates, valid


distance, rates, valid = sector_encode([0.8, 3.0, np.nan], [0.0, np.pi / 2, 0.0])
assert np.isclose(distance[18], 0.8)
assert np.isclose(rates[18], 42.8)
assert np.isclose(rates[27], 23.0)
assert valid.sum() == 2
```

This function assumes angles already refer to the intended body frame. A sensor mounting translation changes both endpoint distance and bearing relative to the body origin; a simple angular offset alone is not a complete mounting transform.

```{figure} ../assets/sensor-course-lidar.png
:label: fig-sensor-lidar
:alt: Existing synthetic scan compressed into 36 body-relative sectors, prescribed firing rates, and an explicit missing-data mask
:width: 100%

**The existing 36-sector teaching experiment.** A nearer frontal obstacle, farther background, and missing angular sector illustrate the chosen distance-to-rate mapping. This is a synthetic textbook example, not a recording from the sensor hardware. Run [Lab 3](../notebooks/lidar_encoding.ipynb) to vary obstacle direction, sector count, and invalid samples.
```

(id-8-9-4-from-a-prescribed-rate-to-spike-events)=
### 7.9.4 From a prescribed rate to spike events

One possible implementation is a Poisson event generator. Under that explicit assumption, a rate $r_k$ over a window $T$ seconds gives an expected count $\mathbb E[N_k]=r_kT$. The count is not guaranteed on any one trial. For 42.8 Hz over 0.5 s, the expectation is 21.4 events; an observed count must be an integer.

For a bin of duration $\delta t$, the probability of at least one event is

$$
P(N_k\geq1)=1-\exp(-r_k\delta t).
$$

A Bernoulli approximation can discard multiple events in one bin. The code below instead samples **Poisson counts per bin**, so multiple events remain representable. It is a textbook implementation choice, not a biological claim established by the LiDAR lecture.

```python
def poisson_bin_counts(rates, valid, duration_s=0.5, dt_s=0.001, seed=8):
    """Sample event counts in each time bin, not a binary event raster."""
    r = np.asarray(rates, dtype=float)
    mask = np.asarray(valid, dtype=bool)
    if r.ndim != 1 or mask.shape != r.shape:
        raise ValueError("rates and valid must be matching one-dimensional arrays")
    if not np.isfinite(r).all() or np.any(r < 0):
        raise ValueError("rates must be finite and nonnegative")
    if not (np.isfinite(duration_s) and np.isfinite(dt_s) and duration_s > 0 and dt_s > 0):
        raise ValueError("duration and time step must be finite and positive")
    n = int(round(duration_s / dt_s))
    if n < 1 or not np.isclose(n * dt_s, duration_s, rtol=1e-10, atol=1e-12):
        raise ValueError("duration must be an integer multiple of dt_s")
    effective = np.where(mask, r, 0.0)
    rng = np.random.default_rng(seed)
    counts = rng.poisson(effective[:, None] * dt_s, size=(r.size, n))
    return counts, mask.copy()


counts, preserved_mask = poisson_bin_counts(rates, valid)
assert counts.shape == (36, 500)
assert np.all(counts[~preserved_mask] == 0)
```

The next subsection implements a physical-unit LIF neuron using a chosen **distance-to-current mapping** and the membrane, threshold, reset, and refractory parameters from [Chapter 2](03-computational-neuron-models.md). A prescribed rate of 40 Hz is not a current of 40 pA. Compare spike count, first-spike latency, and steady firing rate before selecting a motor threshold.

(lidar-lif-border)=

### 7.9.5 LiDAR to LIF: nearer boundaries produce more spikes

The preceding rate encoder **prescribes** firing rates; an actual **leaky integrate-and-fire (LIF)** model instead integrates a current determined by the measured distance. For each valid LiDAR sector $k$, choose the teaching input-current map

$
I_k(d_k)=I_{\mathrm{base}}+
G\left(1-\frac{d_k}{d_{\max}}\right),
\qquad 0\leq d_k\leq d_{\max}.
$

Here $d_k$ and $d_{\max}$ are in meters, $I_{\mathrm{base}}$ and $G$ are in amperes, and a smaller distance gives a larger current. If sector $k$ is unobserved ($m_k=0$), its distance is **unknown** rather than a distant wall; the model retains the validity mask and does not assign it a fabricated measurement.

The membrane integrates this current according to the LIF equation introduced in Chapter 2:

$
C_m\frac{dV_k}{dt}=-g_L(V_k-E_L)+I_k,
\qquad \tau_m=\frac{C_m}{g_L}.
$

A spike is emitted at $V_k\geq V_{\mathrm{th}}$; the voltage then resets to $V_{\mathrm{reset}}$ and is held for a refractory period $t_{\mathrm{ref}}$. For this worked example, use $C_m=200$ pF, $g_L=10$ nS, $E_L=V_{\mathrm{reset}}=-65$ mV, $V_{\mathrm{th}}=-50$ mV, $t_{\mathrm{ref}}=2$ ms, $I_{\mathrm{base}}=100$ pA, $G=180$ pA, and $d_{\max}=5$ m. Thus $\tau_m=20$ ms and the threshold for sustained firing with constant current is $g_L(V_{\mathrm{th}}-E_L)=150$ pA.

Let $V_\infty=E_L+I_k/g_L$. When $V_\infty>V_{\mathrm{th}}$, the constant-input LIF firing rate (including the refractory time) is

$
f_{\mathrm{LIF}}(d_k)=
\left[
t_{\mathrm{ref}}+
\tau_m\ln\left(\frac{V_\infty-V_{\mathrm{reset}}}
{V_\infty-V_{\mathrm{th}}}\right)
\right]^{-1}.
$

If $V_\infty\leq V_{\mathrm{th}}$, the steady firing rate is **zero**.

**Numerical example.** These are calculated predictions from a synthetic LIF model, not neural recordings or measured robot results.

| Valid distance | Input current | Predicted LIF firing rate |
|---|---:|---:|
| 0.5 m | 262 pA | 52.6 Hz |
| 1.5 m | 226 pA | 42.0 Hz |
| 3.0 m | 172 pA | 23.2 Hz |
| 4.5 m | 118 pA | 0 Hz (below threshold) |

This response is **nonlinear**. It does not equal the earlier *prescribed* linear 5–50 Hz target, nor does a chosen numerical rate automatically equal a current in pA.

```python
import numpy as np

def lidar_lif_spikes(distance_m, valid_mask, duration_s=1.0, dt_s=1e-4):
    """Distance -> input current -> LIF spikes for a fixed planar scan.

    Returns counts, observed Hz, and input currents (pA).
    A silent invalid sector still means unknown distance.
    """
    d = np.asarray(distance_m, dtype=float)
    valid = np.asarray(valid_mask, dtype=bool)
    if d.ndim != 1 or d.shape != valid.shape:
        raise ValueError("Require matching one-dimensional arrays")
    if np.any(valid & (~np.isfinite(d) | (d < 0) | (d > 5.0))):
        raise ValueError("Valid ranges must be finite and within 0–5 m")
    if not (np.isfinite(dt_s) and np.isfinite(duration_s)
            and dt_s > 0 and duration_s > 0):
        raise ValueError("Duration and dt must be positive and finite")
    n_steps = int(round(duration_s / dt_s))
    if n_steps < 1 or not np.isclose(n_steps * dt_s, duration_s):
        raise ValueError("Duration must be a multiple of dt")

    # SI units: F, S, V, A, and seconds
    C_m, g_L = 200e-12, 10e-9
    E_L, V_th, V_reset = -65e-3, -50e-3, -65e-3
    decay = np.exp(-dt_s / (C_m / g_L))
    current = np.zeros(d.size)
    current[valid] = (100 + 180 * (1 - d[valid] / 5.0)) * 1e-12

    V = np.full(d.size, E_L)
    refractory = np.zeros(d.size, dtype=int)
    spikes = np.zeros(d.size, dtype=int)
    hold = int(np.ceil(2e-3 / dt_s))

    for _ in range(n_steps):
        active = valid & (refractory == 0)
        V[active] = (E_L + (V[active] - E_L) * decay
                     + (current[active] / g_L) * (1 - decay))
        refractory[refractory > 0] -= 1
        firing = active & (V >= V_th)
        spikes[firing] += 1
        V[firing] = V_reset
        refractory[firing] = hold

    return spikes, spikes / duration_s, current * 1e12


d = np.array([0.5, 1.5, 3.0, 4.5, np.nan])
valid_mask = np.isfinite(d)
counts, measured_hz, currents_pA = lidar_lif_spikes(d, valid_mask)
for i in range(d.size):
    print(f"d={d[i]:4.1f} m, valid={valid_mask[i]}, "
          f"I={currents_pA[i]:.0f} pA, "
          f"spikes={counts[i]}, rate={measured_hz[i]:.1f} Hz")
assert measured_hz[0] > measured_hz[1] > measured_hz[2] > measured_hz[3]
assert measured_hz[3] == 0 and not valid_mask[4]

# Apply to the 36-sector scan from Section 7.9.3:
# counts36, hz36, pA36 = lidar_lif_spikes(distance, valid)
```

**From proximity to a border-cell-like response.** This 36-neuron implementation responds to *nearby LiDAR returns in body-relative directions*; it is an **egocentric proximity sensor**, not yet a biological border cell. For an environment-related border representation, transform observations into the world frame, identify a particular boundary, and drive a LIF neuron with its distance to that boundary. The response should remain associated with the same wall even when the robot changes heading. The next sections derive the world-frame boundary-distance model and embed both interactive mazes. [Chapter 4, Section 4.6](02-spatial-cells.md#border-cell-models) discusses the biological border-cell recordings and evidence.


(lidar-complete-parameter-derivation)=

### 7.9.6 Boundary-distance model, coordinate transforms, and RF/LIF parameters

The [interactive square/circular robot experiment](#lidar-interactive-border-maze) has **two implemented encoders**, which must not be confused:

- **Egocentric LiDAR sector neurons (36):** a range $d_k$ measured along a robot-relative ray produces a *linear distance-to-current* function $I_k$, followed by LIF spikes. Section 7.9.3 separately defines a **prescribed linear rate** $r_k$, which is **not** the LIF rate.
- **Allocentric border-selective readout (one extra LIF neuron):** valid LiDAR ray endpoints are projected to the world frame, **all enclosing borders are selected by default**, and the estimated distance to the nearest boundary $d_{\mathrm{border}}$ drives a **Gaussian current receptive field**. An optional single-wall / arc mode uses $d_w$ instead. The downstream LIF firing rate is nonlinear and is **not itself Gaussian**.

#### Boundary-distance tuning: descriptive rate versus implemented input current

For an arena with a **selected wall** $w$, the directly prescribed near-wall *rate* used as a conceptual model in the original spatial-cell discussion is

$
r_w(\mathbf{x})=r_0+A\exp\!\left[-\frac{d_w(\mathbf{x})^2}{2\sigma_b^2}\right].
$

Here $r_0$ and $A$ are in Hz, while $d_w(\mathbf{x})$ and $\sigma_b$ are in meters. It creates a firing band near **one chosen environmental boundary**; the **default all-border mode** replaces $d_w$ by the estimated distance to the *nearest* boundary, creating a perimeter band around the whole enclosure. These represent different computational tuning assumptions. Neither construction is a complete biological boundary-vector model. Importantly, this **prescribed Gaussian rate** is an illustrative tuning function, **not** the LIF output: the implemented experiment instead uses a Gaussian **current** that is passed through a threshold-and-reset neuron, producing a generally non-Gaussian spike-rate curve.

For biological observations, field stability, occupancy, boundary geometry, and heading-related controls, see [Chapter 4, Section 4.6](02-spatial-cells.md#border-cell-models). The rest of this section establishes the parameters and explicit computation for the simulated robot.

The receptive-field (RF) "size" is a **model parameter**, not the physical robot diameter or a published animal measurement. The following numbers are the exact teaching-model defaults used by the interactive JavaScript source, unless labeled otherwise.

| Parameter | Symbol | Value | Interpretation |
|---|---|---:|---|
| Square enclosure | $L_x,L_y$ | $4.00 \times 4.00\ \mathrm{m}$ | World coordinates $x,y\in[-2,2]\ \mathrm{m}$ |
| Circular enclosure | $R$ | $2.00\ \mathrm{m}$ | Circle centered at $(0,0)$ |
| Robot body / radius | — | **Not physically modeled** | Point robot for motion; drawn robot icon is not scaled to a chassis |
| Safety clearance in exploration | $m$ | $0.15\ \mathrm{m}$ | Numerical wall guard, **not** the robot radius |
| Ray count and FOV | $N,\Theta$ | $36,\ 360^\circ$ | One ray per angular sector in this interactive experiment |
| Body-relative angular spacing | $\Delta\alpha$ | $10^\circ=\pi/18\ \mathrm{rad}$ | Sector 18 points forward in the *centered-forward* interactive convention |
| Valid synthetic LiDAR range | $d_{\min},d_{\max}$ | $0.05,\ 5.00\ \mathrm{m}$ | Ranges outside these limits are masked invalid |
| Body-sector current baseline/gain | $I_{\mathrm{base}},G_s$ | $100,\ 180\ \mathrm{pA}$ | Linear distance-to-current model |
| Prescribed rate limits (different encoder) | $r_{\min},r_{\max}$ | $5,\ 50\ \mathrm{Hz}$ | Rates before Poisson event generation, **not** LIF firing |
| Boundary selection | mode | All borders (default); single wall / arc (optional) | Nearest enclosing boundary versus a selected N / E / S / W wall or $90^\circ$ arc |
| Border-current baseline/gain | $I_{\mathrm{base}},G_b$ | $100,\ 180\ \mathrm{pA}$ | One additional boundary-readout LIF neuron; its tuning depends on the selected mode |
| Border RF width | $\sigma_b$ | $0.55\ \mathrm{m}$ | Gaussian **current** envelope in distance from selected or nearest enclosing boundary |
| Membrane capacitance | $C_m$ | $200\ \mathrm{pF}$ | Chosen physical-unit LIF parameter |
| Leak conductance | $g_L$ | $10\ \mathrm{nS}$ | Gives $\tau_m=C_m/g_L=20\ \mathrm{ms}$ |
| Leak and reset voltage | $E_L,V_{\mathrm{reset}}$ | $-65,\ -65\ \mathrm{mV}$ | Resting and after-spike voltages |
| Spike threshold | $V_{\mathrm{th}}$ | $-50\ \mathrm{mV}$ | Cross threshold, emit spike and reset |
| Refractory time | $t_{\mathrm{ref}}$ | $2\ \mathrm{ms}$ | No integration while refractory |
| Simulation movement step | $\ell,\Delta t$ | $0.107\ \mathrm{m},\ 0.160\ \mathrm{s}$ | Nominal velocity $\ell/\Delta t=0.66875\ \mathrm{m/s}$ |
| LIF numerical integration step | $\delta t_{\mathrm{LIF}}$ | $0.001\ \mathrm{s}$ | Interactive JavaScript uses 160 substeps per movement step |
| Full-lab spatial map | $N_x,N_y$ | $27\times27$ bins | Bin pitch $4/27=0.1481\ \mathrm{m}$, square world extent |
| Guided-lab spatial map | $N_x,N_y$ | $25\times25$ bins | Bin pitch $4/25=0.1600\ \mathrm{m}$ |

**Angular RF versus spatial RF.** The input sector's angular support is **10 degrees**, not a 10 m receptive field. The wall readout's spatial RF is governed by **$\sigma_b=0.55$ m**; it is not an optical LiDAR resolution. The page's RGB robot symbol has no modeled real-world dimensions. No physical robot radius, wheelbase, beam divergence, sensor noise, synaptic training, or experimentally fitted border-cell RF size is claimed.

#### Derivation A — one range, one sector, and one synthetic input

For a centered-forward scan, the interactive model uses

$$
\alpha_k=(k-18)\frac{2\pi}{36},\quad k=0,\ldots,35,
\qquad \theta_k^{\mathrm{world}}=\psi+\alpha_k.
$$

Here $\psi$ is the robot heading (rad); $k=18$ measures straight ahead. This differs by a half-sector offset from the **edge-aligned binning** in Section 7.9.1, which remains suitable for aggregating a real `LaserScan`. In the interactive demonstration, **one ray is ray-cast at each sector center**, so there is no hidden raw high-density scan or sector-minimum aggregation.

For a valid range $d_k$, construct the affine current map by setting $I_k(0)=280$ pA and $I_k(5)=100$ pA:

$$
\begin{aligned}
I_k(d)&=a+bd,\qquad
a=280\ \mathrm{pA},\\
b&=\frac{100-280}{5-0}=-36\ \mathrm{pA/m},\\
I_k(d)&=100+180\left(1-\frac{d}{5\ \mathrm{m}}\right)\ \mathrm{pA}.
\end{aligned}
$$

For example, $d_k=1.5\ \mathrm{m}$ yields $I_k=100+180(1-1.5/5)=226$ pA. Independently, the **prescribed-rate** interpolation in Section 7.9.3 selects two endpoints $(0,50\ \mathrm{Hz})$ and $(5\ \mathrm{m},5\ \mathrm{Hz})$:

$$
r_k(d)=r_{\max}+
\frac{r_{\min}-r_{\max}}{d_{\max}}d
=5+45\left(1-\frac{d}{5\ \mathrm{m}}\right)\ \mathrm{Hz}.
$$

At $1.5$ m, the prescribed rate is **36.5 Hz**. The same distance produces **226 pA**, and the physical LIF model gives approximately **42.0 Hz** steady-state firing. The two firing-rate values differ because a LIF neuron is not a linear rate converter. Missing returns retain their validity mask: $d_k=\mathrm{NaN}$ does **not** mean a measured wall at 5 m, and is never put into either formula as if it were a valid range.

#### Derivation B — turn body-relative rays into a boundary distance

The ray endpoint is projected to the world coordinate frame (sensor assumed at robot center):

$$
\mathbf p_k^w=
\begin{bmatrix}x_r\\y_r\end{bmatrix}+
d_k
\begin{bmatrix}
\cos(\psi+\alpha_k)\\
\sin(\psi+\alpha_k)
\end{bmatrix}.
$$

In the sensor frame a range $d_k$ at bearing $\alpha_k$ first corresponds to the endpoint
$\mathbf p_k^s=[d_k\cos\alpha_k,\ d_k\sin\alpha_k]^\top$. For a general robot, compute its *world* endpoint from the calibrated sensor mounting and the timestamped robot pose,

$
\begin{bmatrix}\mathbf p_k^w\\1\end{bmatrix}
=T_{wb}(t_k)\,T_{bs}
\begin{bmatrix}\mathbf p_k^s\\1\end{bmatrix}.
$

Here $T_{bs}$ maps sensor-frame coordinates into the robot body, and $T_{wb}(t_k)$ maps the body into the world at the acquisition time of ray $k$. The interactive demonstration uses a co-located, aligned sensor and exact synthetic pose; real odometry uncertainty and mounting offsets require extra handling. Thus **36 egocentric LiDAR sector neurons do not themselves constitute an allocentric border representation**.

Ray-casting in the teaching arena generates each $d_k$ by intersecting the ray with the enclosing boundary; it does not directly feed the true wall-distance function to the neuron. For a square whose walls are at $\pm2$ m, the geometric distances for an interior point are

$$
d_N=(2\ \mathrm{m})-y_r,\quad d_S=(2\ \mathrm{m})+y_r,\quad
d_E=(2\ \mathrm{m})-x_r,\quad d_W=(2\ \mathrm{m})+x_r.
$$

The interactive estimator instead uses **transformed, valid ray hits**. For example, with north selected,

$$
\widehat d_N=\max_{k:\,m_k=1}\bigl(p^w_{k,y}\bigr)-y_r.
$$

For east, south, and west, replace the north maximum by $\max_k p^w_{k,x}-x_r$, $y_r-\min_kp^w_{k,y}$, and $x_r-\min_k p^w_{k,x}$, respectively. With clean geometric returns from a completely visible square these reproduce the corresponding boundary distances. If a selected wall cannot be identified from valid observations, its range must remain **unknown**, not zero.

**Specific position and distance example.** Place the point robot at $(x_r,y_r)=(0,1.62)$ m in the square and select the north wall at $y=2$ m. The world-fixed boundary distance is $d_N=2-1.62=0.38$ m. If the robot faces north, forward LiDAR reads $0.38$ m; after a $180^\circ$ rotation at the **same location**, the forward ray reads $3.62$ m toward the south wall. The north-wall RF distance stays $0.38$ m in both cases. This shows why one body-relative beam is not itself a world-fixed border cell.

For the circular arena's optional **single-wall mode**, select a **90-degree arc** about its nominal north/east/south/west direction. Among valid world-frame returns lying on that arc, the model approximates

$$
\widehat d_w=\min_{k:\ \mathbf p_k^w\in\text{selected arc}}
\left\|\mathbf p_k^w-\begin{bmatrix}x_r\\y_r\end{bmatrix}\right\|_2.
$$

A continuous circle has radius $R=2$ m; its exact *nearest-anywhere-boundary* distance is $R-\sqrt{x_r^2+y_r^2}$, but **that is not generally the distance to a particular selected arc**. The 36-ray arc estimate can be slightly larger because the chosen arc is finite and LiDAR is sampled every 10 degrees.

**Implemented all-border estimator (default).** In the square, first estimate all four world-frame wall distances from valid LiDAR endpoints as above, then take their minimum:

$
\boxed{\widehat d_{\mathrm{border}}(x,y)=\min(\widehat d_N,\widehat d_S,\widehat d_E,\widehat d_W).}
$

The ideal geometric reference for an interior point is $d_{\mathrm{border}}=\min(2-y,2+y,2-x,2+x)$ m. In the circle, the ideal reference is $d_{\mathrm{border}}=R-\sqrt{x^2+y^2}$. The interactive calculation instead takes the **median radial norm** of valid world-frame LiDAR endpoints as the estimated circular radius $\widehat R$ and uses

$
\boxed{\widehat d_{\mathrm{border}}=\max\!\left(0,\widehat R-\sqrt{x_r^2+y_r^2}\right).}
$

These estimators use transformed scan hits and exact simulated robot pose; they do not pass an exact wall-distance oracle to the LIF neuron. In this complete, noiseless enclosing arena the method gives the intended border band. Missing or occluded boundaries need an explicit validity and geometry-identification policy before using such an estimate. **An all-border receptive field is a pooled engineering proximity representation, not the established tuning of a particular biological border cell.**

#### Derivation C — build the border neuron's Gaussian current RF

The border readout's preferred stimulus is *proximity to the nearest enclosing boundary* in the default all-border mode, or to the selected world-fixed boundary in optional single-wall mode. The teaching model **assumes** a normalized Gaussian envelope in that distance,

$$
q(d_w)=\exp\!\left[-\frac{d_w^2}{2\sigma_b^2}\right].
$$

The Gaussian **is a chosen response kernel**, not a result derived from the LiDAR physics or proof of biological Gaussian tuning. Setting $q(0)=1$, $I_{\mathrm{base}}=100$ pA, $G_b=180$ pA, and $\sigma_b=0.55$ m gives

$$
\boxed{I_w(d_w)=
\left[100+180
\exp\!\left(-\frac{d_w^2}{2(0.55\ \mathrm{m})^2}\right)\right]\mathrm{pA}.}
$$

**Additional worked example (a wall at $x=0$).** Let the robot be on the positive-$x$ side, so $d_w(x)=x$. With $\sigma_b=0.50$ m, $I_{\mathrm{base}}=100$ pA, and $G_b=180$ pA, the assumed input currents at $x=0.2$, $0.5$, and $1.0$ m are approximately **266.2, 209.2, and 124.4 pA**, respectively. The first two exceed the **150 pA** LIF threshold, so they support sustained spikes, whereas the last is subthreshold. These are **synthetic model predictions**, not measured border-neuron responses. This $0.50$ m width is a worked example; the interactive mazes use **$0.55$ m**.

Its **half-maximum of the Gaussian increment** occurs at

$$
q(d_{1/2})=\tfrac12
\ \Longrightarrow\
d_{1/2}=\sigma_b\sqrt{2\ln2}
=0.648\ \mathrm{m}.
$$

This $0.648$ m is a **one-sided distance from the wall**, not the diameter of the robot, nor the half-maximum width of the *firing-rate* curve. At $d_w=0.38$ m, for instance,

$$
I_w=100+180e^{-0.38^2/(2(0.55)^2)}
=241.8\ \mathrm{pA}.
$$

#### Derivation D — convert RF current into the actual LIF firing rate

With constant input current $I$, the LIF membrane equation is

$$
C_m\frac{dV}{dt}=-g_L(V-E_L)+I,\quad
\tau_m=\frac{C_m}{g_L}=0.020\ \mathrm{s},\quad
V_\infty=E_L+\frac{I}{g_L}.
$$

Between spikes, its exact constant-current solution after a reset is

$$
V(t)=V_\infty+(V_{\mathrm{reset}}-V_\infty)e^{-t/\tau_m}.
$$

Solving $V(t_{\mathrm{cross}})=V_{\mathrm{th}}$ for the next threshold crossing yields

$$
t_{\mathrm{cross}}=\tau_m\ln
\left(\frac{V_\infty-V_{\mathrm{reset}}}
{V_\infty-V_{\mathrm{th}}}\right).
$$

This formula is valid for **sustained firing only when** $I>I_{\mathrm{th}}$, where

$$
I_{\mathrm{th}}=g_L(V_{\mathrm{th}}-E_L)
=(10\ \mathrm{nS})(15\ \mathrm{mV})
=150\ \mathrm{pA}.
$$

The deterministic steady-state LIF rate (not the prescribed linear rate) is

$$
\boxed{
f_{\mathrm{LIF}}(I)=
\begin{cases}
\displaystyle\left[t_{\mathrm{ref}}+t_{\mathrm{cross}}(I)\right]^{-1},
& I>150\ \mathrm{pA},\\[2pt]
0,&I\le150\ \mathrm{pA}.
\end{cases}
}
$$

Consequently, the Gaussian RF current becomes **silent** beyond a computable border distance:

$$
\begin{aligned}
100+180e^{-d_{\mathrm{spike}}^2/(2\sigma_b^2)}&=150,\\
d_{\mathrm{spike}}
&=\sigma_b\sqrt{2\ln\left(\frac{180}{150-100}\right)}
=\boxed{0.880\ \mathrm{m}}.
\end{aligned}
$$

A border stimulus at $0.38$ m gives $I_w=241.8$ pA and $f_{\mathrm{LIF}}\approx46.8$ Hz. Compare the **world-wall RF** with the **body-sector RF** below. Each row uses a *separately interpreted* distance (distance along a body ray versus distance from a selected world boundary):

| Distance $d$ | Linear sector current $I_k$ | Sector LIF rate | Gaussian border current $I_w$ | Border LIF rate |
|---|---:|---:|---:|---:|
| 0.20 m | 272.8 pA | about 55.7 Hz | 268.5 pA | 54.5 Hz |
| 0.38 m | 266.3 pA | about 53.9 Hz | 241.8 pA | 46.8 Hz |
| 0.50 m | 262.0 pA | 52.6 Hz | 219.1 pA | 39.9 Hz |
| 0.80 m | 251.2 pA | about 49.5 Hz | 162.5 pA | 18.8 Hz |
| 1.00 m | 244.0 pA | about 47.4 Hz | 134.5 pA | **0 Hz** |
| 1.50 m | 226.0 pA | 42.0 Hz | 104.4 pA | **0 Hz** |

All listed rates are **ideal steady-state predictions**. The simulator advances the LIF state in 1 ms increments, so a finite 160 ms sample counts whole spikes and its measured frequency can deviate from the theoretical rate (especially after resets, at start-up, or near threshold).

#### Derivation E — from random exploration to a measured spatial rate map

The two teaching animations use a **seeded, stochastic, smooth-turning, boundary-aware exploration policy**, replacing the old predetermined lawnmower-like waypoints. For movement step $n$,

$$
\begin{bmatrix}x_{n+1}\\y_{n+1}\end{bmatrix}
=
\begin{bmatrix}x_n\\y_n\end{bmatrix}+
\ell\begin{bmatrix}\cos\psi_{n+1}\\\sin\psi_{n+1}\end{bmatrix},
\qquad \ell=0.107\ \mathrm{m},\ \Delta t=0.16\ \mathrm{s}.
$$

An occasional random destination is selected in the arena, including points near its boundary. With $\psi_{\mathrm{goal}}=\operatorname{atan2}(y_g-y_n,x_g-x_n)$, define a temporally correlated heading perturbation and bounded steering update:

$$
\begin{aligned}
\epsilon_{n+1}
&=\operatorname{clip}\!\left(0.85\epsilon_n+u_n,-0.16,0.16\right),\quad
u_n\sim\mathcal U(-0.07,0.07)\ \mathrm{rad},\\
\psi_{n+1}
&=\operatorname{wrap}\left[
\psi_n+\operatorname{clip}\left(
0.72\,\operatorname{wrap}(\psi_{\mathrm{goal}}-\psi_n)+\epsilon_{n+1},
-0.24,0.24\right)\right].
\end{aligned}
$$

The forward ray triggers an inward turn when its synthetic clearance falls below **0.34 m**. A final geometric guard keeps the *point robot* at least **0.15 m** from the boundary. Every random draw comes from a user-visible integer seed; the same seed and arena reproduce the **same trajectory**, while choosing a different seed changes it. **This geometric policy is not learned, and border-cell spikes do not control steering.**

Finally, each visited square spatial bin $B$ accumulates actual LIF spike counts $N_w(n)$ and occupation time:

$$
\boxed{\widehat f_w(B)=
\frac{\sum_{n:\,(x_n,y_n)\in B}N_w(n)}
{\sum_{n:\,(x_n,y_n)\in B}\Delta t}}
\qquad[\mathrm{Hz}].
$$

The full lab uses **27×27 bins** (about 14.8 cm pitch) and the guided tutorial uses **25×25 bins** (16 cm pitch); they use the *same* continuous geometry, RF current, and LIF parameters. **Unvisited bins are displayed blank**, not as zero-firing cells. This map is an occupancy-normalized observed **spike-rate** map, not a Gaussian artificially painted over the arena, and not synaptic plasticity.

Continue with [Section 7.9.7](#lidar-interactive-border-maze) to run the guided five-stage demonstration and the full robot maze. Record the random seed, boundary mode (and selected wall when applicable), trajectory, range mask, LIF spikes, and occupancy when making comparisons.


(lidar-interactive-border-maze)=

### 7.9.7 Interactive square and circular mazes: constructing a border-cell-like response

The following laboratory makes the connection between the [36-channel LiDAR model in Section 7.9.5](#lidar-lif-border) and the **world-fixed border-cell-like LIF model** concrete. The enclosure is either a **4 m × 4 m square** or a **circle of radius 2 m**. One robot follows a **seeded, stochastic, smooth-turning exploration trajectory** (rather than a predetermined raster sweep) while a simulated 360-degree LiDAR casts **36 rays spaced 10 degrees apart**. The robot starts at the arena center and samples varied interior/near-wall goals, with synthetic wall checks and a 0.15 m point-robot clearance guard. This is an illustrative navigation policy, **not a firing-driven motor controller**.

The experiment contains four stages, which can be revealed individually:

1. **Explore:** Move the robot along a path and record position, time, and heading.
2. **Measure:** Obtain the 36 body-relative ranges and project each valid ray endpoint to a world coordinate using the robot's pose.
3. **Encode:** Convert distance to input current and integrate a LIF neuron with membrane leak, voltage threshold, reset, and a 2 ms refractory period.
4. **Build a spatial firing map:** In **All borders** (default), estimate distance to the nearest enclosing wall or circular perimeter from world-frame transformed LiDAR returns; in **Single wall / arc**, estimate distance to the selected north/east/south/west boundary. Accumulate a position-conditioned **occupancy-normalized spike-rate map** as the robot explores.

For either boundary mode, use the Gaussian current equation derived in [Section 7.9.6](#lidar-complete-parameter-derivation) with $I_{\mathrm{base}}=100$ pA, $G_b=180$ pA, and $\sigma_b=0.55$ m. Its chosen Gaussian *current* half-maximum distance is $0.648$ m, while the LIF threshold produces sustained spikes for nearest-boundary or selected-wall distances below about $0.880$ m. The full numerical and analytical derivation—including **arena size, sensor range, 36 angular RFs, the Gaussian border RF, LIF threshold, firing rates, map bin width, and randomized trajectory equations**—is provided in [Section 7.9.6](#lidar-complete-parameter-derivation). For spatial bin $B$, the *measured simulation rate* is

$
\widehat r_w(B)=
\frac{\sum_{t:\mathbf{x}_t\in B} N_w(t)}
     {\sum_{t:\mathbf{x}_t\in B}\Delta t},
$

where $N_w(t)$ is the number of LIF spikes emitted during the time step $\Delta t=0.16$ s. **Unvisited bins remain blank**: a lack of occupancy is not evidence of a silent cell. The displayed field emerges gradually from accumulated robot observations, not from a fitted Gaussian heatmap.

**Worked rotation example.** In the square maze, put the robot at $(x,y)=(0,1.62)$ m near the *north* wall ($y=2$ m). With the robot initially facing north, its forward LiDAR ray measures $0.38$ m. After an exact $180^\circ$ turn at the **same position**, the forward ray measures $3.62$ m. But the **world-frame north-wall distance remains $0.38$ m** in both orientations. The world-wall current is

$
I_w=100+180\exp\left(-\frac{0.38^2}{2(0.55)^2}\right)
\approx 241.8\ \mathrm{pA},
$

giving an ideal steady-state border-LIF prediction of approximately **46.8 Hz** with the membrane parameters in Section 7.9.6. The experiment's **Test 180° turn** button reproduces this comparison in both arena shapes.

**Guided worked example — construct the border-cell-like response one stage at a time.** Before using the full research laboratory below, try the five-stage robot navigation walkthrough. Switch between the **4 × 4 m square** and **2 m radius circle**, then follow **Explore → Sense → Project → Spike → Map**. Advance the robot one movement step at a time or take 25/250 steps at once. Set a **random seed** to replay the same exploratory route, or choose **New random path** to change the route. The same trajectory, 36 LiDAR rays, default nearest-boundary or optional selected-wall distance, physical-unit LIF state and accumulated activity are carried through the stages. Stage 4 reveals the **160 ms membrane-voltage trace**, threshold, emitted spikes, injected current and expected steady-state rate; Stage 5 reveals the **actual occupancy-normalized firing-rate map**. This is a synthetic teaching construction, not experimentally recorded border cells or an SFN learning rule.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/border-cell-guided.html
:label: interactive-border-guided-frame
:class: border-guided-playground
:title: Guided robot navigation from LiDAR to LIF membrane dynamics and border-cell-like firing field
:width: 100%

```

[Open the guided border-cell walkthrough at full width](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/border-cell-guided.html).

**Run the interactive experiment.** Use **Play**, **Step once**, **Explore 100 steps**, or **Explore 500 steps** to extend a randomized trajectory and fill the firing map. Enter the same seed to reproduce a run; use **New random path** for a different route. Change the arena shape or boundary mode; selecting **Single wall / arc** reveals the N/E/S/W selector. Then use the four stage buttons to inspect the pipeline. The orange boundary marks the **entire square / circular enclosure** in All borders mode or the **selected world-fixed wall / arc** in Single wall / arc mode.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/border-cell-maze.html
:label: interactive-border-maze-frame
:class: border-maze-playground
:title: Interactive square and circular maze showing LiDAR to LIF spikes and a world-fixed border-cell-like rate map
:width: 100%

```

[Open the border-cell maze laboratory in a full-width page](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/border-cell-maze.html).

Compare a selected-wall model and a forward-range control at matched positions before and after a turn in [Lab 9 — Border Cells](../notebooks/border_cells.ipynb).

**Interpretation and limits.** The demonstration uses **idealized robot pose**, an **externally chosen all-border or single-world-boundary mode**, noise-free geometric ray casting, finite 10-degree angular sampling, and a **seeded random-goal policy with geometric collision guarding** (not a learned control policy). Circular-arc distances are approximated from discrete projected hits. The 36 channels are egocentric sensor neurons; the additional *single* border-response LIF readout is allocentric by construction, but **All borders pools across the enclosure** and should not be presented as the tuning of an experimentally identified single-wall-selective cell. **Accumulating spikes into a spatial map is not synaptic learning.** A research extension should estimate pose and boundary identity under uncertainty, specify a neural learning rule, and compare learned field stability with frozen and shuffled controls. A biological border-cell claim would require independent neural recordings [[16]](02-spatial-cells.md#spatial-ref-12).


(id-8-10-connect-the-encoder-to-spatial-representations)=
## 7.10 Connect the encoder to spatial representations

For planar robot pose $(x_r,y_r,\psi)$ and a sensor aligned at the robot origin, a valid ray endpoint is

$$
x_w=x_r+d\cos(\theta+\psi),\qquad
 y_w=y_r+d\sin(\theta+\psi).
$$

For $(x_r,y_r)=(1,2)$ m, $\psi=90^\circ$, $\theta=0$, and $d=1$ m, the endpoint is $(1,3)$ m. A forward beam changes world direction when the robot turns.

With a real mounting offset and timestamp, the corresponding rigid-transform statement is

$$
\begin{bmatrix}\mathbf p_w\\1\end{bmatrix}
=T_{wb}(t_i)T_{bs}\begin{bmatrix}\mathbf p_s\\1\end{bmatrix}.
$$

$T_{bs}$ maps sensor coordinates into the body frame, and $T_{wb}(t_i)$ maps body coordinates into the world at ray time $t_i$. The transform is a modeling extension that makes the lecture's position, attitude, and timing requirements explicit.

A **36-channel sensory encoder, even when implemented with LIF neurons, is not itself a place-cell, grid-cell, or biological border-cell model**. Linking it to [Chapter 4: Spatial Cells and Their Models](02-spatial-cells.md) needs an explicit representation and test. For example, does a candidate border response stay tied to the same world boundary when the robot changes heading? Pose errors and scan distortion can imitate a changing spatial representation.

For a reproducible experiment, retain the raw scan and timestamps, mounting transform, validity mask, sector aggregation rule, prescribed activity, emitted events, and motor command. First test the sensor-to-neural mapping in replay; only then judge learning or navigation. A controller receiving simulator ground-truth object labels instead of the scan is solving a different problem.

**Interactive follow-through.** Run both square/circular robot demonstrations in [Section 7.9.7](#lidar-interactive-border-maze), then use the 180-degree turn test to distinguish egocentric rays from an environment-related boundary response. The observed spatial firing map is computed from model spikes and occupancy; it is not a biological recording or a trained synaptic network.

(id-8-11-additional-reading-materials)=
## 7.11 Additional Reading Materials

Read lecture slides 2-9 for ranging and scanning; 12-19 for wavelength and conventional scanning hardware; 22-29 for survey applications and returns; 30-35 for parameters and point clouds; and 36-44 for strengths and failure modes [[1]](#lidar-ref-1). The embedded videos preserve the source lecture links, while their adjacent questions are teaching prompts rather than transcripts.

For implementation, read the complete `LaserScan` definition [[5]](#lidar-ref-2). For additional context, consult the MathWorks overview [[3]](#lidar-ref-3), NEON's waveform tutorial [[2]](#lidar-ref-4), and FDA laser guidance [[4]](#lidar-ref-5). The source PDF and PPTX share 56 slide positions; the filename says Topic 6 while the title slide says Topic 5. Citations in this chapter use **1-based slide order**, not the offset printed footer.

Continue to [Chapter 8](09-nengo-ros-gazebo.md) for simulator integration.

(85-exercises)=
## 7.12 Exercises

1. Compute the prescribed rate at 1.5 m and compare it with 4 m.
2. Compare minimum range with median range when one ray is an outlier.
3. Rotate the synthetic scan by 90 degrees. Which quantities should change in body and world coordinates?
4. Explain why `inf`, `nan`, and a valid maximum-range measurement may require different handling for a particular sensor.
5. Compute range from a 100 ns round-trip delay. Explain why dividing by two is necessary.
6. A receiver distinguishes two returns separated by 1 ns. Compute their ideal range separation and explain why this is not automatically its absolute range accuracy.
7. Identify the transmitter, receiver, scanner, and electrical processing path in the component figure. Distinguish hardware elevation channels from neural angular sectors.
8. Explain why 36 neural angular sectors do not require a LiDAR with 36 physical laser beams. How should multiple valid rays within a sector be combined, and what should be recorded when a sector has no valid returns?
9. Interpret red, yellow, and green in the tree-return illustration. Explain why the strongest return need not be the first return.
10. Compare FOV with angular spacing. Compute the equal-range separation at 10 m for rays 1 degree apart and 10 degrees apart.
11. Determine the sector indices for $-180^\circ$, $-175^\circ$, $0^\circ$, $90^\circ$, $179^\circ$, and $180^\circ$ using the chapter's convention.
12. Feed ranges $[0.8,3.0,\mathrm{NaN},5.0]$ at angles $[0^\circ,90^\circ,0^\circ,179^\circ]$ into the encoder. Report the valid sectors and rates.
13. Compute the expected count in 500 ms at 42.8 Hz and the probability of at least one event in a 1 ms bin. Explain why an expected count need not be an integer.
14. A robot moves at 1 m/s and rotates at 90 degrees/s during a 100 ms scan. Calculate the translation and heading change; identify the metadata needed to account for acquisition time.
15. Transform the 1 m forward ray for the pose given in Section 7.10. Explain what changes when the LiDAR is mounted away from the body origin.
16. Design a replay test using a sequence of simulated LiDAR scans that separates missing returns, spurious close returns, and neural-encoding errors. State which information is available to the encoder and which simulator variables are used only for evaluation.

[Worked solutions](solutions-embodied.md#lidar-solutions) are provided at the end of the book.

**Source provenance (not part of the bibliographic entries).** Reference [1] is based on the author-supplied PowerPoint *Neuromorphic Robotic Systems-Topic 6 Introduction to LIDAR.pptx* and its matching PDF (56 slides; publication date not specified). Source images, animation frames, video identifiers, and original credits remain documented in `assets/lidar-lecture/manifest.json`. The older LiDAR Toolbox URL in the lecture redirects to the updated MathWorks overview cited in [3].

## References

(lidar-ref-1)=

[1] H. An, “Neuromorphic Robotic Systems: Introduction to LiDAR,” course lecture slides, Dept. Electr. Comput. Eng., Michigan Technological University, Houghton, MI, USA, n.d.

(lidar-ref-4)=

[2] L. A. Wasser, “The Basics of LiDAR - Light Detection and Ranging - Remote Sensing,” *National Ecological Observatory Network*. [Online]. Available: [NEON LiDAR tutorial](https://www.neonscience.org/resources/learning-hub/tutorials/lidar-basics). Accessed: Nov. 13, 2026.

(lidar-ref-3)=

[3] The MathWorks, Inc., “Introduction to Lidar,” *MATLAB and Simulink Documentation*. [Online]. Available: [Official overview](https://www.mathworks.com/help/pointcloud/gs/lidar-processing-overview.html). Accessed: Nov. 13, 2026.

(lidar-ref-5)=

[4] U.S. Food and Drug Administration, “Frequently Asked Questions About Lasers.” [Online]. Available: [FDA safety guidance](https://www.fda.gov/radiation-emitting-products/laser-products-and-instruments/frequently-asked-questions-about-lasers). Accessed: Nov. 13, 2026.

(lidar-ref-2)=

[5] ROS 2 contributors, “LaserScan message,” *sensor_msgs*, ROS 2 Jazzy. [Online]. Available: [Official message definition](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/LaserScan.msg).
