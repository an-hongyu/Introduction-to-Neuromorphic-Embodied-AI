---
title: "10.3 Place Cells"
---

# 10.3 · Place Cells

## How the experiment was run

O’Keefe and Dostrovsky reported that individual hippocampal neurons fire preferentially at particular locations as rats move freely [[1]](#animal-place-cells-ref-1). An open field lets the rat pass through a location from different directions and visit other locations in the same arena. In a T-maze, repeated paths also let experimenters test whether firing at the same location changes with trial context. The MotivationalT data provide a CA1 example of that design [[2]](#animal-place-cells-ref-2) [[3]](#animal-place-cells-ref-3) [[4]](#animal-place-cells-ref-4).

### Two recordings of one CA1 place cell in a square

Grieves et al. recorded hippocampal CA1 activity while rats foraged in a square arena and while they explored a 3D climbing lattice. The [robot calibration](#place-calibration-lab) uses the same unit during two visits to the 120 × 120 cm floor arena. The first precedes the lattice recording and the second follows it. Use Arena 1 for fitting and Arena 2 to test whether the fitted place field predicts activity when the rat returns to the same environment [[5]](#animal-place-cells-ref-5) [[6]](#animal-place-cells-ref-6).

```{figure} ../assets/animal-navigation/grieves-place-setup.webp
:label: grieves-place-setup
:alt: The recording sequence includes square Arena 1, a climbing lattice, then square Arena 2. Both square arena layouts measure 120 by 120 centimeters.

Recording sequence for adult rat 852. The two floor recordings use the same square arena. The model replays those two recordings. [Original apparatus and experiment, Fig. 1](https://www.nature.com/articles/s41467-020-14611-7#Fig1).
```

## What the instruments produced

Infrared cameras tracked head-mounted LEDs. Tetrode recordings yielded the sorted spike times. The archive contains time-stamped position, spike times, and the arena outline. The example follows CA1 unit `t7_c2` in session `852_11082017`, classified as a place cell in both square trials. Each trial has an aligned 50 Hz path; displacement and origin are converted from the archive coordinates into centimeters using the stored outline. We use frames with finite positions inside that outline and align each included spike to the last tracking sample at or before its timestamp. This retains **1,850** and **1,887** spikes in Arenas 1 and 2, respectively [[5]](#animal-place-cells-ref-5) [[6]](#animal-place-cells-ref-6).

```{figure} ../assets/animal-navigation/grieves-ca1-place-fields.webp
:label: grieves-ca1-place-fields
:alt: Recorded rat paths and red spike locations above firing-rate maps for Arena 1 and Arena 2. Both maps show the strongest firing in the left interior near x 25 and y 65 centimeters.

Measured path, spike locations and firing-rate maps for the same CA1 place cell on two visits. The hottest 10 cm bin is centered at (25, 65) cm in both visits. This teaching unit was selected for its clear, repeatable field. Data from the UCL archive [[6]](#animal-place-cells-ref-6), CC0.
```

### Data sources and downloads

| Recording | Publication and archive | Download |
| --- | --- | --- |
| Rat 852, session `852_11082017`, CA1 `t7_c2`. Both square-arena paths and timestamped spikes with positions. | Grieves et al., *Nat. Commun.* [[5]](#animal-place-cells-ref-5) · UCL Research Data Repository [[6]](#animal-place-cells-ref-6). | [Teaching extract (ZIP)](/grieves-ca1-place-cell.zip) · [Original UCL archive](https://rdr.ucl.ac.uk/articles/dataset/Place-cell_representation_of_volumetric_space_in_rats/9926477) |
| MotivationalT rat R050, 2014-03-30. Position, sorted CA1 spikes and T-maze trial intervals. | Carey et al., *Nat. Neurosci.* [[4]](#animal-place-cells-ref-4) · DataLad [[2]](#animal-place-cells-ref-2). | [Original sessions](https://datasets.datalad.org/?dir=/labs/mvdm/MotivationalT) · [R050 ZIP in Drive](https://drive.google.com/file/d/1RPukqigwWB6IaAUKFkh4xthpLz7jnIbh/view) · [R042 ZIP in Drive](https://drive.google.com/file/d/1-oCZSjtTO6ypuAEFZ-hKvXoLNNjhmN2A/view) · [R044 ZIP in Drive](https://drive.google.com/file/d/1Exn0FZwylMNGzrFkFqFi66tZP4UDmABV/view) |

## How to analyze the field

Time in a region and firing in that region contribute separately to a place-field estimate. Count spikes and accumulate valid dwell time on a 10 × 10 cm grid. Smooth both grids independently with a Gaussian of 0.85 bins and divide the smoothed counts by the smoothed dwell time to get Hz. Mask bins with less than 1 s of unsmoothed dwell. Use the same rules and 0–12 Hz color scale for the recorded and simulated maps.

For the matched replay, report dwell-weighted map RMSE in Hz, the distance between the two peak-bin centers in cm, and the peak rates. A shared peak bin resolves agreement to the size of a bin. Comparing peak rates and the full maps reveals discrepancies that peak position alone misses.

(place-calibration-lab)=
## Reproduce the rat’s place field with a LiDAR robot

The replay puts a virtual robot on the recorded rat’s XY path. Two ideal LiDAR beams point toward the west and south walls in the known square, so their ranges provide the robot’s local x and y coordinates. A Gaussian bump centered at $(x_0,y_0)$ turns this estimated position into input current for a leaky integrate-and-fire (LIF) neuron.

$$
I(x,y)=140\,\text{pA} + G\exp\!\left[-\frac{(x-x_0)^2+(y-y_0)^2}{2\sigma^2}\right].
$$

The LIF neuron has a 50 ms membrane time constant, a −50 mV threshold, a −65 mV reset and a 2 ms refractory period. Fitting uses Arena 1 only. It compares the steady LIF rate at candidate bin centers with the measured bin rates, weighting each squared error by dwell time. The browser then integrates the LIF over time and places a dot at the robot’s pose for each simulated spike. The two icons follow the shared path in replay mode. Each red dot identifies its own animal or model spike.

[Open the place-cell experiment at full width](/place-calibration.html).

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/place-calibration.html
:label: place-calibration-interactive
:class: place-calibration-lab
:title: Compare the recorded CA1 place field with a LiDAR–LIF robot
:width: 100%
```

### Student experiment

1. **Fit Arena 1.** Choose **Fit on Arena 1**. The field center is (25, 65) cm, its Gaussian width is 14 cm, and its peak current gain is 42 pA. Move the center and check which direction the robot field shifts. Widen the Gaussian and check how the field spreads. Raise the gain to see how the peak and the active area change.
2. **Test Arena 2 without refitting.** Restore the Arena 1 fit, check **Lock parameters**, and change the recording. Compare the two peak locations, peak rates and map RMSE.
3. **Watch the field form.** Choose **Reset robot**, then **Play replay**. The measured rat plots remain visible while the robot builds its trajectory, spike dots and rate map. Scrub the timeline or slide it to the end for the whole-recording comparison.
4. **Drive through the field.** Choose **Navigate to a target** and click the robot’s square or enter a destination. Compare a route through the fitted center with a route that stays outside the field. The independently driven robot's map uses its own dwell times.

## What the experiment shows

| Recording | Rat peak rate | Robot peak rate with Arena 1 fit | Map RMSE | Peak-bin distance |
| --- | ---: | ---: | ---: | ---: |
| Arena 1 | 9.43 Hz | 8.22 Hz | 0.83 Hz | 0 cm |
| Arena 2 | 10.77 Hz | 8.80 Hz | 1.28 Hz | 0 cm |

The fitted robot recovers the location of the selected rat’s peak bin on the second arena visit and underestimates its peak rate. Arena 2 evaluates the same parameter set on a different path in the same environment. The result describes this teaching unit and the known-square sensor geometry. The actual cell’s firing includes variation around its spatial field. [Rebuild the replay data and figures](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_grieves_place_replay.py) · [Gaussian place-field notebook](../notebooks/place_cells.ipynb).

## T-maze extension

The MotivationalT example pairs overhead tracking and sorted CA1 spikes in archived trial intervals of rat `R050`, session `R050-2014-03-30`. On the narrow maze, use a graph coordinate along each arm. Keep left and right trial labels on the common stem and distinguish outbound and inbound passes. Those comparisons test trial-context effects at a common location [[2]](#animal-place-cells-ref-2) [[3]](#animal-place-cells-ref-3) [[4]](#animal-place-cells-ref-4).

```{figure} ../assets/animal-navigation/place-cells-setup.webp
:alt: Carey’s T-maze and parallel position-camera and dorsal CA1 tetrode streams for locating a spike on the track.

Recording arrangement for the MotivationalT example. Use the acquisition clock to align single-unit spikes and video positions. [Original experiment and task figure](https://www.nature.com/articles/s41593-019-0464-6#Fig1).
```

```{figure} ../assets/animal-navigation/place-rate-map.webp
:alt: Positions and spikes from one rat hippocampal unit alongside its occupancy-normalized T-maze rate map.

MotivationalT rat R050. The left panel overlays spikes on the path during archived trials. The right panel divides smoothed spike counts by smoothed dwell time on a 4 cm grid. [Figure generator](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_animal_calibration_figures.py).
```

## References

(animal-place-cells-ref-1)=
[1] J. O’Keefe and J. Dostrovsky, “The hippocampus as a spatial map. Preliminary evidence from unit activity in the freely-moving rat,” *Brain Res.*, vol. 34, no. 1, pp. 171–175, 1971, doi: [10.1016/0006-8993(71)90358-1](https://pubmed.ncbi.nlm.nih.gov/5124915/).

(animal-place-cells-ref-2)=
[2] M. A. A. van der Meer, “MotivationalT,” DataLad. [Online]. Available: [Dataset and files](https://datasets.datalad.org/?dir=/labs/mvdm/MotivationalT).

(animal-place-cells-ref-3)=
[3] E. R. Wood, P. A. Dudchenko, R. J. Robitsek, and H. Eichenbaum, “Hippocampal neurons encode information about different types of memory episodes occurring in the same location,” *Neuron*, vol. 27, no. 3, pp. 623–633, 2000, doi: [10.1016/S0896-6273(00)00071-4](https://pubmed.ncbi.nlm.nih.gov/11055443/).

(animal-place-cells-ref-4)=
[4] A. A. Carey, Y. Tanaka, and M. A. A. van der Meer, “Reward revaluation biases hippocampal replay content away from the preferred outcome,” *Nat. Neurosci.*, vol. 22, pp. 1450–1459, 2019, doi: [10.1038/s41593-019-0464-6](https://www.nature.com/articles/s41593-019-0464-6).

(animal-place-cells-ref-5)=
[5] R. M. Grieves, S. Jedidi-Ayoub, K. Mishchanchuk, A. Liu, S. Renaudineau, and K. J. Jeffery, “The place-cell representation of volumetric space in rats,” *Nat. Commun.*, vol. 11, Art. no. 789, 2020, doi: [10.1038/s41467-020-14611-7](https://www.nature.com/articles/s41467-020-14611-7).

(animal-place-cells-ref-6)=
[6] R. Grieves, S. Jedidi-Ayoub, K. Mishchanchuk, A. Liu, S. Renaudineau, and K. Jeffery, “Place-cell representation of volumetric space in rats,” UCL Research Data Repository, ver. 1, 2020, doi: [10.5522/04/9926477.v1](https://rdr.ucl.ac.uk/articles/dataset/Place-cell_representation_of_volumetric_space_in_rats/9926477).
