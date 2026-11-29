---
title: Course-to-Book Reading Map
---

# Course-to-Book Reading Map

This map connects the supplied course lectures and final project to the textbook. Lecture filenames and internal topic numbers are not always consistent, and the course folders contain overlapping published and lecture copies. Use **topic names and scientific content** rather than assuming that a filename's number is the final teaching order.

## Topic crosswalk

| Course material | Textbook destination | Worked activity and present scope |
|---|---|---|
| Introduction; neurons | [Chapter 1](01-neuroscience-background.md) | Membrane voltage, threshold, temporal/spatial integration, original biological schematics |
| Synapses; associative learning and plasticity | [Chapters 1](01-neuroscience-background.md) and [3](04-hebbian-learning.md) | Transmission, excitation/inhibition, bounded learning versus Oja/STDP |
| Spatial representations | [Chapter 4](02-spatial-cells.md) | Primary evidence and each cell type's model, grid-to-place interaction, occupancy normalization, and spatial notebooks |
| Hodgkin–Huxley model | [Chapter 2, HH section](03-computational-neuron-models.md#fig-hh-course-dynamics) | Complete gates/units, RK4 notebook, sodium ablation and convergence checks |
| Leaky integrate-and-fire model | [Chapter 2](03-computational-neuron-models.md) | RC circuit, embedded interactive experiment, temporal and multisource integration |
| Hebbian's Rule (Topic 3-3) | [Chapter 3](04-hebbian-learning.md) | Lecture-based pairing/EPSP protocol, four potentiation/depression rate-threshold diagrams, smooth postsynaptic rate threshold, STDP spike-order figure; outer-product memory and visual–vibration association |
| Visual Perception I/II | [Chapter 5](06-visual-perception.md) | Lecture-based light and imaging, CCD/CMOS/Bayer, tristimulus and color matching, image arrays, mean/Gaussian filters, chroma keying, and the existing RGB-to-LIF experiment |
| IMU | [Chapter 6](07-inertial-sensing.md) | Units/frames, gravity limitations, causal RMS vibration detector |
| LiDAR | [Chapter 7](08-lidar-encoding.md) | Lecture ranging, scanning, point clouds, original images/animations/videos, weather, motion distortion, and return ambiguities; 36-sector encoding with validity masks and coordinate transforms |
| ROS, Nengo, Gazebo project preparation | [Chapter 8](09-nengo-ros-gazebo.md) | Executed single-cell Nengo notebook; simulator integration milestones and message contract |
| Final associative robot project | [Chapter 9](10-associative-learning-robot.md) | CS/US protocol, executed NumPy/LIF example, controls, frozen evaluation, Gazebo extension guide |

The foundation sequence is Neurons and Synapses (Chapter 1), Computational Models of Neurons (Chapter 2), Hebbian Learning and Synaptic Plasticity (Chapter 3), and Spatial Cells and Their Models (Chapter 4). Sensory and implementation material follows them rather than inserting an unexplained coding laboratory ahead of neuron models. Spatial-cell research remains central: sensory measurements are explicitly distinguished from place/grid/border representations.

(eight-executable-laboratories)=
## Computational laboratories

| Laboratory | Notebook | Main experiment |
|---|---|---|
| 1 | [Leaky Integrate-and-Fire Neuron](../notebooks/lif_neuron.ipynb) | RC dynamics, temporal and multisource integration, analytical firing rate |
| 2 | [Visual Perception](../notebooks/visual_perception.ipynb) | RGB cue features and the resulting LIF spike counts |
| 3 | [LiDAR Encoding](../notebooks/lidar_encoding.ipynb) | 36 scan sectors, distance-to-rate mapping, and an explicit validity mask |
| 4 | [Vibration Encoding](../notebooks/vibration_encoding.ipynb) | Stationary bias calibration and causal trailing RMS |
| 5 | [Hebbian Learning and Associative Learning](../notebooks/hebbian_learning.ipynb) | Partial-cue recall, an illustrative STDP window, and [paired-cue conditioning](../notebooks/conditioning.ipynb) |
| 6 | [Spatial Cell Models — Place Cells](../notebooks/place_cells.ipynb) | Synthetic trajectory, stochastic spikes, and an occupancy-normalized rate map |
| 7 | [Spatial Cell Models — Grid-to-Place Mapping](../notebooks/grid_to_place.ipynb) | Cosine grid geometry, weighted readout, and periodic-alias controls |
| 8 | [Spatial Cell Models — Head-Direction Cells](../notebooks/head_direction_cells.ipynb) | Circular tuning, uneven heading exposure, and spikes per second |
| 9 | [Spatial Cell Models — Border Cells](../notebooks/border_cells.ipynb) | Matched positions before and after a turn, with selected-wall and forward-range maps |
| 10 | [Spatial Cell Models — Speed Cells](../notebooks/speed_cells.ipynb) | Speed from displacement, firing-rate gain, and a heading-balanced control |

Download the notebooks for local editing or use their Colab links. The publishing workflow runs the lab notebooks and companions.

### Lab guides and companion notebooks

| Resource | What to use it for |
|---|---|
| [Computational Models of Neurons guide](computational-neuron-models-lab.md) | Lab 1 model selection, units, and exercises |
| [Place Cell Experiment Guide](04-place-cells.md) | Lab 6 experimental procedure and exercises |
| [Paired Cues and LIF Readout](../notebooks/conditioning.ipynb) | Lab 5 controls for paired, unpaired, and frozen learning |
| [Hodgkin–Huxley Mechanisms](../notebooks/hodgkin_huxley.ipynb) | Gates, signed ionic currents, sodium ablation, and time-step refinement |
| [Integrated Sensory Encoding](../notebooks/sensory_encoding.ipynb) | RGB, vibration, and LiDAR examples together |
| [One LIF Neuron in Nengo](../notebooks/nengo_single_neuron.ipynb) | Nengo's normalized-current convention and analytical firing-rate check |

## What has and has not been demonstrated

Python figures and assertions test explicitly chosen teaching models on synthetic data. They do not validate biological cell identity, camera accuracy, navigation, a Gazebo world, or a neuromorphic hardware deployment. Chapter 8 provides the integration contract, and Chapter 9 specifies the evidence required before claiming a completed robot experiment. Hardware, rodent calibration, and advanced spatial-memory networks remain labeled planned in the [roadmap](roadmap.md).

## Additional Reading Materials

Use the [reference-book reading map](roadmap.md#reference-book-reading-map) for biological and computational background. The explanations, code, and newly generated figures are original teaching material; source books and course slide PDFs are not redistributed.
