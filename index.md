---
title: Introduction to Neuromorphic Embodied AI
---

# Introduction to Neuromorphic Embodied AI

**From Biological Neural Systems to Self-Learning Robots**

*An open, computational textbook by Hongyu An*

```{image} assets/cover-brain-approved.png
:alt: Introduction to Neuromorphic Embodied AI by Hongyu An, 2026, with the author-approved glowing neural-network brain on a dark teal grid background
:width: 100%
```

## Learn spatial intelligence by building it

How can a robot form a spatial representation, remember where it has been, and learn to navigate from experience? This book connects biological spatial cognition to computational cell models, spiking neural networks, associative learning, and robotic control.

Each computational chapter links **biological evidence**, **explicit assumptions**, **mathematical models**, **executable Python**, and **experiments**. No biological claim should be inferred solely from the behavior of a simulation.

**Before you begin:** [Read the Preface — Toward Robots That Learn from Experience](chapters/preface.md) for the author's three-year teaching perspective, the motivation for reliable on-device learning, and guidance on using the book.

:::{card} Start here
Begin with [Chapter 1: Neurons and Synapses](chapters/01-neuroscience-background.md), then study [Chapter 2: Computational Models of Neurons](chapters/03-computational-neuron-models.md), [Chapter 3: Hebbian Learning and Synaptic Plasticity](chapters/04-hebbian-learning.md), and [Chapter 4: Spatial Cells and Their Models](chapters/02-spatial-cells.md).
:::

## A four-chapter foundation

| Chapter | Central question | Worked material |
|---|---|---|
| [1. Neurons and Synapses](chapters/01-neuroscience-background.md) | What are neurons, spikes, and synapses? | Membrane voltage, integration, and synaptic transmission |
| [2. Computational Models of Neurons](chapters/03-computational-neuron-models.md) | How do equations produce neural activity? | Poisson counts, LIF, Hodgkin–Huxley Model, and Izhikevich model|
| [3. Hebbian Learning and Synaptic Plasticity](chapters/04-hebbian-learning.md) | How can experience change connections? | Association, Oja, STDP, eligibility traces, and paired-cue controls |
| [4. Spatial Cells and Their Models](chapters/02-spatial-cells.md) | How is activity related to space, movement, and time? | Biological recordings, per-cell models, grid-to-place interaction, and occupancy calculations |

The neuroscience background draws on *Principles of Neural Science*, fifth edition. Equations, figures, and worked examples connect biological concepts to reproducible computational assumptions.

## From course topics to an embodied experiment

The [course-to-book reading map](chapters/course-reading-map.md) connects lectures, worked examples, and the final project. Continue with the following chapters after the four foundations.

| Chapter | What you build or evaluate |
|---|---|
| [5. Visual Perception](chapters/06-visual-perception.md) | RGB cue features and LIF responses |
| [6. Inertial Sensing](chapters/07-inertial-sensing.md) | A causal vibration detector with units and timing |
| [7. LiDAR Encoding](chapters/08-lidar-encoding.md) | Thirty-six sectors, missing-data masks, and coordinate frames |
| [8. Nengo, ROS 2, and Gazebo](chapters/09-nengo-ros-gazebo.md) | One Nengo neuron and a [LiDAR-to-LIF closed-loop project](chapters/ros2-lidar-closed-loop.md), with automated simulator acceptance |
| [9. An Associative Learning Robot](chapters/10-associative-learning-robot.md) | A controlled cue-pairing experiment and robot validation protocol |
| [10. Biological Calibration and Validation](chapters/14-animal-navigation-calibration.md) | Rodent T-maze and Barnes-maze behavior, plus spatial-cell recordings for model calibration |

## Explore models within Chapter 4

The [grid-to-place model and interactive experiment in Chapter 4](chapters/02-spatial-cells.md#grid-place-live-example) follows Liu et al.'s model family with complete equations, parameter definitions, an embedded interactive page, and an editable notebook. Change grid spacing, orientation, phase, gain, offset, weights, and readout threshold. Compare repeated grid peaks with a designed place-like output and identify which assumptions are fixed rather than learned.

(computational-laboratories)=
## Lab Part I · Computational Modeling Laboratories

- [Lab 1 · Leaky Integrate-and-Fire Neuron](notebooks/lif_neuron.ipynb) explores membrane integration, threshold, and reset.
- [Lab 2 · Visual Perception](notebooks/visual_perception.ipynb) maps RGB cue features to LIF responses.
- [Lab 3 · LiDAR-to-LIF Interactive Experiment](notebooks/lidar_encoding.ipynb) follows one forward LiDAR beam from wall distance to current and spikes in the browser. The 36-sector encoder is developed in Chapter 7.
- [Lab 4 · Vibration Encoding](notebooks/vibration_encoding.ipynb) detects vibration using a trailing RMS window.
- [Lab 5 · Fear Conditioning with a Mobile Robot](notebooks/hebbian_learning.ipynb) pairs light and vibration, then tests whether light alone triggers the robot to reverse.
- [Lab 6 · Spatial Cell Models — Place Cells](notebooks/place_cells.ipynb) estimates a firing field from simulated trajectories and spikes.
- [Lab 7 · Spatial Cell Models — Grid-to-Place Mapping](notebooks/grid_to_place.ipynb) explores grid geometry and a weighted place-like readout.
- [Lab 8 · Spatial Cell Models — Head-Direction Cells](notebooks/head_direction_cells.ipynb) recovers preferred yaw under uneven heading exposure.
- [Lab 9 · Spatial Cell Models — Border Cells](notebooks/border_cells.ipynb) converts the nearest valid range in a circular arena into LIF spikes and an occupancy-normalized perimeter response.
- [Lab 10 · Spatial Cell Models — Speed Cells](notebooks/speed_cells.ipynb) uses heading-balanced trials to test apparent speed tuning.

## Lab Part II · Biological Calibration and Validation

[Compare and calibrate computational models against recorded animal neural activity and behavior](chapters/14-animal-navigation-calibration.md).

## Lab Part III · Embodied AI System Integration

[ROS 2 and Gazebo integration laboratories](chapters/embodied-ai-system-integration.md) (planned).

Read the [Neuromorphic Embodied AI overview](chapters/01-introduction.md) for the closed-loop robot context and the [development roadmap](chapters/roadmap.md) for later topics.

## Learning outcomes

- Explain the distinction between biological findings and idealized computational models.
- Generate place-cell firing-rate fields and stochastic spike trains.
- Examine how occupancy, spike counts, and sampling affect spatial tuning estimates.
- Construct spatial and temporal tuning models and explain what their inputs and validation establish.
- Integrate spatial representations with spiking learning and robot navigation.

## For students and researchers

The executable labs assume introductory Python, linear algebra, elementary probability, and basic neuroscience vocabulary. They use NumPy and Matplotlib and run on a standard laptop or Google Colab. Lab 3 is a browser-only experiment; the other numbered labs contain executable Python, and several also offer browser companions. The [lab preparation and run guide](chapters/course-reading-map.md#laboratory-run-modes) identifies prerequisites, output artifacts, and how to save each experiment. The [Nengo companion notebook](notebooks/nengo_single_neuron.ipynb) includes installation instructions.

> **Project status.** The book has ten chapters and ten numbered labs. Chapter 4 covers spatial-cell models, and Chapter 10 provides animal-navigation recordings, replay examples, and calibration activities. Chapter 8 supplies a minimal ROS 2/Gazebo LiDAR-to-LIF project and automated acceptance procedure that records sensor, neural, command, and odometry evidence. The broader associative robot, physical-robot transfer, and measured neuromorphic-hardware deployment require further experiments. The roadmap distinguishes these available materials from further teaching and validation work.

<!-- exercise-center-home -->
## Exercises and interactive questions

[Open the exercise center](exercises/index.md) for 120 interactive multiple-choice questions, immediate feedback and explanations, and the original chapter and laboratory exercises with expandable worked answers.

## Citation

Hongyu An, *Introduction to Neuromorphic Embodied AI*, online textbook, first teaching release, 2026. [Online]. Available: [published textbook](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/).
