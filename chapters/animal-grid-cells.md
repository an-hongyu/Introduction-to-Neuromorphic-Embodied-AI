---
title: "10.4 Grid Cells"
---

# 10.4 · Grid Cells

## How the experiment was run

Sargolini et al. recorded individual units from medial entorhinal cortex while trained rats foraged in a square open field. They measured head position and direction to examine how the same units responded to location, orientation and running speed. Open sessions in DANDI include the position and spikes needed for spatial maps. Some sessions provide a second LED for estimating heading [[1]](#animal-grid-cells-ref-1) [[2]](#animal-grid-cells-ref-2).

```{figure} ../assets/animal-navigation/grid-cells-setup.webp
:alt: A rat freely foraging in a one-metre square box with head-mounted LED tracking and medial entorhinal neural recording.

Sargolini et al. square open-field setup redrawn from the paper and NWB metadata [[1]](#animal-grid-cells-ref-1) [[2]](#animal-grid-cells-ref-2). Record positions and sorted MEC spikes as the rat explores the arena. Paired LEDs in some sessions also support an estimate of head direction.
```

## What the instruments produced

In session `sub-10073_ses-17010302`, the NWB file contains a 50 Hz XY series from one tracking LED and timestamped spikes from sorted units. Use NWB metadata for unit conversion. This session serves positions and spikes for a spatial rate map. Head direction should come from paired LEDs in an appropriate recording or from an independently calibrated angular series.

```{figure} ../assets/animal-navigation/grid-rate-map.webp
:alt: Map of an entorhinal unit’s firing across a square arena and its two-dimensional spatial autocorrelation.

An open-field recording from DANDI 000582. The left panel shows the estimated firing field and the right panel correlates the map with spatially shifted copies over valid shared bins. The central peak occurs at zero shift. Surrounding peaks tell us where features repeat.
```

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| DANDI 000582. Session 10073-17010302 contains the spikes and tracked positions used for the figure. | Sargolini et al., *Science* [[1]](#animal-grid-cells-ref-1). DANDI release [[2]](#animal-grid-cells-ref-2). | [Pinned collection](https://dandiarchive.org/dandiset/000582/0.251111.2151) · [Download example NWB](https://api.dandiarchive.org/api/assets/2b9e441b-56bc-4be2-893e-0e02d22d239d/download/) | [10073 NWB](https://drive.google.com/file/d/1cNnxIYZyCzoTQa6xINcbtwOesALyQnuQ/view), [10697 NWB](https://drive.google.com/file/d/1_y1cpcQ1rbqkoxUZwi2ZHvBJ0Np_LFbP/view), [10704 NWB](https://drive.google.com/file/d/1hVLfTPAy6tZZn3foCGpFV8Kod3t3dnM1/view) |

## How to analyze periodicity

1. Divide two-dimensional spike counts by tracking exposure. Smooth counts and dwell time separately and mask low-occupancy bins.
2. Compute autocorrelation for shifts in two dimensions using valid overlapping bins. Six regularly spaced surrounding peaks indicate hexagonal periodicity. The radius of the first ring estimates spacing, and the angles of its peaks estimate orientation.
3. Test hexagonal symmetry with a declared autocorrelation annulus. A common gridness measure compares correlations at rotations of 60° and 120° with those at 30°, 90° and 150°. Use held-out time blocks and temporal shifts of the unit’s spike train to gauge stability and the false-positive rate. Estimate phase from the fitted firing map in the original arena coordinate frame.

## What the authors found

The authors reported many grid cells in layer II and both grid and head-direction signals in deeper layers, including units conjunctively modulated by position and heading. This establishes mixed coding as well as periodic spatial tuning [[1]](#animal-grid-cells-ref-1). For [Lab 7](../notebooks/grid_to_place.ipynb), set grid spacing and orientation from the observed maps and test the simulated inputs under identical occupancy. A claim that a readout predicts real hippocampal place fields requires held-out hippocampal outputs from an appropriate simultaneous recording.

## References

(animal-grid-cells-ref-1)=
[1] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” *Science*, vol. 312, no. 5774, pp. 758–762, 2006, doi: [10.1126/science.1125572](https://www.science.org/doi/10.1126/science.1125572).

(animal-grid-cells-ref-2)=
[2] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151. [Online]. Available: [NWB recordings](https://dandiarchive.org/dandiset/000582/0.251111.2151).
