---
title: "10. Calibrating Embodied AI with Animal Navigation Data"
---

# Chapter 10 · Calibrating Embodied AI with Animal Navigation Data

In the spatial-cell labs, we choose how a simulated neuron should fire. Here we estimate those properties from rodent recordings and test how well the resulting models predict held-out data. In the maze experiments, we ask a second question. Does the **robot's search behavior** change with experience in the same way as the animal's? Keep the neural and behavioral comparisons separate when interpreting a result.

## 10.1 Start with a question the recordings can answer

| Question | Primary animal benchmark | Book activity |
| --- | --- | --- |
| Does activity at the same location depend on the animal's previous or next choice? | Rat T-maze alternation and dorsal CA1 recordings | Place cells and the robot T-maze |
| How quickly does search change when the escape location moves? | Mouse Barnes-maze acquisition, probe and reversal | Associative-learning capstone and Barnes-maze experiment |
| Do the simulated cells have the right range of tuning and variability? | A collection of hippocampal, entorhinal, thalamic and retrosplenial recordings | Spatial-cell Labs 6–10 and the time-cell model |

The links below point to the original archives. Cite the data release and the corresponding paper when reusing a dataset. The classic papers explain the experimental logic, and the data releases identify which measurements can be reproduced from files. Start with the T-maze for synchronized trajectory and spike analysis and the Barnes maze for goal relocation.

## 10.2 T-maze · Choice, trial history, and CA1 activity

On the common stem of a T-maze, left- and right-bound trials can share nearly the same position. Wood et al. used continuous alternation to ask whether hippocampal firing distinguishes the two kinds of memory episodes at those shared locations [[1]](#animal-calibration-ref-1). Pastalkova et al. added a wheel-running interval between choices to study hippocampal sequences during a delay [[2]](#animal-calibration-ref-2).

| Dataset | Measurements and task | Calibration use |
| --- | --- | --- |
| **CRCNS hc-5**, Pastalkova et al. [[3]](#animal-calibration-ref-3) | A rat performing left/right alternation and wheel running, with bilateral CA1 and right entorhinal sorted spikes, LFP and behavioral files. CRCNS requires a free account. | Compare left and right stem firing on matched runs and align wheel-delay sequences to the relevant event. Check each session's behavioral and tracking files before use. |
| **MotivationalT**, Carey, Tanaka and van der Meer [[4]](#animal-calibration-ref-4) [[5]](#animal-calibration-ref-5) | Four rats, six sessions per rat. The task offers food on one arm and water on the other. The archive contains timestamped video tracking, sorted dorsal CA1 spikes, events and metadata, and separate LFP files. | Use the same recorded path as input to the place-cell model, compare firing maps along each route, and test held-out arm-choice decoding. Analyze choices by deprivation condition. The reward-preference protocol has a different scoring rule from alternation. |

### Compare the same part of the maze

1. Define the stem and arm regions from the apparatus, then label each run by the chosen arm, prior arm, trial outcome where defined, and reward condition. Keep outbound, return, reward and rest intervals distinct.
2. Compare left and right trials over shared stem bins. Match lateral position, speed and travel direction. A classifier for the upcoming arm should be compared with a position-and-speed baseline using entire held-out trials. In a strict alternation task, the previous arm predicts the required next arm, so include error trials where available before interpreting prospective tuning.
3. In the robot T-maze, track first arm entered, stem time, path length and the task-specific success measure. Compare alternation only when the simulator implements that rule. The current browser simulator can provide pose traces for geometry and movement comparisons. Match the task logic for a learning comparison.

In MotivationalT, `.nvt` contains frame timestamps and position in camera pixels. Use each session's `*keys.m` calibration and axis orientation. Zero coordinate entries mark lost tracking. The `.t` and `._t` files contain spike times and the second extension identifies the archive's lower-confidence units. Align those timestamps to the same clock as the position, respect session metadata, and exclude tracking gaps from occupancy. Heading of motion estimated from successive positions is a separate feature from head direction.

## 10.3 Barnes maze · Acquisition and escape-location reversal

A Barnes maze is a circular arena with openings around the perimeter. In a conventional version, only the target opening leads to an escape box. Barnes introduced the protocol in a study of aging and spatial memory [[6]](#animal-calibration-ref-6). Harrison et al. showed why the route matters. An animal can go directly to the target or find it through a serial search of neighboring openings [[7]](#animal-calibration-ref-7).

| Study and data | What is in the release | What it supports |
| --- | --- | --- |
| **Lee, Jung and Royer**, automated Barnes variant [[8]](#animal-calibration-ref-8) [[9]](#animal-calibration-ref-9) | Processed MATLAB tables for a 24-door maze, including ordered vestibule visits, travel segments, lengths and durations. The experiment includes acquisition, probe and goal reversal. | Hole-choice sequences, adjacent-door moves and search changes after reversal. The public MATLAB tables contain segment summaries. Continuous frame-by-frame XY and neural recordings are unavailable in those files. |
| **Patel et al.**, Barnes tracking video [[10]](#animal-calibration-ref-10) | An annotated supplementary mouse video showing location tracking and nose pokes in a conventional maze. | A short check of the robot-to-video coordinate transform and hole-event definitions. |
| **Salk Institute videos**, NeuroTrack AI example export [[11]](#animal-calibration-ref-11) | Three real trials on a 20-hole maze, with timestamped XY tracking, hole geometry and event estimates. | Frame-level trajectory and event extraction checks. The clips lack a linked acquisition-and-reversal history. Treat the derived tracking and event calls as estimates and retain censoring and review flags. |

The Lee apparatus varies start locations, uses visual cues inside the arena and has a vestibule at each door. Compare it with the robot using target-relative door indices and protocol-matched trials. In a probe trial the target may be inaccessible, so report target preference and visit counts. In a reversal trial with escape available, measure trials to criterion, first visits to the former goal, target-first choice rate and wrong-door visits before reaching the current goal. If an animal times out, keep that outcome in the success denominator and distinguish it from a completed-trial latency. Compare cumulative path length only over equivalent observation windows.

### Worked example · Adjacent-door searches

Download the authors' [archive](https://codeload.github.com/sebiroyerlab/Vestibule_sequences/zip/dfe178bdc391c7c946d35178c2430eb7ca8b6b93) [[9]](#animal-calibration-ref-9), extract `Juyoung_et_al_Data.mat`, and run the following where that file is available. The authors' `Distributions_days.m` identifies the final column of `MTSBELDG` as the signed gap between consecutive doors and uses 10 trial slots per day. The release has 19 mouse IDs, 3,593 trial-summary rows and 32,101 segment rows. The code first computes a fraction for each animal on each day. It reports a cohort median per day so mice with long sequences do not dominate the estimate.

```python
import numpy as np
from scipy.io import loadmat

segments = loadmat("Juyoung_et_al_Data.mat")["MTSBELDG"]
mouse = segments[:, 0].astype(int)
day = (segments[:, 1].astype(int) - 1) // 10
adjacent = np.abs(segments[:, 7]) == 1

for day_id in np.unique(day):
    day_mask = day == day_id
    animal_fractions = [
        adjacent[day_mask & (mouse == mouse_id)].mean()
        for mouse_id in np.unique(mouse[day_mask])
    ]
    print(day_id, len(animal_fractions), np.median(animal_fractions))
```

This metric describes individual transitions. For a strategy analysis, also measure runs of adjacent moves in the same direction and the fraction of first choices at the target. The paper identifies experimental days 1–15 as training and 16–19 as reversal in this analysis. Use the paper's separate probe protocol for probe trials. Export equivalent robot visit events with a stable hole numbering convention and apply the same scoring rules.

## 10.4 Calibrate the six spatial and temporal cell models

Use a separate tuning estimate for each unit. A fitted cell class is a hypothesis about a firing pattern that must hold on new trials or recording blocks.

| Model and activity | Animal data | Parameters and checks |
| --- | --- | --- |
| **Place cells**, [Lab 6](../notebooks/place_cells.ipynb) | MotivationalT dorsal CA1 spikes and XY tracking [[5]](#animal-calibration-ref-5). | Estimate field center, peak and baseline rates, and width with occupancy normalization. For T-maze linearization, keep each arm separate. Test stability across passes and left/right differences on the shared stem. |
| **Grid cells**, [Lab 7](../notebooks/grid_to_place.ipynb) | Sargolini et al. entorhinal open-field recordings [[12]](#animal-calibration-ref-12) [[13]](#animal-calibration-ref-13). | Estimate spacing, orientation and phase from two-dimensional firing maps and their autocorrelation. Use held-out blocks and a time-shifted null for gridness. This benchmark calibrates grid inputs. Testing a learned grid-to-place projection requires independent hippocampal outputs and an appropriate simultaneous recording. |
| **Head-direction cells**, [Lab 8](../notebooks/head_direction_cells.ipynb) | Taube et al. established the tuning paradigm [[14]](#animal-calibration-ref-14). Peyrache et al. provide thalamic and postsubicular recordings with head tracking [[15]](#animal-calibration-ref-15) [[16]](#animal-calibration-ref-16). | Fit the preferred angle, circular tuning width and baseline rate. Normalize by time facing each direction, check the sign and angular offset, and estimate stability across blocks. Use the red and blue head LEDs (calibrate which LED defines the front and resolve the image-axis sign), or the archive's ready-to-use angle where supplied. |
| **Border cells**, [Lab 9](../notebooks/border_cells.ipynb) | Solstad et al. established the entorhinal border-cell paradigm [[17]](#animal-calibration-ref-17). Van Wijngaarden et al. provide public data on world-centered and body-centered boundary coding [[18]](#animal-calibration-ref-18) [[19]](#animal-calibration-ref-19). | Fit distance-to-wall tuning and compare a world-fixed wall model with a body-centered distance-and-bearing model. Test on separately held-out headings. Distinguish the MEC and retrosplenial results and use the barrier condition for any claim about a new wall. A public Hardcastle et al. example [[20]](#animal-calibration-ref-20) supplies XY and per-bin spikes for a single MEC cell, whose border classification must be tested before using it as a positive reference. The Kropff et al. archive [[21]](#animal-calibration-ref-21) independently provides author-labeled border-cell timestamps. For a rate map, match these records to the corresponding raw `.pos` files in the archive by animal, date and session. The processed open-field database contains spike times. |
| **Speed cells**, [Lab 10](../notebooks/speed_cells.ipynb) | Kropff et al. established the running-speed assay [[22]](#animal-calibration-ref-22). Sargolini's tracking and MEC spikes allow an open-field estimate [[13]](#animal-calibration-ref-13). Ye et al. supply a dedicated open speed-cell dataset [[23]](#animal-calibration-ref-23). | Estimate rate versus speed, slope and possible saturation. Compare predictions with and without speed after accounting for position, heading and acceleration. Report the smoothing of position and the observed speed range. |
| **Time cells**, [Chapter 4](02-spatial-cells.md#time-cell-models) | Kraus et al.'s rat CA1 treadmill recordings, publicly released with the Abramson et al. reanalysis [[24]](#animal-calibration-ref-24) [[25]](#animal-calibration-ref-25). The authors' processed analysis and code [[26]](#animal-calibration-ref-26) are a smaller reference for population summaries. See also the wheel-delay experiment [[2]](#animal-calibration-ref-2). | Align trials to treadmill onset and estimate peak time, width and across-trial reliability. Use fixed-time and fixed-distance conditions or held-out treadmill speeds to distinguish elapsed-time tuning from distance traveled. Use trial-level recordings for new tuning estimates. |

## 10.5 Use the same analysis on animal traces and robot logs

Define the coordinate frame from visible landmarks and record the transform from camera pixels to centimeters or meters. Export `(subject, session, trial, time_s, x, y, heading_rad)` and a separate event table with trial start, choice, reward or escape, and timeout when present. Preserve the original timestamps and the tracking-validity mask. Use heading for angular velocity and speed from position, with the same declared smoothing window wherever the sampling rate permits it.

For a region or feature bin $b$, estimate firing rate from both the spike count and the tracked exposure:

$$
\widehat{\lambda}_b = \frac{N_b}{T_b}, \qquad
T_b = \sum_{i\,\in\,b}\Delta t_i.
$$

Use seconds for $T_b$ and mark under-sampled bins as missing. Apply the same occupancy threshold and smoothing to biological and simulated rates. Replay the animal trajectory through the relevant model first. This tests tuning while holding the trajectory fixed. Then run the robot closed loop and compare search and learning. Keep trials intact when splitting data, and use a different animal or day for the final biological benchmark where the design permits. Compute summaries per animal and per robot seed, and compare models with uncertainty at that level.

For the associative-learning capstone, compare the first response after a change, the learning curve and retention on a later trial. The maze data can calibrate navigation and goal updating. The [Lab 5](../notebooks/hebbian_learning.ipynb) light–vibration pairing has its own stimulus and response definitions. Likewise, kinematics can calibrate the speed and turn distributions fed into the LiDAR and IMU exercises, while sensor thresholds require measurements from the corresponding robot hardware.

## References

(animal-calibration-ref-1)=
[1] E. R. Wood, P. A. Dudchenko, R. J. Robitsek, and H. Eichenbaum, “Hippocampal neurons encode information about different types of memory episodes occurring in the same location,” *Neuron*, vol. 27, no. 3, pp. 623–633, 2000, doi: [10.1016/S0896-6273(00)00071-4](https://pubmed.ncbi.nlm.nih.gov/11055443/).

(animal-calibration-ref-2)=
[2] E. Pastalkova, V. Itskov, A. Amarasingham, and G. Buzsáki, “Internally generated cell assembly sequences in the rat hippocampus,” *Science*, vol. 321, no. 5894, pp. 1322–1327, 2008, doi: [10.1126/science.1159775](https://www.science.org/doi/10.1126/science.1159775).

(animal-calibration-ref-3)=
[3] E. Pastalkova, Y. Wang, K. Mizuseki, and G. Buzsáki, “Hippocampus: hc-5,” CRCNS.org. [Online]. Available: [Dataset documentation](https://crcns.org/data-sets/hc/hc-5/about-hc-5).

(animal-calibration-ref-4)=
[4] A. A. Carey, Y. Tanaka, and M. A. A. van der Meer, “Reward revaluation biases hippocampal replay content away from the preferred outcome,” *Nat. Neurosci.*, vol. 22, pp. 1450–1459, 2019, doi: [10.1038/s41593-019-0464-6](https://www.nature.com/articles/s41593-019-0464-6).

(animal-calibration-ref-5)=
[5] M. A. A. van der Meer, “MotivationalT,” DataLad. [Online]. Available: [Dataset and files](https://datasets.datalad.org/?dir=/labs/mvdm/MotivationalT).

(animal-calibration-ref-6)=
[6] C. A. Barnes, “Memory deficits associated with senescence: A neurophysiological and behavioral study in the rat,” *J. Comp. Physiol. Psychol.*, vol. 93, no. 1, pp. 74–104, 1979, doi: [10.1037/h0077579](https://pubmed.ncbi.nlm.nih.gov/221552/).

(animal-calibration-ref-7)=
[7] F. E. Harrison, R. S. Reiserer, A. J. Tomarken, and M. P. McDonald, “Spatial and nonspatial escape strategies in the Barnes maze,” *Learn. Mem.*, vol. 13, no. 6, pp. 809–819, 2006, doi: [10.1101/lm.334306](https://pubmed.ncbi.nlm.nih.gov/17101863/).

(animal-calibration-ref-8)=
[8] J.-Y. Lee, D. Jung, and S. Royer, “Stochastic characterization of navigation strategies in an automated variant of the Barnes maze,” *eLife*, vol. 12, Art. no. RP88648, 2024, doi: [10.7554/eLife.88648.4](https://elifesciences.org/articles/88648).

(animal-calibration-ref-9)=
[9] J.-Y. Lee, D. Jung, and S. Royer, “Vestibule_sequences,” GitHub. [Online]. Available: [Processed data and analysis code](https://github.com/sebiroyerlab/Vestibule_sequences/tree/dfe178bdc391c7c946d35178c2430eb7ca8b6b93).

(animal-calibration-ref-10)=
[10] T. P. Patel et al., “An open-source toolbox for automated phenotyping of mice in behavioral tasks,” *Front. Behav. Neurosci.*, vol. 8, Art. no. 349, 2014, doi: [10.3389/fnbeh.2014.00349](https://www.frontiersin.org/journals/behavioral-neuroscience/articles/10.3389/fnbeh.2014.00349/full). [Online]. Available: [Barnes maze video S3](https://commons.wikimedia.org/wiki/File:An-open-source-toolbox-for-automated-phenotyping-of-mice-in-behavioral-tasks-Movie3.ogv).

(animal-calibration-ref-11)=
[11] P. S. Dutta, “NeuroTrack AI,” GitHub. [Online]. Available: [Derived tracking and analysis export](https://github.com/ParthaSarathiDutta/neurotrack-ai/tree/53c2c482942e4a960d1c5858f1cdb8a130ff9602/public/example) and [source recordings from Salk AIRC](https://github.com/salk-airc/rse-takehome-2026/tree/main/data/barnes-maze).

(animal-calibration-ref-12)=
[12] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” *Science*, vol. 312, no. 5774, pp. 758–762, 2006, doi: [10.1126/science.1125572](https://www.science.org/doi/10.1126/science.1125572).

(animal-calibration-ref-13)=
[13] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151. [Online]. Available: [NWB recordings](https://dandiarchive.org/dandiset/000582/0.251111.2151).

(animal-calibration-ref-14)=
[14] J. S. Taube, R. U. Muller, and J. B. Ranck, Jr., “Head-direction cells recorded from the postsubiculum in freely moving rats. I. Description and quantitative analysis,” *J. Neurosci.*, vol. 10, no. 2, pp. 420–435, 1990, doi: [10.1523/JNEUROSCI.10-02-00420.1990](https://www.jneurosci.org/content/10/2/420).

(animal-calibration-ref-15)=
[15] A. Peyrache, M. M. Lacroix, P. C. Petersen, and G. Buzsáki, “Internally organized mechanisms of the head direction sense,” *Nat. Neurosci.*, vol. 18, pp. 569–575, 2015, doi: [10.1038/nn.3968](https://www.nature.com/articles/nn.3968).

(animal-calibration-ref-16)=
[16] A. Peyrache et al., “Internally-organized mechanisms of the head-direction sense,” DANDI Archive, Dandiset 000056, ver. 0.261106.1949. [Online]. Available: [NWB recordings](https://dandiarchive.org/dandiset/000056/0.261106.1949).

(animal-calibration-ref-17)=
[17] T. Solstad, C. N. Boccara, E. Kropff, M.-B. Moser, and E. I. Moser, “Representation of geometric borders in the entorhinal cortex,” *Science*, vol. 322, no. 5909, pp. 1865–1868, 2008, doi: [10.1126/science.1166466](https://www.science.org/doi/10.1126/science.1166466).

(animal-calibration-ref-18)=
[18] J. B. G. van Wijngaarden, S. S. Babl, and H. T. Ito, “Entorhinal-retrosplenial circuits for allocentric-egocentric transformation of boundary coding,” *eLife*, vol. 9, Art. no. e59816, 2020, doi: [10.7554/eLife.59816](https://elifesciences.org/articles/59816).

(animal-calibration-ref-19)=
[19] J. van Wijngaarden, S. Babl, and H. Ito, “Entorhinal-retrosplenial circuits for allocentric-egocentric transformation of boundary coding,” Dryad, 2020, doi: [10.5061/dryad.8cz8w9gnj](https://datadryad.org/dataset/doi%3A10.5061/dryad.8cz8w9gnj).

(animal-calibration-ref-20)=
[20] K. Hardcastle, N. Maheswaranathan, S. Ganguli, and L. M. Giocomo, “A multiplexed, heterogeneous, and adaptive code for navigation in medial entorhinal cortex,” *Neuron*, vol. 94, no. 2, pp. 375–387.e7, 2017, doi: [10.1016/j.neuron.2017.03.025](https://pubmed.ncbi.nlm.nih.gov/28392071/). [Online]. Available: [MEC unit example](https://github.com/GiocomoLab/ln-model-of-mec-neurons/blob/643386b5e7bece1a7de6713b79cae2d375caea19/data_for_cell77.mat).

(animal-calibration-ref-21)=
[21] E. Kropff, J. E. Carmichael, E. I. Moser, and M.-B. Moser, “Dataset: Frequency of theta rhythm is controlled by acceleration but not speed in running rats,” G-Node, 2021, doi: [10.12751/g-node.c84f73](https://doi.gin.g-node.org/10.12751/g-node.c84f73/). [Online]. Available: [Classified unit timestamps, session sheet and Axona archives](https://gin.g-node.org/KISN/Theta_acceleration_data).

(animal-calibration-ref-22)=
[22] E. Kropff, J. E. Carmichael, M.-B. Moser, and E. I. Moser, “Speed cells in the medial entorhinal cortex,” *Nature*, vol. 523, pp. 419–424, 2015, doi: [10.1038/nature14622](https://www.nature.com/articles/nature14622).

(animal-calibration-ref-23)=
[23] J. Ye, “Speed cell data Ye et al. (2017),” NIRD Research Data Archive, 2018, doi: [10.11582/2018.00004](https://archive.sigma2.no/dataset/760051d3-2801-4bfa-8680-903ea8ebab8c).

(animal-calibration-ref-24)=
[24] B. J. Kraus, R. J. Robinson II, J. A. White, H. Eichenbaum, and M. E. Hasselmo, “Hippocampal ‘time cells’: Time versus path integration,” *Neuron*, vol. 78, no. 6, pp. 1090–1101, 2013, doi: [10.1016/j.neuron.2013.04.015](https://pubmed.ncbi.nlm.nih.gov/23707613/).

(animal-calibration-ref-25)=
[25] S. Abramson, B. J. Kraus, J. A. White, M. E. Hasselmo, G. Morris, and D. Derdikman, “Data from: Time or distance: flexible coding of hippocampal cells,” Dryad, 2024, doi: [10.5061/dryad.ngf1vhhxp](https://datadryad.org/dataset/doi%3A10.5061/dryad.ngf1vhhxp).

(animal-calibration-ref-26)=
[26] S. Abramson et al., “Flexible coding of time or distance in hippocampal cells,” *eLife*, vol. 12, Art. no. e83930, 2023, doi: [10.7554/eLife.83930](https://elifesciences.org/articles/83930). [Online]. Available: [Processed results and analysis code](https://github.com/derdikman/Abramson_code/tree/943dead3e093eea9c105ae83cebdd94b9011268c).
