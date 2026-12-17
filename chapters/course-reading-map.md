---
title: How to use this book
---

# How to use this book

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
| ROS, Nengo, Gazebo project preparation | [Chapter 8](09-nengo-ros-gazebo.md) | Executed single-cell Nengo notebook; [LiDAR-to-LIF ROS project](ros2-lidar-closed-loop.md), automated acceptance, and measured-response evaluation |
| Final associative robot project | [Chapter 9](10-associative-learning-robot.md) | CS/US protocol, executed NumPy/LIF example, controls, frozen evaluation, Gazebo extension guide |
| Animal navigation and model calibration | [Chapter 10](14-animal-navigation-calibration.md) | T-maze choices and spikes, Barnes-maze goal reversal, and animal recordings for Labs 6–10 |

The foundation sequence is Neurons and Synapses (Chapter 1), Computational Models of Neurons (Chapter 2), Hebbian Learning and Synaptic Plasticity (Chapter 3), and Spatial Cells and Their Models (Chapter 4). Sensory and implementation material follows them rather than inserting an unexplained coding laboratory ahead of neuron models. Spatial-cell research remains central: sensory measurements are explicitly distinguished from place/grid/border representations.

(eight-executable-laboratories)=
(computational-laboratories)=
## Lab Part I · Computational Modeling Laboratories

| Lab and guide | Working mode | Prepare first | Main output artifacts |
|---|---|---|---|
| [1 · Leaky Integrate-and-Fire Neuron](../notebooks/lif_neuron.ipynb) | Python; browser companion in Chapter 2 | Chapter 1 and Chapter 2 LIF/RC sections; exponentials and units | Voltage/events, current–rate curve, and time-step/parameter comparison |
| [2 · Visual Perception](../notebooks/visual_perception.ipynb) | Python | Lab 1 and Chapter 5 color encoding; RGB normalization | Hue/rate calculation, color raster, and red-feature/LIF comparison |
| [3 · LiDAR-to-LIF Interactive Experiment](../notebooks/lidar_encoding.ipynb) | **Browser only** | Lab 1 and Chapter 7 ranging; distance, period, and rate | One-beam distance/current/rate table and voltage/spike view |
| [4 · Vibration Encoding](../notebooks/vibration_encoding.ipynb) | Python and browser companion | Lab 1 and Chapter 6; sample intervals and RMS | Acceleration/RMS/current/spikes and a window/gain comparison |
| [5 · Fear Conditioning with a Mobile Robot](../notebooks/hebbian_learning.ipynb) | Python and browser companion | Chapter 3 and Labs 1, 2, and 4 | Paired/unpaired/frozen weight histories and frozen-cue behavior |
| [6 · Spatial Cell Models — Place Cells](../notebooks/place_cells.ipynb) | Python | Chapter 4 place fields; Poisson counts and occupancy | Trajectory, spikes, occupancy, estimated rate map, and seed comparison |
| [7 · Spatial Cell Models — Grid-to-Place Mapping](../notebooks/grid_to_place.ipynb) | Python and Chapter 4 browser companion | Chapter 4 grid/readout equations; angles and weighted means | Input fields, three readout conditions, and a parameter comparison |
| [8 · Spatial Cell Models — Head-Direction Cells](../notebooks/head_direction_cells.ipynb) | Python and browser companion | Chapter 4 heading models and Lab 1; circular angles | True/decoded yaw, LIF raster, exposure, and directional tuning |
| [9 · Spatial Cell Models — Border Cells](../notebooks/border_cells.ipynb) | Python and browser companion | Chapter 7 LiDAR-to-LIF model and Lab 1; occupancy | Circular-arena trajectory/scan, emitted-spike rate map, and distance tuning |
| [10 · Spatial Cell Models — Speed Cells](../notebooks/speed_cells.ipynb) | Python | Chapter 4 speed models and Lab 8 tuning controls | Balanced/confounded tuning curves, slopes, and sampling variation |

Each guide includes a submission checklist and links to interpretation help. Chapter 7 contains the full 36-sector LiDAR encoder; Lab 3 isolates one beam so its sensor-to-neuron calculation can be inspected directly.

(laboratory-run-modes)=
## Prepare and choose a working mode

**Python notebooks.** Download the notebook or open its Colab link. Start with **Run All** in a fresh kernel, then put parameter changes in the documented editable cells and rerun the cells that generate the results. Save the edited notebook so another reader can reproduce those choices. The baseline assertions sometimes use independent reference parameters: passing them does not mean a changed experiment must reproduce the baseline output.

**Browser experiments.** Use the embedded page or its full-width link, set the controls, and reset or begin a new run when comparing accumulated activity under different settings. The browser and Python companion are separate runs; they do not share live state. Record the mode used, and match parameters, timing, and seeds before expecting agreement. A browser image is useful evidence of what you saw, while the experiment record preserves the settings and results needed to interpret it.

**Lab 3 is browser-only.** Its downloadable `.ipynb` contains Markdown instructions and the browser link, with no Python cells to execute. Use the published experiment for this lab and Chapter 7 for the 36-sector implementation.

**ROS/Gazebo project.** After Lab 3, the [closed-loop companion](ros2-lidar-closed-loop.md) connects its one-beam calibration to simulated motion. It requires the separate Ubuntu/ROS/Gazebo environment documented there; it is not a notebook or a Colab activity. Keep its measured simulator logs separate from browser and Python lab runs.

**Mathematical preparation.** Before the LIF derivation, check that you can convert milliseconds to seconds, interpret exponential decay, and distinguish current, voltage, conductance, capacitance, and firing rate. The HH section additionally uses derivatives, coupled differential equations, finite limits, and numerical integration; use its worked example and companion notebook alongside the derivation. Hebbian learning needs vector/matrix shapes and an outer product. Spatial labs need angle wrapping, conditional counts, and division by exposure time. For example, 50 Hz over 0.02 s gives an expected count of 1, while 25 observed spikes over 5 s gives an observed rate of 5 Hz; neither statement specifies the individual event times.

(laboratory-submissions)=
## Save and submit a reproducible experiment

Use **Save experiment** in a browser lab or the final export cell in a Python notebook to create a JSON experiment record. The record is tagged `neai.experiment.v1` and includes the selected configuration, units, and available results. Software/version information is included when known; an unavailable source commit is recorded as `null`. Preserve the record from each condition before changing the experiment. Existing source-data ZIP files and legacy CSV downloads are separate evidence, not replacements for your chosen configuration.

For each lab, submit the following together:

1. The baseline and changed-condition experiment records, with the parameter difference and working mode identified. Include seeds and observation duration where they apply.
2. The plots or browser views named in that lab's checklist, with axes, units, and comparable color scales. Save the edited notebook for Python work.
3. A short interpretation: prediction, observed result, explanation, and one limitation or failure case. Separate analytically expected values from measurements made in your run.

Missing exposure, unavailable metadata, and a run with no spike are different cases. Preserve missing quantities as missing; report a zero count only when a valid observation actually contains zero events. Do not substitute an invented latency or preferred angle when the quantity cannot be estimated. The [lab solutions](solutions-laboratories.md) give expected trends and checks rather than universal results for every parameter choice.

## What has and has not been demonstrated

Python figures, browser experiments, and assertions test explicitly chosen teaching models on synthetic data. Chapter 10 separately supplies animal recordings, replay examples, and calibration activities. Chapter 8 also supplies the [LiDAR-to-LIF ROS/Gazebo project](ros2-lidar-closed-loop.md), with an automated acceptance procedure and saved run artifacts. Its sensor–neuron–motor behavior must be assessed from measured simulator telemetry. These materials do not by themselves validate biological cell identity, camera accuracy, learned navigation, or a neuromorphic hardware deployment. Chapter 9 specifies the additional evidence needed for the associative robot.

## Additional Reading Materials

This book does not redistribute the source books or course slide PDFs.

(reference-book-reading-map)=
### Reference-book reading map

The following editions were supplied as course references. The reading selections connect biological explanation, mathematical abstraction, and reproducible experiments; each book has a different emphasis. The current online edition of a living textbook may differ from the supplied snapshot.

| Reference | Selected reading | Role in this textbook |
|---|---|---|
| *Principles of Neural Science*, 5th ed. [[1]](#reading-ref-1) | Chs. 2, 4, 6–8, and 10 | Biological foundations: neurons, membrane signaling, and synapses in Chapter 1 |
| *Neuroscience: Exploring the Brain*, 4th ed. [[2]](#reading-ref-2) | Chs. 2–5; Ch. 25 for learning | An accessible route from cellular structure to resting voltage, action potentials, transmission, and plasticity |
| *Computational Neuroscience: A First Course* [[3]](#reading-ref-3) | Ch. 1; Ch. 2; Secs. 4.3–4.4; Ch. 5 | Membrane equations and reduced models; tuning; association and Oja's rule; population representations |
| *Computational Cognitive Neuroscience*, 1st ed. [[4]](#reading-ref-4) | Chs. 2–4; Ch. 8 | The conceptual progression from neuron to network, learning mechanism, and memory |
| *Artificial Intelligence in the Age of Neural Networks and Brain Computing* [[5]](#reading-ref-5) | Ch. 1, “Nature's Learning Rule: The Hebbian-LMS Algorithm”; Ch. 6, “Evolving and Spiking Connectionist Systems for Brain-Inspired Artificial Intelligence” | Supplementary perspectives on learning algorithms, spike representations, and network design |

For beginners, read the cellular foundations first, then work through the neuron-model guide and LIF notebook. Compare the Place Cell notebook's imposed spatial rate with the dynamical LIF model. Only then study weight updates and their evaluation in the Hebbian laboratory. Learning-rule names should not conceal their differences: the Hebbian-LMS algorithm discussed in the edited volume is a specific construction, not a synonym for every Hebbian or STDP rule.

The explanations and teaching assets in this textbook are original. References support the relevant concepts; numerical teaching parameters and robot examples are explicitly chosen assumptions. Experimental spatial-cell findings continue to be linked to their primary research papers.

### Book references

(reading-ref-1)=
[1] E. R. Kandel, J. H. Schwartz, T. M. Jessell, S. A. Siegelbaum, and A. J. Hudspeth, Eds., *Principles of Neural Science*, 5th ed. New York, NY, USA: McGraw-Hill, 2013. [Online]. Available: [Publisher](https://neurology.mhmedical.com/book.aspx?bookID=1049).

(reading-ref-2)=
[2] M. F. Bear, B. W. Connors, and M. A. Paradiso, *Neuroscience: Exploring the Brain*, 4th ed. Philadelphia, PA, USA: Wolters Kluwer, 2016. [Online]. Available: [National Library of Medicine catalog](https://www.ncbi.nlm.nih.gov/nlmcatalog/101647616).

(reading-ref-3)=
[3] H. A. Mallot, *Computational Neuroscience: A First Course*. Cham, Switzerland: Springer, 2013, doi: [10.1007/978-3-319-00861-5](https://link.springer.com/book/10.1007/978-3-319-00861-5). [Online]. Available: [Publisher](https://link.springer.com/book/10.1007/978-3-319-00861-5).

(reading-ref-4)=
[4] R. C. O'Reilly, Y. Munakata, M. J. Frank, T. E. Hazy, and Contributors, *Computational Cognitive Neuroscience*, 1st ed. Wiki Book, 2012, supplied PDF snapshot generated Aug. 25, 2016. [Online]. Available: [Institutional publication record](https://experts.colorado.edu/display/pubid_85822); [current online edition](https://book.compcogneuro.org/).

(reading-ref-5)=
[5] R. Kozma, C. Alippi, Y. Choe, and F. C. Morabito, Eds., *Artificial Intelligence in the Age of Neural Networks and Brain Computing*. London, U.K.: Academic Press, 2019. [Online]. Available: [Publisher](https://www.sciencedirect.com/science/book/9780128154809).
