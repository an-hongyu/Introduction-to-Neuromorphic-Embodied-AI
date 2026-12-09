---
title: "10.3 Place Cells"
---

# 10.3 · Place Cells

## How the experiment was run

O’Keefe and Dostrovsky reported spatially selective hippocampal firing in freely moving rats [[1]](#animal-place-cells-ref-1). A place-field experiment aligns a tracked path with timestamped spikes from an individual neuron. Places are visited unevenly, so a cluster of spike markers on a plot only identifies a candidate field until time spent at those locations is considered. The MotivationalT rat T-maze provides a paired CA1 and tracking example for making this distinction [[2]](#animal-place-cells-ref-2).

```{figure} ../assets/animal-navigation/place-cells-setup.webp
:alt: Carey’s T-maze and parallel position-camera and dorsal CA1 tetrode streams for locating a spike on the track.

Recording arrangement for the MotivationalT CA1 example. The overhead camera tracks the animal on the elevated maze while tetrodes record neural activity. Use their shared clock to assign each spike to a position [[2]](#animal-place-cells-ref-2). [Original experiment and task figure](https://www.nature.com/articles/s41593-019-0464-6#Fig1).
```

## What the instruments produced

The video tracker measured XY over time and tetrode recordings provided individual spike times. In the teaching example, both streams come from the archived trial intervals of rat `R050`, session `R050-2014-03-30`. Read tracking and spikes on their shared clock, convert the video axes with the session keys and discard samples across tracking gaps. Keep the arm and trial labels for route-specific comparisons.

```{figure} ../assets/animal-navigation/place-rate-map.webp
:alt: Positions and spikes from one rat hippocampal unit alongside its occupancy-normalized rate map.

MotivationalT rat R050. The left panel overlays aligned spikes on positions within archived trial intervals. The right panel divides smoothed spike counts by smoothed dwell time on a 4 cm grid and masks bins with absent or insufficient tracking support. See the figure script for the unit file and thresholds.
```

Wood et al. used the shared T-maze stem to compare firing across trial contexts [[3]](#animal-place-cells-ref-3).

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| MotivationalT R050, 2014-03-30. The example field uses camera positions, sorted CA1 spikes and archived trial intervals. | Carey, Tanaka, and van der Meer, *Nature Neuroscience* [[4]](#animal-place-cells-ref-4). DataLad release [[2]](#animal-place-cells-ref-2). | [MotivationalT sessions](https://datasets.datalad.org/?dir=/labs/mvdm/MotivationalT) | [R050 ZIP](https://drive.google.com/file/d/1RPukqigwWB6IaAUKFkh4xthpLz7jnIbh/view), [R042 ZIP](https://drive.google.com/file/d/1-oCZSjtTO6ypuAEFZ-hKvXoLNNjhmN2A/view), [R044 ZIP](https://drive.google.com/file/d/1Exn0FZwylMNGzrFkFqFi66tZP4UDmABV/view) |

## How to analyze the field

Use $\widehat{\lambda}_b=N_b/T_b$, with $N_b$ the spike count and $T_b$ the exposure time in bin $b$. Accumulate the observed duration of valid tracking intervals when frame spacing varies. Match the smoothing and occupancy mask between animal and SNN estimates. On a narrow T-maze, a graph coordinate along each arm can reduce noise. Keep overlapping outbound and inbound runs distinguished by direction and retain left/right labels on the common stem. Fit the field on some passes, then evaluate held-out firing-rate prediction and compare peak location, baseline, width and spatial information.

## What the experiment shows

The early result was that location is reflected in hippocampal firing. The T-maze evidence additionally shows that the same location can have different firing rates in different trial contexts [[3]](#animal-place-cells-ref-3). The figure illustrates how one recording maps into a rate field and a single-session fit provides a teaching example of occupancy normalization. In [Lab 6](../notebooks/place_cells.ipynb), replay the observed path through `rate(x,y)` and compare the estimated animal and model fields before using the model in closed loop.

## References

(animal-place-cells-ref-1)=
[1] J. O’Keefe and J. Dostrovsky, “The hippocampus as a spatial map. Preliminary evidence from unit activity in the freely-moving rat,” *Brain Res.*, vol. 34, no. 1, pp. 171–175, 1971, doi: [10.1016/0006-8993(71)90358-1](https://pubmed.ncbi.nlm.nih.gov/5124915/).

(animal-place-cells-ref-2)=
[2] M. A. A. van der Meer, “MotivationalT,” DataLad. [Online]. Available: [Dataset and files](https://datasets.datalad.org/?dir=/labs/mvdm/MotivationalT).

(animal-place-cells-ref-3)=
[3] E. R. Wood, P. A. Dudchenko, R. J. Robitsek, and H. Eichenbaum, “Hippocampal neurons encode information about different types of memory episodes occurring in the same location,” *Neuron*, vol. 27, no. 3, pp. 623–633, 2000, doi: [10.1016/S0896-6273(00)00071-4](https://pubmed.ncbi.nlm.nih.gov/11055443/).

(animal-place-cells-ref-4)=
[4] A. A. Carey, Y. Tanaka, and M. A. A. van der Meer, “Reward revaluation biases hippocampal replay content away from the preferred outcome,” *Nat. Neurosci.*, vol. 22, pp. 1450–1459, 2019, doi: [10.1038/s41593-019-0464-6](https://www.nature.com/articles/s41593-019-0464-6).
