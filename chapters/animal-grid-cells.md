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

## Rat recording for the robot lab

Gardner et al. tracked rats as they foraged for scattered food in a 150 × 150 cm square with 50 cm walls. Neuropixels probes recorded sorted single-unit spikes in the medial entorhinal cortex–parasubiculum region. The authors found that the joint activity of grid cells belonging to a single module occupied a toroidal manifold. Here we use a single cell from that archive to measure its repeating fields in physical space [[3]](#animal-grid-cells-ref-3) [[4]](#animal-grid-cells-ref-4).

```{figure} ../assets/animal-navigation/gardner-grid-setup.webp
:label: gardner-grid-setup
:alt: A 150 cm square arena, followed by a timeline with two adjacent 12-minute blocks for fitting and testing.

Teaching setup for Rat R. Both blocks are from the same open-field recording on day 1. Block A fits the robot. Block B evaluates the same parameters on a different trajectory. [Original study, Fig. 1](https://www.nature.com/articles/s41586-021-04268-7#Fig1).
```

### Tracking, spikes, and rate maps

The example follows Rat R, day 1, grid module 1, unit key `81` in `spikes_mod1`. Blocks A and B are 7577–8297 s and 8297–9017 s on the source clock. We downsample archived 100 Hz XY positions to 50 Hz and rotate and translate the coordinates into the known square using the tracking hull. We retain in-arena samples from 2.5 to 200 cm/s and align each spike to its preceding valid tracking interval. This retains **1,963** and **1,893** spikes, respectively. The cell was selected for visible, stable hexagonal fields across the two blocks. The numerical model fit uses Block A.

```{figure} ../assets/animal-navigation/gardner-rat-r-grid-fields.webp
:label: gardner-grid-fields
:alt: Two blocks of recorded trajectories with red spike dots, two-dimensional firing-rate maps with repeated hotspots, and autocorrelations with six peaks around the center.

Rat R, module 1, unit 81. Gray paths show valid movement samples and red dots locate individual spikes. The rate maps show repeated fields in the square. The central autocorrelation peak marks zero displacement. The six surrounding peaks show the nearest repeating offsets. Data from Gardner and Hermansen [[4]](#animal-grid-cells-ref-4), CC0.
```

Download [both blocks of aligned trajectories and spike timestamps (ZIP)](/gardner-rat-r-grid-cell.zip). The CSVs retain the source clock and the replay clock. [Teaching data in Google Drive](https://drive.google.com/file/d/1pgn2SRu_DjVz8-X5apRtZIlu4dKrylxE/view). The full collection covers multiple rats, modules, and recording conditions. The raw member for this example is `rat_r_day1_grid_modules_1_2_3.npz` in the [original Figshare archive](https://figshare.com/articles/dataset/Toroidal_topology_of_population_activity_in_grid_cells/16764508/6).

(grid-calibration-lab)=
## Match the rat’s grid fields with a LiDAR robot

In **Follow recorded rat path**, both panels use the same route and timing. Two ideal LiDAR beams directed at the west and south walls of the known square estimate the robot’s position. The virtual robot uses the [three-axis cosine grid encoder from Chapter 4](#grid-cosine-model), based on Liu and colleagues’ spatial-cell work, and feeds the resulting drive to an LIF neuron. Each robot spike is generated by a threshold crossing in the model. The rat’s recorded spike times are used to compute the reference maps.

Let the LiDAR estimate be $\hat{\mathbf r}=(\hat x,\hat y)$ in cm. The six adjustable parameters are nearest-neighbor spacing $\lambda$, lattice orientation $\theta$, two spatial phase shifts $\mathbf p=(p_x,p_y)$, current gain $G$, and cutoff $c_0$. Using the Chapter 4 wave vectors $\mathbf e_m$ at $\theta+30^\circ+60^\circ m$:

$$
c(\hat{\mathbf r})=\frac13\sum_{m=0}^{2}\cos\left(\frac{4\pi}{\sqrt3\lambda}\,\mathbf e_m^\mathsf T(\hat{\mathbf r}-\mathbf p)\right),\qquad
I(\hat{\mathbf r})=140\,\text{pA}+G\left[\frac{c(\hat{\mathbf r})-c_0}{1-c_0}\right]_+ .
$$

The teaching LIF uses a 30 ms membrane time constant, 100 MΩ resistance, −50 mV threshold, −65 mV rest and reset, and 2 ms refractory period. The stored fit minimizes dwell-weighted error between the rat's Block A rate map and the occupancy-normalized map predicted from the model's steady LIF response. The browser integrates the neuron over time to produce a separate spike train and a simulated map. This is a position-driven model for learning about grid geometry and spike generation. It assumes a known square and calibrated wall directions.

[Open the grid-cell experiment at full width](/grid-calibration.html).

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/grid-calibration.html
:label: grid-calibration-interactive
:class: grid-calibration-lab
:title: Compare recorded rat grid fields with a LiDAR–LIF robot
:width: 100%
```

### Student experiment

1. **Change one parameter at a time in Block A.** Start from **Load Block A fit**. Decrease spacing to bring firing peaks closer together. Rotate the lattice, then try shifting it in x or y. Phase shifts change the peaks’ locations while keeping their periodic offsets.
2. **Compare gridness with map agreement.** Switch the lower plots to **Spatial autocorrelation**. A shifted robot lattice can remain strongly hexagonal while the robot and rat fire in different places. Observe both gridness and map correlation. Try changing the cutoff to adjust the area receiving drive and changing the gain to adjust how often the LIF fires.
3. **Test Block B.** Restore the Block A fit and check **Lock parameters**. Switch to Block B and compare firing-rate maps, map error, and gridness on the new trajectory.
4. **Replay or navigate.** **Reset robot** clears the robot's trajectory, spike dots and map. Play the replay to watch them form while the rat recording stays visible. In **Navigate to a target**, click several destinations in the robot arena to cross repeated fields. The robot’s map in this mode uses its own route and dwell times.

### Compare the results

Both panels bin spatial counts and dwell time on a 5 cm grid. Each is smoothed separately with a 5 cm Gaussian before division. Gray bins have less than 0.5 s of raw dwell or, for autocorrelation, fewer than 30 valid overlapping bins or undefined correlation. **RMSE** weights shared firing-rate bins by rat dwell time. **Map correlation** is Pearson's $r$ across the shared bins. **Gridness** uses the difference between the lowest of the 60° and 120° autocorrelation-rotation correlations and the highest of the 30°, 90° and 150° correlations. The annulus is fixed for both blocks and models at 0.55–1.35 times the Block A fitted spacing.

| Recording | Rat peak | Robot peak | Rate-map RMSE | Map correlation | Rat gridness | Robot gridness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Block A · fit | 11.60 Hz | 10.74 Hz | 1.77 Hz | 0.82 | 1.21 | 1.48 |
| Block B · held out | 13.24 Hz | 10.71 Hz | 1.92 Hz | 0.82 | 1.28 | 1.44 |

The Block A fit places neighboring peaks **57.6 cm** apart at **18.3°** relative to the arena x axis. In held-out Block B, the model recovers the repeating pattern and has stronger sixfold symmetry than the recorded cell, while underestimating the peak rate. This comparison assesses one selected cell within one session. [Rebuild the data and figures](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_gardner_grid_replay.py) · [Grid-to-place notebook](../notebooks/grid_to_place.ipynb).

## References

(animal-grid-cells-ref-1)=
[1] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” *Science*, vol. 312, no. 5774, pp. 758–762, 2006, doi: [10.1126/science.1125572](https://www.science.org/doi/10.1126/science.1125572).

(animal-grid-cells-ref-2)=
[2] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151, 2025, doi: [10.48324/dandi.000582/0.251111.2151](https://dandiarchive.org/dandiset/000582/0.251111.2151).

(animal-grid-cells-ref-3)=
[3] R. J. Gardner et al., “Toroidal topology of population activity in grid cells,” *Nature*, vol. 602, pp. 123–128, 2022, doi: [10.1038/s41586-021-04268-7](https://www.nature.com/articles/s41586-021-04268-7).

(animal-grid-cells-ref-4)=
[4] R. Gardner and E. Hermansen, “Toroidal topology of population activity in grid cells,” Figshare, ver. 6, 2022, doi: [10.6084/m9.figshare.16764508.v6](https://figshare.com/articles/dataset/Toroidal_topology_of_population_activity_in_grid_cells/16764508/6).
