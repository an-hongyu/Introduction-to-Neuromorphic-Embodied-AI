---
title: "Lab Part II · Biological Calibration and Validation"
---

(chapter-10-calibrating-embodied-ai-with-animal-navigation-data)=
# Chapter 10 · Biological Calibration and Validation

Work from recorded rodent behavior and neural activity, progressing from individual neural tuning to spatial and temporal representations and finally to integrated navigation and learning tasks. Start with speed, boundary and heading signals, then examine grid, place and time cells before applying these concepts to the Barnes maze and T-maze. Each cell chapter connects experiment, recorded data, analysis, biological results and, where available, a corresponding robot calibration activity.

(id-10-1-start-with-a-question-the-recordings-can-answer)=
## Choose a calibration target

(id-10-4-calibrate-the-six-spatial-and-temporal-cell-models)=
### Spatial and time cells

| Chapter | What to compare with the robot |
| --- | --- |
| [10.1 Speed Cells](animal-speed-cells.md) | Firing rate across measured running speeds |
| [10.2 Border Cells](animal-border-cells.md) | Wall distance, position in the arena and bearing from the animal |
| [10.3 Head-Direction Cells](animal-head-direction-cells.md) | Preferred heading and angular width |
| [10.4 Grid Cells](animal-grid-cells.md) | Periodic firing, spacing and lattice orientation |
| [10.5 Place Cells](animal-place-cells.md) | Where one cell fires and how the field changes across passes |
| [10.6 Time Cells](animal-time-cells.md) | Time since an event versus distance traveled during the same interval |

(id-10-3-barnes-maze-acquisition-and-escape-location-reversal)=
### Barnes maze

Measure search order and adaptation after moving the escape location. [Open 10.7 Barnes Maze](animal-barnes-maze.md).

(worked-example-adjacent-door-searches)=
[Run the adjacent-door example](animal-barnes-maze.md#worked-example-adjacent-door-movements) using the authors’ MATLAB file.

(id-10-2-t-maze-choice-trial-history-and-ca1-activity)=
### T-maze

Compare choice behavior and neural activity on the shared stem. [Open 10.8 T-Maze](animal-t-maze.md).

## Follow the data

Each experiment page has an apparatus figure and a data table connecting the publication, the authors’ original download and the corresponding Google Drive file where available. [Open the calibration data folder](https://drive.google.com/drive/folders/1Pro96880vMVayrONI5wJmVzOmTB9wVWe). Access uses the folder’s Google Drive permissions. The [figure script](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_animal_calibration_figures.py) specifies the archive filenames and processing for the measured-data plots. The [setup figure script](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_animal_setup_figures.py) regenerates the redrawn apparatus schematics. Run it from the repository with `python tools/build_animal_calibration_figures.py /path/to/data` using NumPy, SciPy, h5py and Matplotlib. Keep the input data in a separate directory.

(id-10-5-use-the-same-analysis-on-animal-traces-and-robot-logs)=
## Compare measurements on the same footing

- **Coordinate system and clock.** Use visible landmarks to register axes and scale. Log subject, session, trial, time, XY, heading and tracking validity. Store trial start, choice, reward, escape and timeout as events. Preserve missing observations. A camera system’s positive y direction often points down.
- **Firing rate and sample exposure.** Divide spike count in a feature bin by the number of tracked seconds the animal spent in that bin. Use the same bin definitions, occupancy mask and smoothing for animal and model curves. Replay the measured trajectory before moving to closed-loop testing.
- **Behavior and generalization.** Match the task rule and measurable outcomes across animals and robots. Use whole held-out trials, sessions or animals where possible. Aggregate within subject and across robot seeds. A maze path supports kinematic calibration for the IMU and LiDAR exercises. Measure the robot’s sensor thresholds and light–vibration association independently.

The source index retains the original Chapter 10 citations. The experiment pages cite their sources locally and explain how each measurement was obtained.

- T-maze alternation, wheel delay and reward choice [[1]](#animal-calibration-ref-1) [[2]](#animal-calibration-ref-2) [[3]](#animal-calibration-ref-3) [[4]](#animal-calibration-ref-4) [[5]](#animal-calibration-ref-5)
- Barnes maze apparatus, search strategies and tracking [[6]](#animal-calibration-ref-6) [[7]](#animal-calibration-ref-7) [[8]](#animal-calibration-ref-8) [[9]](#animal-calibration-ref-9) [[10]](#animal-calibration-ref-10) [[11]](#animal-calibration-ref-11)
- Grid, direction and boundary tuning [[12]](#animal-calibration-ref-12) [[13]](#animal-calibration-ref-13) [[14]](#animal-calibration-ref-14) [[15]](#animal-calibration-ref-15) [[16]](#animal-calibration-ref-16) [[17]](#animal-calibration-ref-17) [[18]](#animal-calibration-ref-18) [[19]](#animal-calibration-ref-19) [[20]](#animal-calibration-ref-20) [[21]](#animal-calibration-ref-21)
- Running speed and temporal tuning [[22]](#animal-calibration-ref-22) [[23]](#animal-calibration-ref-23) [[24]](#animal-calibration-ref-24) [[25]](#animal-calibration-ref-25) [[26]](#animal-calibration-ref-26)

## References

(animal-calibration-ref-1)=
[1] E. R. Wood, P. A. Dudchenko, R. J. Robitsek, and H. Eichenbaum, “Hippocampal neurons encode information about different types of memory episodes occurring in the same location,” *Neuron*, vol. 27, no. 3, pp. 623–633, 2000, doi: [10.1016/S0896-6273(00)00071-4](https://pubmed.ncbi.nlm.nih.gov/11055443/).

(animal-calibration-ref-2)=
[2] E. Pastalkova, V. Itskov, A. Amarasingham, and G. Buzsáki, “Internally generated cell assembly sequences in the rat hippocampus,” *Science*, vol. 321, no. 5894, pp. 1322–1327, 2008, doi: [10.1126/science.1159775](https://www.science.org/doi/10.1126/science.1159775).

(animal-calibration-ref-3)=
[3] E. Pastalkova, Y. Wang, K. Mizuseki, and G. Buzsáki, “Simultaneous extracellular recordings from left and right hippocampal areas CA1 and right entorhinal cortex from a rat performing a left / right alternation task and other behaviors,” CRCNS.org, 2015, doi: [10.6080/K0KS6PHF](https://crcns.org/data-sets/hc/hc-5/about-hc-5).

(animal-calibration-ref-4)=
[4] A. A. Carey, Y. Tanaka, and M. A. A. van der Meer, “Reward revaluation biases hippocampal replay content away from the preferred outcome,” *Nat. Neurosci.*, vol. 22, pp. 1450–1459, 2019, doi: [10.1038/s41593-019-0464-6](https://www.nature.com/articles/s41593-019-0464-6).

(animal-calibration-ref-5)=
[5] M. A. A. van der Meer, “MotivationalT,” DataLad. [Online]. Available: [Dataset and files](https://datasets.datalad.org/?dir=/labs/mvdm/MotivationalT).

(animal-calibration-ref-6)=
[6] C. A. Barnes, “Memory deficits associated with senescence: A neurophysiological and behavioral study in the rat,” *J. Comp. Physiol. Psychol.*, vol. 93, no. 1, pp. 74–104, 1979, doi: [10.1037/h0077579](https://pubmed.ncbi.nlm.nih.gov/221551/).

(animal-calibration-ref-7)=
[7] F. E. Harrison, R. S. Reiserer, A. J. Tomarken, and M. P. McDonald, “Spatial and nonspatial escape strategies in the Barnes maze,” *Learn. Mem.*, vol. 13, no. 6, pp. 809–819, 2006, doi: [10.1101/lm.334306](https://pubmed.ncbi.nlm.nih.gov/17101874/).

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
[13] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151, 2025, doi: [10.48324/dandi.000582/0.251111.2151](https://dandiarchive.org/dandiset/000582/0.251111.2151).

(animal-calibration-ref-14)=
[14] J. S. Taube, R. U. Muller, and J. B. Ranck, Jr., “Head-direction cells recorded from the postsubiculum in freely moving rats. I. Description and quantitative analysis,” *J. Neurosci.*, vol. 10, no. 2, pp. 420–435, 1990, doi: [10.1523/JNEUROSCI.10-02-00420.1990](https://www.jneurosci.org/content/10/2/420).

(animal-calibration-ref-15)=
[15] A. Peyrache, M. M. Lacroix, P. C. Petersen, and G. Buzsáki, “Internally organized mechanisms of the head direction sense,” *Nat. Neurosci.*, vol. 18, pp. 569–575, 2015, doi: [10.1038/nn.3968](https://www.nature.com/articles/nn.3968).

(animal-calibration-ref-16)=
[16] A. Peyrache et al., “Internally organized mechanisms of the head direction sense,” DANDI Archive, Dandiset 000056, ver. 0.261106.1949, 2026, doi: [10.48324/dandi.000056/0.261106.1949](https://dandiarchive.org/dandiset/000056/0.261106.1949).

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
