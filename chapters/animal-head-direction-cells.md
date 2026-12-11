---
title: "10.5 Head-Direction Cells"
---

# 10.5 · Head-Direction Cells

## How the experiment was run

Taube et al. tracked head angle in freely moving rats and measured how postsubicular units fired across directions [[1]](#animal-head-direction-cells-ref-1). Peyrache et al. later recorded populations of directional cells during foraging and sleep. Their open mouse recordings provide a complementary population example [[2]](#animal-head-direction-cells-ref-2) [[3]](#animal-head-direction-cells-ref-3).

### A single rat cell in an open field

Lomi et al. recorded single units in the anteroventral thalamus (AV) while rats foraged in a 90 × 90 cm square. The [robot experiment](#hd-calibration-lab) follows an author-classified head-direction cell, unit t2_c1 from rat R762. It uses two halves of a single light trial. Fit on Block A and keep the parameters fixed for Block B [[4]](#animal-head-direction-cells-ref-4) [[5]](#animal-head-direction-cells-ref-5).

```{figure} ../assets/animal-navigation/lomi-head-direction-setup.webp
:label: lomi-hd-setup
:alt: Two schematics of the same 90 cm arena show the head pointing in the same direction at different positions.

The two blocks come from one lit foraging recording. The two head markers define a direction in the camera plane. The positions and arrows in this setup schematic illustrate how the same direction can occur in different parts of the arena. [Original apparatus and recording sites](https://pmc.ncbi.nlm.nih.gov/articles/PMC10336163/#fig1).
```

## What the instruments produced

The archive contains the position and azimuth derived from the two head-mounted LEDs, a 50 Hz tracking clock, and sorted spike times. The example uses the light1 record of session R762_190219_T2_sdata.mat. For replay, convert pixels to centimeters using the stored scale, estimate the square origin from the tracking extent, and reverse the image y-axis and the sign of the azimuth. The display has 0° to the right and increases counterclockwise. The chart uses measured head angle at each sample. Align each spike to the preceding tracking sample and discard invalid or out-of-arena samples. Blocks A and B retain **1,152** and **1,256** spikes, respectively [[4]](#animal-head-direction-cells-ref-4) [[5]](#animal-head-direction-cells-ref-5).

```{figure} ../assets/animal-navigation/lomi-head-direction-recordings.webp
:label: lomi-hd-tuning
:alt: Two rat trajectories show scattered spike locations across the square, while their polar tuning curves have a shared southwest lobe.

Measured paths and spikes, with rate by heading beneath. Spike locations span the arena. The curves for the same cell prefer approximately 225° and 223° in the two halves. Derived from the Lomi et al. archive under CC BY 4.0 [[5]](#animal-head-direction-cells-ref-5).
```

### Data sources and downloads

| Recording | Publication and archive | Download |
| --- | --- | --- |
| R762, anteroventral thalamus, unit t2_c1. Both blocks include 50 Hz position, measured heading, and aligned spike times. | Lomi, Jeffery, and Mitchell, *iScience* [[4]](#animal-head-direction-cells-ref-4) · Figshare [[5]](#animal-head-direction-cells-ref-5). | [Teaching extract (ZIP)](/lomi-r762-head-direction.zip) · [Original R762 ZIP](https://ndownloader.figshare.com/files/40536182) |
| Mouse32-140822. Paired LED series, unit annotations, and wake/sleep intervals. | Peyrache et al., *Nat. Neurosci.* [[2]](#animal-head-direction-cells-ref-2) · DANDI 000056 [[3]](#animal-head-direction-cells-ref-3). | [Pinned collection](https://dandiarchive.org/dandiset/000056/0.261106.1949) · [Original NWB](https://api.dandiarchive.org/api/assets/fca18e96-673f-47c2-9db6-f924c9324cb3/download/) · [Mouse32 Drive copy](https://drive.google.com/file/d/1RFSuwOoYpyWbldKX7_KFKgBLPGDS8I8x/view) |

## How to analyze directional tuning

Compute head angle as $\operatorname{atan2}(\Delta y,\Delta x)$ from the vector pointing from the rear LED to the front LED. Use that measured angle even when the animal pauses or faces differently from its movement. Accumulate spike counts and dwell time in 10° bins. Smooth counts and dwell independently with a circular Gaussian of one bin, then divide to obtain Hz. Mask angles with less than 1 s of observed dwell. Circular smoothing makes 359° and 0° neighbors.

The preferred direction is the circular mean weighted by the angle-bin rates. Concentration $R$ measures the resultant length after normalizing those weights, with larger values indicating stronger concentration. Compare both the shortest angular difference and the dwell-weighted RMSE across matched angle bins. A similar preferred direction can coexist with different peak rates or different tuning widths.

(hd-calibration-lab)=
## Reproduce head-direction tuning with a yaw-driven robot

In replay, the virtual robot follows the rat's positions and receives its measured head angle as body yaw. The lab treats yaw as a known input. A circular Gaussian transforms yaw $\theta$ into the current of one leaky integrate-and-fire neuron.

$$
I(\theta)=145\,\text{pA}+G\exp\!\left[-\frac{\operatorname{wrap}(\theta-\theta_0)^2}{2\sigma^2}\right].
$$

Here $\operatorname{wrap}$ takes the signed shortest angle in $[-180^\circ,180^\circ)$. The LIF time constant is 30 ms, the threshold is −50 mV, the reset is −65 mV, and the refractory interval is 2 ms. Fit $\theta_0$, $\sigma$, and peak gain $G$ using Block A rates and heading dwell times. The replay integrates the neuron in time to produce individual spikes. The position plots place those events where the rat or robot was at that time. The polar plots group those same events by **heading**.

[Open the head-direction experiment at full width](/hd-calibration.html).

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/hd-calibration.html
:label: hd-calibration-interactive
:class: hd-calibration-lab
:title: Compare recorded rat and simulated robot directional firing
:width: 100%
```

### Student experiment

1. **Fit Block A.** Select **Fit on Block A**. The preferred input direction is 225°, the Gaussian width is 78°, and the gain is 10 pA. Move the preferred direction through 0° to see the tuning lobe wrap around the polar plot.
2. **Test Block B.** Restore the fit, lock the parameters, then switch to the second block. Compare preferred angles, peak firing rates and tuning RMSE. The width slider controls the input current profile. The LIF threshold also shapes the width of the measured firing-rate curve.
3. **Watch spikes accumulate.** Select **Reset robot**, then **Play replay**. The left-side recording stays visible while the robot accumulates spikes and angular exposure. The whole-block comparison returns at the end of replay.
4. **Turn in place.** Select the fitted heading and hold it for 2 s. Repeat at the opposite heading with the robot at the same location. A full sweep rotates once in 36 simulated seconds and gives each 10° bin a second of dwell time.

## What the authors found

Lomi et al. found heading-sensitive units in AV alongside cells that carry location and theta-related signals. In this teaching unit the model recovers the preferred direction with a small error in Block B and has a lower peak rate and a more concentrated tuning curve than the animal [[4]](#animal-head-direction-cells-ref-4).

| Block | Rat preferred | Robot preferred | Angular error | Tuning RMSE | Peak Hz, rat / robot |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · calibration | 224.72° | 225.60° | 0.88° | 1.58 Hz | 12.53 / 9.52 |
| B · validation | 222.53° | 225.45° | 2.92° | 2.18 Hz | 13.12 / 9.58 |

This example tests a single neuron's yaw response under matched exposure. For gyro integration and landmark correction, use the [ring-model notebook](../notebooks/head_direction_cells.ipynb). [Rebuild the data and figures](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_lomi_heading_replay.py).

## Population recording extension

Peyrache et al. tracked mice in a small arena and recorded directional populations in the anterodorsal thalamus and postsubiculum. The relationships between cells during waking persisted during sleep, consistent with internal organization of the head-direction system [[2]](#animal-head-direction-cells-ref-2). The paired LED streams and wake/sleep intervals are available in DANDI [[3]](#animal-head-direction-cells-ref-3).

```{figure} ../assets/animal-navigation/head-direction-cells-setup.webp
:alt: A mouse forages in a 53 by 46 centimetre arena wearing red and blue LEDs, with sleep before and after the awake epoch.

Mouse recording arrangement redrawn from Peyrache et al. [[2]](#animal-head-direction-cells-ref-2). Paired LEDs measure the head axis during waking.
```

```{figure} ../assets/animal-navigation/head-direction-tuning.webp
:alt: Polar plots of angular exposure and firing rate for one directional cell.

Mouse32-140822, archived wake epoch. Left, time at each angle. Right, firing rate divided by angular exposure for an author-labeled cell. Angles are relative to the red-to-blue LED axis with image y reversed.
```

## References

(animal-head-direction-cells-ref-1)=
[1] J. S. Taube, R. U. Muller, and J. B. Ranck, Jr., “Head-direction cells recorded from the postsubiculum in freely moving rats. I. Description and quantitative analysis,” *J. Neurosci.*, vol. 10, no. 2, pp. 420–435, 1990, doi: [10.1523/JNEUROSCI.10-02-00420.1990](https://www.jneurosci.org/content/10/2/420).

(animal-head-direction-cells-ref-2)=
[2] A. Peyrache, M. M. Lacroix, P. C. Petersen, and G. Buzsáki, “Internally organized mechanisms of the head direction sense,” *Nat. Neurosci.*, vol. 18, pp. 569–575, 2015, doi: [10.1038/nn.3968](https://www.nature.com/articles/nn.3968).

(animal-head-direction-cells-ref-3)=
[3] A. Peyrache et al., “Internally organized mechanisms of the head direction sense,” DANDI Archive, Dandiset 000056, ver. 0.261106.1949, 2026, doi: [10.48324/dandi.000056/0.261106.1949](https://dandiarchive.org/dandiset/000056/0.261106.1949).

(animal-head-direction-cells-ref-4)=
[4] E. Lomi, K. J. Jeffery, and A. S. Mitchell, “Convergence of location, direction, and theta in the rat anteroventral thalamic nucleus,” *iScience*, vol. 26, no. 7, Art. no. 106993, 2023, doi: [10.1016/j.isci.2023.106993](https://pubmed.ncbi.nlm.nih.gov/37448560/).

(animal-head-direction-cells-ref-5)=
[5] K. J. Jeffery, “Data + code for Lomi et al., 2023,” Figshare, ver. 1, 2023, doi: [10.6084/m9.figshare.22802861.v1](https://figshare.com/articles/dataset/_strong_Data_code_for_Lomi_et_al_2023_strong_/22802861).
