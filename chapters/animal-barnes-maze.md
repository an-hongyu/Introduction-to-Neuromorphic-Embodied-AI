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

```{figure} ../assets/animal-navigation/barnes-mouse-path.webp
:alt: Recorded body-center path from Salk test53 in video coordinates with the detected openings.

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

## References

(animal-barnes-maze-ref-1)=
[1] C. A. Barnes, “Memory deficits associated with senescence: A neurophysiological and behavioral study in the rat,” *J. Comp. Physiol. Psychol.*, vol. 93, no. 1, pp. 74–104, 1979, doi: [10.1037/h0077579](https://pubmed.ncbi.nlm.nih.gov/221552/).

(animal-barnes-maze-ref-2)=
[2] F. E. Harrison, R. S. Reiserer, A. J. Tomarken, and M. P. McDonald, “Spatial and nonspatial escape strategies in the Barnes maze,” *Learn. Mem.*, vol. 13, no. 6, pp. 809–819, 2006, doi: [10.1101/lm.334306](https://pubmed.ncbi.nlm.nih.gov/17101863/).

(animal-barnes-maze-ref-3)=
[3] J.-Y. Lee, D. Jung, and S. Royer, “Stochastic characterization of navigation strategies in an automated variant of the Barnes maze,” *eLife*, vol. 12, Art. no. RP88648, 2024, doi: [10.7554/eLife.88648.4](https://elifesciences.org/articles/88648).

(animal-barnes-maze-ref-4)=
[4] J.-Y. Lee, D. Jung, and S. Royer, “Vestibule_sequences,” GitHub. [Online]. Available: [Processed data and analysis code](https://github.com/sebiroyerlab/Vestibule_sequences/tree/dfe178bdc391c7c946d35178c2430eb7ca8b6b93).

(animal-barnes-maze-ref-5)=
[5] T. P. Patel et al., “An open-source toolbox for automated phenotyping of mice in behavioral tasks,” *Front. Behav. Neurosci.*, vol. 8, Art. no. 349, 2014, doi: [10.3389/fnbeh.2014.00349](https://www.frontiersin.org/journals/behavioral-neuroscience/articles/10.3389/fnbeh.2014.00349/full). [Online]. Available: [Barnes maze video S3](https://commons.wikimedia.org/wiki/File:An-open-source-toolbox-for-automated-phenotyping-of-mice-in-behavioral-tasks-Movie3.ogv).

(animal-barnes-maze-ref-6)=
[6] P. S. Dutta, “NeuroTrack AI,” GitHub. [Online]. Available: [Derived tracking and analysis export](https://github.com/ParthaSarathiDutta/neurotrack-ai/tree/53c2c482942e4a960d1c5858f1cdb8a130ff9602/public/example) and [source recordings from Salk AIRC](https://github.com/salk-airc/rse-takehome-2026/tree/main/data/barnes-maze).
