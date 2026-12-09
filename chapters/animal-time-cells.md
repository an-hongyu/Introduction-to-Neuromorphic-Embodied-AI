---
title: "10.8 Time Cells"
---

# 10.8 · Time Cells

## How the experiment was run

Kraus et al. placed a treadmill on the common stem of a figure-eight maze. Rats ran close to the same position on the apparatus while the treadmill imposed different running speeds, then completed a spatial alternation trial. Some recording sessions held time on the belt fixed and others held distance traveled fixed. The manipulation lets elapsed time and path length change relative to each other [[1]](#animal-time-cells-ref-1).

```{figure} ../assets/animal-navigation/time-cells-setup.webp
:alt: Figure-eight alternation maze with a treadmill on the shared stem, three water ports, and synchronized CA1, belt-speed and video streams.

Kraus et al. apparatus redrawn from Figure 1 [[1]](#animal-time-cells-ref-1). Each run begins with water on the central stem. The belt runs at the selected speed, then the animal completes the alternation trial. Synchronize spikes and belt motion to the start of the treadmill run.
```

## What the instruments produced

The recordings contain hippocampal spike times, treadmill movement and trial information. The Dryad release includes trial-level MATLAB files for reanalysis and the Drive teaching copy contains authors’ processed tables and analysis code. Use a trial-level release to generate new rasters or fits [[2]](#animal-time-cells-ref-2) [[3]](#animal-time-cells-ref-3).

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| Trial-level treadmill recordings used in the Kraus analysis and the Abramson reanalysis. | Kraus et al., *Neuron* [[1]](#animal-time-cells-ref-1) and Abramson et al., *eLife* [[3]](#animal-time-cells-ref-3). Dryad release [[2]](#animal-time-cells-ref-2). | [Dryad trial-level MATLAB files](https://datadryad.org/dataset/doi%3A10.5061/dryad.ngf1vhhxp) | Available from Dryad. |
| Abramson processed results and analysis code. Use these to inspect the reanalysis and its derived outputs. | Abramson et al., *eLife* [[3]](#animal-time-cells-ref-3). | [Download authors’ code and derived outputs](https://codeload.github.com/derdikman/Abramson_code/zip/943dead3e093eea9c105ae83cebdd94b9011268c) | [Processed analysis ZIP](https://drive.google.com/file/d/1Sxrygq5wy3gQDy4eOsbMSvB6OoHNFI8C/view) |

```{figure} ../assets/animal-navigation/time-distance-alignment.webp
:alt: Schematic firing curves for time and distance tuning at two treadmill speeds, aligned both ways.

Teaching curves illustrate the effect of changing belt speed. A time-tuned field lines up in time across speeds and a distance-tuned field lines up in distance. These curves are schematic.
```

## How to analyze the sequence

Use treadmill-motion onset as time zero and integrate the belt speed to obtain distance along the belt. Align each unit’s spikes both by time and by distance. Plot rasters and occupancy-corrected tuning curves grouped by treadmill speed. For held-out trials compare likelihoods of models that use time, distance, both, or movement covariates. Kraus et al. included actual XY position, speed and recent spiking in their neural models. An end-of-run peak may also be reward- or event-related, so check alignment to the endpoint as well as the start.

## What the authors found

Kraus et al. found that many neurons were influenced by both time and distance and that some were more selective for one. The later reanalysis reported more time-dominant coding in fixed-time conditions and more distance-dominant coding in fixed-distance conditions under the authors’ comparisons [[1]](#animal-time-cells-ref-1) [[3]](#animal-time-cells-ref-3). For the [time-cell model in Chapter 4](02-spatial-cells.md#time-cell-models), estimate the peak time, width and trial-to-trial reliability across multiple speeds. Repeat the estimate in the distance coordinate to establish which interpretation the data support.

## References

(animal-time-cells-ref-1)=
[1] B. J. Kraus, R. J. Robinson II, J. A. White, H. Eichenbaum, and M. E. Hasselmo, “Hippocampal ‘time cells’: Time versus path integration,” *Neuron*, vol. 78, no. 6, pp. 1090–1101, 2013, doi: [10.1016/j.neuron.2013.04.015](https://pubmed.ncbi.nlm.nih.gov/23707613/).

(animal-time-cells-ref-2)=
[2] S. Abramson, B. J. Kraus, J. A. White, M. E. Hasselmo, G. Morris, and D. Derdikman, “Data from: Time or distance: flexible coding of hippocampal cells,” Dryad, 2024, doi: [10.5061/dryad.ngf1vhhxp](https://datadryad.org/dataset/doi%3A10.5061/dryad.ngf1vhhxp).

(animal-time-cells-ref-3)=
[3] S. Abramson et al., “Flexible coding of time or distance in hippocampal cells,” *eLife*, vol. 12, Art. no. e83930, 2023, doi: [10.7554/eLife.83930](https://elifesciences.org/articles/83930). [Online]. Available: [Processed results and analysis code](https://github.com/derdikman/Abramson_code/tree/943dead3e093eea9c105ae83cebdd94b9011268c).
