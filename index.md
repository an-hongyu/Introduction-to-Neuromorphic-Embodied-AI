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
| [1. Neurons and Synapses](chapters/01-neuroscience-background.md) | What are neurons, spikes, and synapses? | Membrane potential constant and neurotransmitters|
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
| [8. Nengo, ROS 2, and Gazebo](chapters/09-nengo-ros-gazebo.md) | One executable Nengo neuron and a staged simulator integration guide |
| [9. An Associative Learning Robot](chapters/10-associative-learning-robot.md) | A controlled cue-pairing experiment and robot validation protocol |
| [10. LIF Probability Multiplication — Private](chapters/11-lif-probability-multiplication.md) | Author-only research chapter; sign in to read within the book |

## Explore models within Chapter 4

The [grid-to-place model and interactive experiment in Chapter 4](chapters/02-spatial-cells.md#grid-place-live-example) follows Liu et al.'s model family with complete equations, parameter definitions, an embedded interactive page, and an editable notebook. Change grid spacing, orientation, phase, gain, offset, weights, and readout threshold. Compare repeated grid peaks with a designed place-like output and identify which assumptions are fixed rather than learned.

## Computational laboratories

- [Lab 1 · Leaky Integrate-and-Fire Neuron](notebooks/lif_neuron.ipynb) explores membrane integration, threshold, and reset.
- [Lab 2 · Visual Perception](notebooks/visual_perception.ipynb) maps RGB cue features to LIF responses.
- [Lab 3 · LiDAR Encoding](notebooks/lidar_encoding.ipynb) maps scan ranges to 36 sensory channels with validity masks.
- [Lab 4 · Vibration Encoding](notebooks/vibration_encoding.ipynb) detects vibration using a trailing RMS window.
- [Lab 5 · Fear Conditioning with a Mobile Robot](notebooks/hebbian_learning.ipynb) pairs light and vibration, then tests whether light alone triggers the robot to reverse.
- [Lab 6 · Spatial Cell Models — Place Cells](notebooks/place_cells.ipynb) estimates a firing field from simulated trajectories and spikes.
- [Lab 7 · Spatial Cell Models — Grid-to-Place Mapping](notebooks/grid_to_place.ipynb) explores grid geometry and a weighted place-like readout.
- [Lab 8 · Spatial Cell Models — Head-Direction Cells](notebooks/head_direction_cells.ipynb) recovers preferred yaw under uneven heading exposure.
- [Lab 9 · Spatial Cell Models — Border Cells](notebooks/border_cells.ipynb) tests a world-fixed wall response against a forward-range control.
- [Lab 10 · Spatial Cell Models — Speed Cells](notebooks/speed_cells.ipynb) uses heading-balanced trials to test apparent speed tuning.

Read the [Neuromorphic Embodied AI overview](chapters/01-introduction.md) for the closed-loop robot context and the [development roadmap](chapters/roadmap.md) for later topics.

## Learning outcomes

- Explain the distinction between biological findings and idealized computational models.
- Generate place-cell firing-rate fields and stochastic spike trains.
- Examine how occupancy, spike counts, and sampling affect spatial tuning estimates.
- Develop toward grid, head-direction, boundary, speed, and time-cell models.
- Integrate spatial representations with spiking learning and robot navigation.

## For students and researchers

The labs assume introductory Python, linear algebra, elementary probability, and basic neuroscience vocabulary. They use NumPy and Matplotlib and run on a standard laptop or Google Colab. The [Nengo companion notebook](notebooks/nengo_single_neuron.ipynb) includes installation instructions.

> **Project status.** The book has nine public chapters, a private Chapter 10, and ten numbered labs. Chapter 4 covers spatial-cell models. Chapter 10 is available only to the author's authorized account. The ROS 2/Gazebo material provides integration and evaluation guides for future validation of a complete simulated robot. The roadmap lists advanced topics and plans for presenting Spike Flow Networks as a research framework.

## Citation

Hongyu An, *Introduction to Neuromorphic Embodied AI*, online textbook, first teaching release, 2026. [Online]. Available: [published textbook](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/).
