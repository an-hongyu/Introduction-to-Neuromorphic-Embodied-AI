---
title: "10.5 Head-Direction Cells"
---

# 10.5 · Head-Direction Cells

## How the experiment was run

Taube et al. tracked head angle in freely moving rats and measured how postsubicular units fired across directions [[1]](#animal-head-direction-cells-ref-1). Peyrache et al. tracked red and blue head-mounted LEDs while mice foraged in a small arena and recorded populations in the anterodorsal thalamus and postsubiculum. Sleep epochs before and after foraging let the authors ask whether relationships among the cells persist without external heading cues [[2]](#animal-head-direction-cells-ref-2).

```{figure} ../assets/animal-navigation/head-direction-cells-setup.webp
:alt: A mouse forages in a 53 by 46 centimetre arena wearing red and blue tracking LEDs, with thalamic and postsubicular recording and sleep before and after the awake epoch.

Peyrache et al. setup redrawn from the paper’s Methods [[2]](#animal-head-direction-cells-ref-2). Estimate the head axis from the two LEDs during waking and compare the organization of simultaneous activity during the pre- and post-foraging sleep epochs.
```

## What the instruments produced

DANDI 000056 contains spike times, paired LED series or other session-specific head-tracking data, and session metadata. `Mouse32-140822` contains paired LED camera coordinates and unit annotations. Mask invalid samples for either LED. Establish which LED is forward and which direction zero denotes before comparing a preferred firing angle with Gazebo yaw [[3]](#animal-head-direction-cells-ref-3).

```{figure} ../assets/animal-navigation/head-direction-tuning.webp
:alt: Polar plots of observed heading exposure and angular firing rate for a classified direction unit.

DANDI mouse session `Mouse32-140822`. The measured camera angle is the red-to-blue LED axis with the image y-axis reversed. The analysis uses only the archived wake epoch. Left, time spent at each angle. Right, firing rate divided by exposure for an author-labeled head-direction cell. Absolute angle is relative to the chosen LED axis.
```

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| DANDI 000056. Paired LED series, units, and epoch information for the head-direction example. | Peyrache et al., *Nature Neuroscience* [[2]](#animal-head-direction-cells-ref-2). DANDI release [[3]](#animal-head-direction-cells-ref-3). | [Pinned collection](https://dandiarchive.org/dandiset/000056/0.261106.1949) · [Download Mouse32 NWB](https://api.dandiarchive.org/api/assets/fca18e96-673f-47c2-9db6-f924c9324cb3/download/) | [Mouse32 NWB](https://drive.google.com/file/d/1RFSuwOoYpyWbldKX7_KFKgBLPGDS8I8x/view), [Mouse28 NWB](https://drive.google.com/file/d/1tHzMOBuGc7WoO2ySVbGiK_S2QXym_1-E/view) |

## How to analyze directional tuning

Compute $\theta=\operatorname{atan2}(\Delta y,\Delta x)$ after putting both LEDs in the same coordinate frame. Wrap angles around the full circle. Estimate each bin’s firing rate with $N(\theta)/T(\theta)$. A circular weighted mean gives preferred angle, circular concentration measures selectivity, and angular width describes how broadly the cell responds. Compare held-out recording blocks and mask poorly sampled angles. For robot calibration use body yaw. Movement direction estimated from successive positions is a separate quantity and can differ during turns or when the robot reverses.

## What the authors found

Taube et al. found units with characteristic preferred directions in freely moving rats. Peyrache et al. found that the pairwise organization observed during waking persisted during sleep, consistent with internal dynamics in the head-direction system [[1]](#animal-head-direction-cells-ref-1) [[2]](#animal-head-direction-cells-ref-2). [Lab 8](../notebooks/head_direction_cells.ipynb) can be calibrated on waking angular tuning by matching the preferred direction, width and firing rate under the same angular exposure. The sleep result concerns the organization of a population and requires simultaneous spiking to test.

## References

(animal-head-direction-cells-ref-1)=
[1] J. S. Taube, R. U. Muller, and J. B. Ranck, Jr., “Head-direction cells recorded from the postsubiculum in freely moving rats. I. Description and quantitative analysis,” *J. Neurosci.*, vol. 10, no. 2, pp. 420–435, 1990, doi: [10.1523/JNEUROSCI.10-02-00420.1990](https://www.jneurosci.org/content/10/2/420).

(animal-head-direction-cells-ref-2)=
[2] A. Peyrache, M. M. Lacroix, P. C. Petersen, and G. Buzsáki, “Internally organized mechanisms of the head direction sense,” *Nat. Neurosci.*, vol. 18, pp. 569–575, 2015, doi: [10.1038/nn.3968](https://www.nature.com/articles/nn.3968).

(animal-head-direction-cells-ref-3)=
[3] A. Peyrache et al., “Internally-organized mechanisms of the head-direction sense,” DANDI Archive, Dandiset 000056, ver. 0.261106.1949. [Online]. Available: [NWB recordings](https://dandiarchive.org/dandiset/000056/0.261106.1949).
