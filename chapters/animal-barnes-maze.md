---
title: "10.1 Barnes Maze"
---

# 10.1 · Barnes Maze

## What the experiment tests

A rodent starts on an open circular platform and learns which perimeter opening leads to shelter. The key comparison for an embodied agent is what happens after the target moves. The first few reversal trials reveal whether the animal returns to the former location, searches adjacent openings, or reaches the new goal more directly.

Barnes introduced the maze in a study of spatial memory and aging in rats [[1]](#animal-barnes-maze-ref-1). Harrison et al. later compared mouse performance with an escape location defined by room cues, by a nearby cue, or with no stable target location. When spatial and nearby cues competed, the mice preferentially searched the location defined by the room cues. They could also find an opening through a serial search around the edge. The route and order of investigations thus help distinguish strategies that can produce similar escape latencies [[2]](#animal-barnes-maze-ref-2).

## How Lee, Jung and Royer ran the experiment

Lee et al. enclosed the circular arena and used **24 perimeter doors**, each leading to a vestibule. Movable home boxes and a rotating arena allowed the apparatus to change starting locations. Visual patterns inside the arena supplied spatial cues. An overhead infrared camera tracked movement while the automated apparatus controlled door access. The behavioral comparison included acquisition, a probe, and reversal of the goal location. The released day-by-day sequence analysis covers 15 training days and four reversal days [[3]](#animal-barnes-maze-ref-3).

```{figure} ../assets/animal-navigation/barnes-lee-fig1.jpg
:alt: Published apparatus schematic and photograph with the infrared camera, circular arena, perimeter doors, and movable home boxes.

Published setup from Lee, Jung, and Royer, Figure 1 [[3]](#animal-barnes-maze-ref-3). Panel a shows the apparatus in side view. Panel b shows the rotation of the arena and movement of the home boxes to change the start location. Reproduced under the [CC BY license](https://creativecommons.org/licenses/by/4.0/). [Publisher figure and full caption](https://elifesciences.org/articles/88648/figures#fig1).
```

```{figure} ../assets/animal-navigation/barnes-apparatus.webp
:alt: Two circular arenas with 24 doors showing example start locations and the goal during acquisition and reversal.

Schematic of the 24-door apparatus. The colored positions illustrate a change in goal and variation in start position. Door indices are illustrative.
```

## What the instruments produced

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| Lee author archive. MATLAB trial and door-segment tables for 19 mice, with door order, distance, and duration. | Lee et al., *eLife* [[3]](#animal-barnes-maze-ref-3). Author release [[4]](#animal-barnes-maze-ref-4). | [Download author ZIP](https://codeload.github.com/sebiroyerlab/Vestibule_sequences/zip/dfe178bdc391c7c946d35178c2430eb7ca8b6b93) | [Lee ZIP](https://drive.google.com/file/d/10AGl2hFiY06ArIlNp7ASMkNriLzbkGH0/view) |
| Patel supplementary Video S3. Tracking and nose-poke demonstration. | Patel et al., *Frontiers in Behavioral Neuroscience* [[5]](#animal-barnes-maze-ref-5). | [Download Video S3](https://upload.wikimedia.org/wikipedia/commons/a/aa/An-open-source-toolbox-for-automated-phenotyping-of-mice-in-behavioral-tasks-Movie3.ogv) | [Patel Video S3](https://drive.google.com/file/d/15vg4d1qrDNkXHdZIpbUkWo0pk1sf6UMF/view) |
| Salk AIRC example clips. Three conventional 20-hole maze trials and a derived frame-by-frame tracking export. | Salk AIRC source videos and Dutta’s NeuroTrack AI demonstration [[6]](#animal-barnes-maze-ref-6). | [Source videos](https://github.com/salk-airc/rse-takehome-2026/tree/main/data/barnes-maze) · [Tracking JSON](https://raw.githubusercontent.com/ParthaSarathiDutta/neurotrack-ai/53c2c482942e4a960d1c5858f1cdb8a130ff9602/public/example/all-clips-session.neurotrack.json) | [Salk test50](https://drive.google.com/file/d/1StTFNkxDp5kYGaEe7a_fEGoTqhfnlL43/view), [Salk test51](https://drive.google.com/file/d/1lsMZhCxRmrUQFW9uEzWg9eRoUKX-De4p/view), [Salk test53](https://drive.google.com/file/d/1ebPDjL-TZF0KkqzJn_dqK8ZfoLQgBAk5/view), [NeuroTrack JSON](https://drive.google.com/file/d/1EB1naThbK6cWH98O7CotMzvFb1nx0uNj/view) |
| Hasantash source workbooks. Barnes Maze total and former-goal errors, search strategies, and processed dCA1/vCA1 calcium measurements. See `Figure3.xlsx` and `Figure4.xlsx`. | Hasantash et al., *Science Advances* [[7]](#animal-barnes-maze-ref-7). | [Dryad data files and README](https://datadryad.org/dataset/doi:10.5061/dryad.1zcrjdg59) | Publisher archive via Dryad |
| Huang source workbook. Per-mouse daily latency, distance, and errors, with search strategies and probe occupancy for two age groups. | Huang et al., *eLife* [[8]](#animal-barnes-maze-ref-8). | [Download Figure 6 source workbook](https://cdn.elifesciences.org/articles/105347/elife-105347-fig6-data1-v1.xlsx) | [Huang Figure 6 workbook](https://drive.google.com/file/d/1f2To5pfXEP_FDQBWJcDemHllMkKDL9jP/view) |

```{figure} ../assets/animal-navigation/barnes-mouse-path.webp
:alt: Recorded body-center path from Salk test50 in video coordinates with the detected openings.

Mouse trajectory derived from the Salk AIRC clip `test50.mp4`. Dots mark detected openings. Gaps in the trace retain missing observations from the exported tracking. Camera coordinates have their origin at the top left.
```

## How to analyze the search

Begin with a table containing **mouse ID, day, trial, door, visit order, and goal**. Use the phase labels and the definition of an encounter in the source study. For a robot with a different number of holes, compare normalized angular error to the goal in addition to the original door counts. With circular distance, the nearest opening across the numerical wrap still counts as adjacent. Analyze probe preference separately because an inaccessible goal cannot yield a regular escape latency. Use the target-first fraction, wrong-door visits and first checks of the former goal to quantify reversal. Keep timed-out trials in the success denominator and report their latencies as censored.

### Worked example · Adjacent-door movements

Extract `Juyoung_et_al_Data.mat` from the [authors’ archive](https://codeload.github.com/sebiroyerlab/Vestibule_sequences/zip/dfe178bdc391c7c946d35178c2430eb7ca8b6b93). The last `MTSBELDG` column is the signed gap between doors. The trial number encodes the day with ten trial slots per day. Calculate a fraction for each mouse before aggregating so long searches do not dominate the cohort estimate.

```python
import numpy as np
from scipy.io import loadmat

segments = loadmat("Juyoung_et_al_Data.mat")["MTSBELDG"]
mouse = segments[:, 0].astype(int)
day = (segments[:, 1].astype(int) - 1) // 10
adjacent = np.abs(segments[:, 7]) == 1

for day_id in np.unique(day):
    mask = day == day_id
    per_mouse = [adjacent[mask & (mouse == m)].mean() for m in np.unique(mouse[mask])]
    print(day_id, len(per_mouse), np.median(per_mouse))
```

```{figure} ../assets/animal-navigation/barnes-search-data.webp
:alt: Median and middle half of 19 mice for the fraction of adjacent-door segments over 19 days.

Author data reanalysis. Each point is a median across 19 mice. The band shows the 25th–75th percentiles and the shaded background marks reversal. This descriptive plot measures one behavior and supplies neither a strategy classifier nor an inference test.
```

## What the authors found

Lee et al. fitted mixture and Markov models to distributions of ordered vestibule visits. Their analysis suggested shifts from early random exploration toward spatial and serial strategies with experience. The fitted mixture model suggested a typical strategy-change interval of about six visits. This is a model-based estimate. In the worked example above, the median adjacent-step fraction is **31.0% on day 15** and **18.1% on day 16**. A step of one door can arise in several strategies. To test serial search more specifically, count sequences of adjacent moves in the same direction [[3]](#animal-barnes-maze-ref-3).

For the [associative-learning capstone](10-associative-learning-robot.md), freeze the geometry and scoring rules across algorithms, move the goal on a declared trial, and compare animal distributions with outcomes across robot seeds. Keep success, search style and path length as separate measurements.

(barnes-reversal-benchmark)=
## Goal relocation and reversal learning

In a reversal trial, the environment and landmarks stay fixed, the old escape location stops working, and an unannounced new location becomes rewarding. The first trial after relocation measures response to the unexpected change. The trials after the first confirmed discovery measure how well the new location is retained and used. An agent can discover the goal by serial exploration, then use its spatial memory to reach it directly from a new start.

### Animal experiments for calibration

| Study | Goal relocation | What to compare |
| --- | --- | --- |
| O’Leary and Brown, *Learning & Memory* (2013) [[9]](#animal-barnes-maze-ref-9) | Compared apparatus designs and behavioral measures over acquisition and reversal. | Primary errors, distance, and hole deviation were more sensitive to differences in learning than latency. Primary measures end at the first goal encounter. |
| Laredo et al., *European Journal of Neuroscience* (2015) [[10]](#animal-barnes-maze-ref-10) | Moved the escape box 180° in California mice after five acquisition trials, then ran four daily reversal trials. | Conventional opposite-hole protocol with distance, wrong-hole entries, and former-goal entries. The reported cohorts include experimental manipulations. |
| Tajti et al., *BioMed Research International* (2023) [[11]](#animal-barnes-maze-ref-11) | Moved a food reward by 144°. In one slow-training experiment the new goal first appeared on trial 22. | Figures 1 and 4 show longer latency and returns near the old goal on the first reversal trial, followed by relearning. The paper records first-hole angular error and distinguishes finding the hole from entering the box. |
| Lee, Jung, and Royer, *eLife* (2024) [[3]](#animal-barnes-maze-ref-3) [[4]](#animal-barnes-maze-ref-4) | Automated 24-door maze with randomized perimeter starts, 19 mice, 15 acquisition days, and four reversal days at 10 trials per day. | The open door-level records give running time, distance, and search order. Measuring former-goal returns requires a common maze frame or an independent mapping between the old- and new-goal frames. |
| Hasantash et al., *Science Advances* (2025) [[7]](#animal-barnes-maze-ref-7) | Changed the escape location by a reported 135° after five acquisition days. | Figures 3 and 4 and the Dryad workbooks distinguish visits to the old goal from other errors and relate search behavior to dorsal and ventral CA1. Use control cohorts for behavioral comparison. |
| Huang et al., *eLife* (2025) [[8]](#animal-barnes-maze-ref-8) | Moved the escape box 180° in a 12-hole maze for days 9–11, then returned it to its original location for days 12–14. | The workbook gives full start-to-goal latency and distance as per-mouse daily means. Restrict behavioral calibration to the matched control cohort. |

### What changed in Lee’s open data

For each recorded trial, stop at the first released segment that ends at door 0, the current goal. Sum the recorded running times and distances through that segment and count earlier wrong-door arrivals, including repeats. Compute a median within each mouse in each block, then a median across mice. The released tables omit vestibule dwell intervals and some goal arrivals. Running-segment time measures part of the trial. The archive alone cannot establish elapsed release-to-goal time, timeout rate, or full frame-by-frame trajectories.

| Trial block | Recorded goal arrivals / available trials | Running-segment time (s) | Running-segment distance (cm) | Wrong-door arrivals |
| --- | ---: | ---: | ---: | ---: |
| Last 10 acquisition trials | 188/188 | 5.0 | 95 | 3.5 |
| First relocation trial (R1) | 19/19 | 31.2 | 316 | 8.0 |
| R2–R10 | 168/171 | 15.8 | 215 | 6.0 |
| R11–R20 | 164/188 | 10.0 | 155 | 5.5 |
| R21–R30 | 171/189 | 7.9 | 113 | 5.0 |
| R31–R40 | 161/188 | 7.2 | 126 | 5.0 |

```{figure} ../assets/animal-navigation/barnes-reversal.webp
:alt: Across 19 mice, recorded running time, distance, and wrong-door arrivals rise after relocation, then generally decline in later reversal blocks.

Reanalysis of the Lee et al. open data [[4]](#animal-barnes-maze-ref-4). Bars span the middle half of mouse-level medians. The shaded region marks reversal. The figure includes trials with a recorded arrival at the goal. [Analysis script](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_barnes_reversal_figure.py).
```

In the Figure 6 workbook, select the 24 six-month-old control mice (`Figure 6—figure supplement 3AB`). The median of their daily mean latencies was **18.3 s** on acquisition day 6, **32.0 s** on the first day at the opposite hole (day 9), and **20.8 s** on the third day at that hole (day 11). These are elapsed start-to-goal times for daily averages. The first switch day and the first individual post-switch trial are different observations [[8]](#animal-barnes-maze-ref-8).

### Robot and reinforcement-learning benchmark

Train the neuromorphic controller and a PPO or recurrent PPO policy with the original goal active [[12]](#animal-barnes-maze-ref-12). Use the same maze, sensor stream, action limits, reset rules, and scoring function. For an opposite-hole test, keep the landmarks and geometry fixed, move the goal 180°, and counterbalance the original goal, new goal, and start poses across independent seeds. Reveal identical success or failure feedback at hole inspection. Keep the pretrained representations and policies at the switch. Quantify transfer by comparing with a fresh run at the new goal under the same interaction budget. Record reward shaping, online memory, and all policy updates.

Run two evaluations. In **unannounced relocation**, both controllers start from their acquired policies and search for the new goal under the same trial limit. In **navigation after matched discovery**, give each controller one equivalent confirmed encounter with the new goal, then evaluate from held-out starts. Record whether that encounter comes from search or is supplied by the protocol.

| Outcome | Operational definition |
| --- | --- |
| **Primary latency** | Seconds from trial release to the first confirmed inspection of the current goal. Report entry latency separately if entry is a distinct event. Treat trials without a confirmed inspection as right-censored in time-to-event analysis. |
| **Recovery after relocation** | Trials, transitions, and cumulative interaction seconds from R1 to the first sequence of three consecutive new-goal-first trials. Count recovery at the third trial and report how many mice or seeds reach the criterion within budget. Three consecutive trials is a proposed scoring rule. |
| **Accuracy and perseveration** | Report the proportion of trials that find the new goal within the time limit and the proportion that check it first. Count old-goal checks separately from other wrong checks. Include failures in both proportions. |
| **Trajectory and search strategy** | Report path length to the first goal check and path efficiency, defined as shortest traversable distance divided by observed distance to the goal. Keep failures visible with the path traveled before timeout. Save timestamped positions, heading, and ordered hole checks. Scale position by maze radius and measure consecutive checks of adjacent holes in the same direction to characterize serial search. |

Plot the last acquisition window, R1, and subsequent reversal trials on the same trial axis. Show early post-switch trajectories with both goals marked. Report uncertainty across mice or independent robot seeds. Compare absolute seconds by platform and use door checks, trial counts, and normalized distance to compare search behavior. Log movement speed to help interpret latency differences.

Foster et al. modeled relocation of a hidden platform in a simulated Morris water maze with a temporal-difference controller and a coordinate-based memory that enabled one-trial updating [[13]](#animal-barnes-maze-ref-13). Banino et al. evaluated one-shot return to a hidden goal in an open-field navigation task with grid-like representations and deep RL [[14]](#animal-barnes-maze-ref-14). These studies motivate the matched-discovery test. Barreto et al. evaluated successor features across changes to rewards in a fixed four-room environment, providing a transfer-oriented RL comparison when a reusable spatial representation is central to the hypothesis [[15]](#animal-barnes-maze-ref-15). To obtain a comparable Barnes Maze result, run the RL baseline on the shared maze under the same scoring rules.

## References

(animal-barnes-maze-ref-1)=
[1] C. A. Barnes, “Memory deficits associated with senescence: A neurophysiological and behavioral study in the rat,” *J. Comp. Physiol. Psychol.*, vol. 93, no. 1, pp. 74–104, 1979, doi: [10.1037/h0077579](https://pubmed.ncbi.nlm.nih.gov/221551/).

(animal-barnes-maze-ref-2)=
[2] F. E. Harrison, R. S. Reiserer, A. J. Tomarken, and M. P. McDonald, “Spatial and nonspatial escape strategies in the Barnes maze,” *Learn. Mem.*, vol. 13, no. 6, pp. 809–819, 2006, doi: [10.1101/lm.334306](https://pubmed.ncbi.nlm.nih.gov/17101874/).

(animal-barnes-maze-ref-3)=
[3] J.-Y. Lee, D. Jung, and S. Royer, “Stochastic characterization of navigation strategies in an automated variant of the Barnes maze,” *eLife*, vol. 12, Art. no. RP88648, 2024, doi: [10.7554/eLife.88648.4](https://elifesciences.org/articles/88648).

(animal-barnes-maze-ref-4)=
[4] J.-Y. Lee, D. Jung, and S. Royer, “Vestibule_sequences,” GitHub. [Online]. Available: [Processed data and analysis code](https://github.com/sebiroyerlab/Vestibule_sequences/tree/dfe178bdc391c7c946d35178c2430eb7ca8b6b93).

(animal-barnes-maze-ref-5)=
[5] T. P. Patel et al., “An open-source toolbox for automated phenotyping of mice in behavioral tasks,” *Front. Behav. Neurosci.*, vol. 8, Art. no. 349, 2014, doi: [10.3389/fnbeh.2014.00349](https://www.frontiersin.org/journals/behavioral-neuroscience/articles/10.3389/fnbeh.2014.00349/full). [Online]. Available: [Barnes maze video S3](https://commons.wikimedia.org/wiki/File:An-open-source-toolbox-for-automated-phenotyping-of-mice-in-behavioral-tasks-Movie3.ogv).

(animal-barnes-maze-ref-6)=
[6] P. S. Dutta, “NeuroTrack AI,” GitHub. [Online]. Available: [Derived tracking and analysis export](https://github.com/ParthaSarathiDutta/neurotrack-ai/tree/53c2c482942e4a960d1c5858f1cdb8a130ff9602/public/example) and [source recordings from Salk AIRC](https://github.com/salk-airc/rse-takehome-2026/tree/main/data/barnes-maze).

(animal-barnes-maze-ref-7)=
[7] M. Hasantash, Y. Li, A. Torres-Herraez, C. Kellendonk, and C. Anacker, “Complementary roles of dorsal and ventral hippocampus in the flexible adaptation of goal-directed behavior,” *Sci. Adv.*, vol. 11, no. 48, Art. no. eadx7514, 2025, doi: [10.1126/sciadv.adx7514](https://www.science.org/doi/10.1126/sciadv.adx7514). [Online]. Available: [Dryad source data](https://datadryad.org/dataset/doi:10.5061/dryad.1zcrjdg59).

(animal-barnes-maze-ref-8)=
[8] M.-L. Huang, Y. Suzuki, H. Sasaguri, T. Saito, T. C. Saido, and I. Imayoshi, “Misclassification in memory modification in AppNL-G-F knock-in mouse model of Alzheimer’s disease,” *eLife*, vol. 14, Art. no. RP105347, 2025, doi: [10.7554/eLife.105347](https://elifesciences.org/articles/105347).

(animal-barnes-maze-ref-9)=
[9] T. P. O’Leary and R. E. Brown, “Optimization of apparatus design and behavioral measures for the assessment of visuo-spatial learning and memory of mice on the Barnes maze,” *Learn. Mem.*, vol. 20, no. 2, pp. 85–96, 2013, doi: [10.1101/lm.028076.112](https://pubmed.ncbi.nlm.nih.gov/23322557/).

(animal-barnes-maze-ref-10)=
[10] S. A. Laredo, M. Q. Steinman, C. F. Robles, E. Ferrer, B. J. Ragen, and B. C. Trainor, “Effects of defeat stress on behavioral flexibility in males and females: Modulation by the mu-opioid receptor,” *Eur. J. Neurosci.*, vol. 41, no. 4, pp. 434–441, 2015, doi: [10.1111/ejn.12824](https://pubmed.ncbi.nlm.nih.gov/25615538/).

(animal-barnes-maze-ref-11)=
[11] B. T. Tajti, O. Yoon, A. J. Ernyey, A. Gáspár, B. T. Varga, and I. Gyertyán, “Using appetitive motivation to train mice for spatial learning in the Barnes maze,” *BioMed Res. Int.*, vol. 2023, Art. no. 6625491, 2023, doi: [10.1155/2023/6625491](https://onlinelibrary.wiley.com/doi/10.1155/2023/6625491).

(animal-barnes-maze-ref-12)=
[12] J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov, “Proximal policy optimization algorithms,” *arXiv*, Jul. 2017, doi: [10.48550/arXiv.1707.06347](https://arxiv.org/abs/1707.06347).

(animal-barnes-maze-ref-13)=
[13] D. J. Foster, R. G. M. Morris, and P. Dayan, “A model of hippocampally dependent navigation, using the temporal difference learning rule,” *Hippocampus*, vol. 10, no. 1, pp. 1–16, 2000, doi: [10.1002/(SICI)1098-1063(2000)10:1%3C1::AID-HIPO1%3E3.0.CO%3B2-1](https://pubmed.ncbi.nlm.nih.gov/10706212/).

(animal-barnes-maze-ref-14)=
[14] A. Banino et al., “Vector-based navigation using grid-like representations in artificial agents,” *Nature*, vol. 557, no. 7705, pp. 429–433, 2018, doi: [10.1038/s41586-018-0102-6](https://www.nature.com/articles/s41586-018-0102-6).

(animal-barnes-maze-ref-15)=
[15] A. Barreto et al., “Successor features for transfer in reinforcement learning,” in *Adv. Neural Inf. Process. Syst.*, vol. 30, 2017. [Online]. Available: [NeurIPS proceedings](https://proceedings.neurips.cc/paper/2017/hash/350db081a661525235354dd3e19b8c05-Abstract.html).
