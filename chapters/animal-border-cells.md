---
title: "10.6 Border Cells"
---

# 10.6 · Border Cells

## How the experiment was run

Solstad et al. tested whether a medial entorhinal cortex (MEC) cell followed the geometry of navigable space. In Fig. 2B, inserting a wall parallel to the original field gave cell 205 of rat 12018 a second field on one side of the new wall. The outer-wall field persisted. Fig. 2 also shows enclosure stretching, wall removal with a drop at the edge, and recordings in another room [[1]](#animal-border-cells-ref-1). [View the original Fig. 2](https://www.researchgate.net/figure/Border-cells-express-proximity-to-boundaries-in-a-number-of-environmental-configurations_fig1_23676906) · [Supplementary methods and figures](https://www.science.org/doi/suppl/10.1126/science.1166466/suppl_file/solstad.som.pdf).

### The three trials used in the robot lab

The [rat–robot replay](#border-bjerknes-robot-lab) uses Bjerknes adult rat 17051, MEC unit `t6c1`. The archive pairs the cell's extracellular spike times with 50 Hz position tracking. In trial 1, the rat explored a 70 × 70 cm square. Trial 2 added a vertical barrier parallel to the preferred right wall. Trial 3 returned to the square. In the lab, fit the LIF neuron on trial 1, then reuse the same settings to test transfer to the new barrier and repeatability in the final square. [Recording, rate maps, and data sources](#border-bjerknes-recordings).

```{figure} ../assets/animal-navigation/border-bjerknes-setup.webp
:label: border-bjerknes-setup
:alt: Three 70 cm square arenas for unit t6c1. Trials 1 and 3 have a highlighted right wall. Trial 2 has the same right wall and an internal barrier running north from the south wall near the center.

The three arena layouts used in the replay. The model places the barrier at about x = 35 cm, extending 36 cm from the south wall. This placement is estimated from the gap in trial 2's tracked positions. The right wall and left face of the barrier can both be detected by rays pointing east.
```

### From a body-relative LiDAR scan to an arena-fixed wall

Van Wijngaarden et al. used recordings and environmental manipulations to examine the relationship between arena-fixed (*allocentric*) boundary coding in MEC and body-relative (*egocentric*) boundary coding in retrosplenial cortex [[2]](#animal-border-cells-ref-2). In the robot replay, each LiDAR beam starts with a body-relative angle. The simulator adds the robot heading to express that angle in arena coordinates. Returns within 45° of east can supply a wall-normal distance to the LIF neuron. In trial 2, students can compare the right-wall-only response with the response that also accepts the aligned barrier face.

```{figure} ../assets/animal-navigation/border-bjerknes-lidar-frames.webp
:label: border-bjerknes-lidar-frames
:alt: At the same position, a north-facing robot detects the east wall on its right and a south-facing robot detects it on its left. The eastward sector stays fixed in arena coordinates.

The same point and east wall under two robot headings. The wall is on the robot's right when it faces north and on its left when it faces south. The shaded sector shows the fixed angle range used to select eastward LiDAR returns.
```

## What the instruments produced

The van Wijngaarden source archive documents the original boundary-coding analysis files and conditions [[3]](#animal-border-cells-ref-3). A smaller Hardcastle example supplies one MEC unit, XY tracking and per-bin spikes for a practice analysis. Estimate its tuning before assigning a border label [[4]](#animal-border-cells-ref-4). Kropff’s G-Node archive contains author-labeled border units with spike timestamps and a session sheet. The original archive stores paired Axona `.pos` tracking separately from the spike database, including the version in Drive [[5]](#animal-border-cells-ref-5).

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| Van Wijngaarden boundary-coding dataset. The authors’ `data_share.mat` and field descriptions. | Van Wijngaarden, Babl, and Ito, *eLife* [[2]](#animal-border-cells-ref-2). Dryad release [[3]](#animal-border-cells-ref-3). | [Dryad source files](https://datadryad.org/dataset/doi%3A10.5061/dryad.8cz8w9gnj) | Available from Dryad. |
| Giocomo lab MEC example, `data_for_cell77.mat`. One unit with position and binned spikes. | Hardcastle et al., *Neuron* [[4]](#animal-border-cells-ref-4). | [Download original MAT](https://raw.githubusercontent.com/GiocomoLab/ln-model-of-mec-neurons/643386b5e7bece1a7de6713b79cae2d375caea19/data_for_cell77.mat) | [MEC cell 77 MAT](https://drive.google.com/file/d/1pfswP9MUyEDPO3MpDW06JzT93Y0FZf3o/view) |
| G-Node theta and running dataset. Author-labeled border, grid, head-direction and speed units. | Kropff et al., *Neuron* [[6]](#animal-border-cells-ref-6). G-Node release [[5]](#animal-border-cells-ref-5). | [G-Node recordings, session keys and Axona tracking](https://gin.g-node.org/KISN/Theta_acceleration_data) | [Spikes part 1](https://drive.google.com/file/d/1z9ovOBQkdC0DBwryHrsTPRjwM2QUgEBN/view), [Spikes part 2](https://drive.google.com/file/d/1ZGhZw9g0uEX_xr7pbA18lWsmXKDxfb0k/view), [Spikes part 3](https://drive.google.com/file/d/1Ny4Z_ZNgvsGHs-TTKeLasVmQgzK3aLtj/view), [Open-field part 1](https://drive.google.com/file/d/1w3sAqG3ADy15bv1e1gEsAUd7_T-r3yiZ/view), [Open-field part 2](https://drive.google.com/file/d/1n6qWvk_G0YYwQESkzNn2uqZpJAx32yrl/view). [Session sheet](https://docs.google.com/spreadsheets/d/1CavaSM-ZNpBKC1GYwZzXASjB1BMwm5_5/edit). Use the reconstruction commands in the [Drive folder README](https://drive.google.com/drive/folders/1Pro96880vMVayrONI5wJmVzOmTB9wVWe). |
| Sargolini open-field recording `11207-10070501`. Rat tracking and spike times for MEC unit 0 (`t7c1`), used for the wall-band comparison. | Sargolini et al., *Science* [[7]](#animal-border-cells-ref-7). DANDI release [[8]](#animal-border-cells-ref-8). | [Download 11207 NWB](https://api.dandiarchive.org/api/assets/dd4d7251-115a-4b67-aa6f-9dd376f3efd9/download/) | Available from DANDI. |
| Sargolini open-field recording `10073-17010302`. Rat tracking and spike times for MEC unit 6 (`t3c4`), used in the two-field extension. | Sargolini et al., *Science* [[7]](#animal-border-cells-ref-7). DANDI release [[8]](#animal-border-cells-ref-8). | [Download 10073 NWB](https://api.dandiarchive.org/api/assets/2b9e441b-56bc-4be2-893e-0e02d22d239d/download/) | [10073 NWB](https://drive.google.com/file/d/1cNnxIYZyCzoTQa6xINcbtwOesALyQnuQ/view) |
| Bjerknes adult-rat MEC recordings. The two-cell teaching extract includes 50 Hz XY and head direction, spike times and rate maps for two square baselines and a barrier trial per cell. | Bjerknes et al., *Neuron* [[9]](#animal-border-cells-ref-9), reanalyzed by Muessig et al. in *Nat. Commun.* [[10]](#animal-border-cells-ref-10). UCL data [[11]](#animal-border-cells-ref-11). | [UCL data archive](https://rdr.ucl.ac.uk/articles/dataset/Subiculum_neuron_data_from_adult_and_developing_rats/24864732) · [Download teaching extract (ZIP)](/rat-border-cell-bjerknes-data.zip) | Available from UCL and this textbook. |

## How to analyze boundary tuning

1. Calibrate arena geometry from the recording and define the actual wall segments. Calculate the nearest distance to each wall and the bearing from the animal’s heading to the nearest point on that wall.
2. Estimate occupancy-normalized firing across wall identity and distance, then across relative bearing and distance. Compare held-out prediction and include position, speed and heading controls. A border score uses how extensively the firing field touches a wall and how far the firing distribution lies from walls. It requires a declared field threshold and a reference null.
3. Validate on headings held out from fitting and on trials with a new barrier. In the robot lab, record the true wall geometry as well as the LiDAR ranges. Forward range depends on heading as well as wall distance.

(border-calibration-lab)=
## Reproduce the rat’s firing map with a LiDAR robot

(border-bjerknes-recordings)=
### A recorded border cell before and after wall insertion

Bjerknes et al. recorded medial entorhinal cortex (MEC) cells in exploring rats [[9]](#animal-border-cells-ref-9). This example follows unit `t6c1` from adult rat 17051 (`r17051_Adult_03`) through three trials in a 70 × 70 cm enclosure [[10]](#animal-border-cells-ref-10) [[11]](#animal-border-cells-ref-11). In the two square trials, the same right-wall strip contains **195 of 330 spikes with valid tracked positions (59.1%)** and **6.6% of valid tracking time**. The recorded border scores are **0.649** and **0.704** for the first and final trials. Both trials pass the study's age-matched shuffled thresholds for border score and spatial information.

```{figure} ../assets/animal-navigation/border-bjerknes-trials.png
:label: border-bjerknes-trials
:alt: Recorded trajectory and spike locations above firing-rate maps on a shared scale. The first and third trials show a narrow firing strip at the right wall. The middle trial adds a second field near the inserted wall.

Three trials of the same adult-rat MEC unit. The gray path and red events above each map show tracking and spike locations. The lower maps replot the UCL archive's firing rates on one color scale. The right-wall band is present in both baselines, and an additional field appears near the inserted barrier in the middle trial. Data from Wills et al. [[11]](#animal-border-cells-ref-11), CC BY 4.0.
```

[Download the tracks, spike times and rate maps (ZIP)](/rat-border-cell-bjerknes-data.zip) · [Open the full UCL archive](https://rdr.ucl.ac.uk/articles/dataset/Subiculum_neuron_data_from_adult_and_developing_rats/24864732). The ZIP also includes adult rat 17667, unit `t5c2`, as a second example with a left-wall field.

(border-bjerknes-robot-lab)=
### Interactive Bjerknes robot lab

Replay the three recordings of unit `t6c1` side by side with a virtual robot. Both use the same 50 Hz XY samples. The robot points along the direction of motion. Its 36-ray LiDAR scans the full arena. Returns within 45° of east contribute the wall-normal distance to the right wall and, when enabled, to the aligned face of the inserted barrier. The [arena schematic](#border-bjerknes-setup) shows the approximate barrier geometry used by the simulator.

[Open the three-trial robot lab at full width](/border-bjerknes-interactive.html).

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/border-bjerknes-interactive.html
:label: border-bjerknes-robot-interactive
:class: border-bjerknes-lab
:title: Compare the rat and LiDAR robot in the three Bjerknes border-cell trials
:width: 100%
```

1. **Fit on trial 1.** Play or scrub the recording to inspect the trajectory, LiDAR returns and spike locations. Use **Reset robot** to clear the simulated trajectory, spikes and rate map while keeping the recorded rat plots visible. Press **Play replay** to accumulate the robot plots again. Fit the distance width and current gain, or adjust them and the LIF membrane time constant manually. The fit uses only the first square trial, then **Lock LIF parameters** holds the values across trials.
2. **Check repeatability on trial 3.** With the same parameters, compare the right-wall rates, the two heatmaps, and the occupancy-weighted map RMSE. The lab recomputes both maps from spike counts and valid dwell time in 5 cm bins. The published comparison above uses the archive's 2.5 cm rate maps.
3. **Test transfer on trial 2.** Compare **Right wall + aligned barrier face** with **Right outer wall only**. Look at the left-of-barrier firing rate as well as whole-map RMSE. With the baseline fit, including the barrier produces a second field, but its local rate is 1.96 Hz versus 0.60 Hz in the recording. The outer-wall-only model misses the field and has lower overall RMSE in this trial. The local and whole-map measures capture different features of the response.
4. **Send the robot to a target.** Switch to **Navigate to a target** and click the robot arena, or enter x and y. Try passing around the barrier tip and then approaching each side. The robot uses its own path and dwell times for this map. Return to **Follow recorded rat path** to compare map error under matched tracking.

A Gaussian of the LiDAR-measured wall-normal distance supplies current to the same LIF integrator used in the [Chapter 7 LiDAR encoder](08-lidar-encoding.md). Here the preferred normal distance is zero, the fixed baseline current is 145 pA, and the cell resets to −65 mV with a 2 ms refractory period. The fit scans width and gain at a fixed 240 ms membrane time constant. The rat map always shows the whole trial. After a reset the robot map shows the elapsed replay. Whole-trial comparison metrics return at the end. The rat and robot icons show their positions at the current time. The arrow on the robot shows its heading. Bright red dots mark spikes from the last second. [Replay data generator](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_bjerknes_replay.py).

### Interactive replay with the Sargolini wall-band recording

The embedded simulator below uses a 10-minute recording from a Long–Evans rat in a 100 × 100 cm square, session `11207-10070501`, MEC layer V unit 0 (`t7c1`) [[7]](#animal-border-cells-ref-7) [[8]](#animal-border-cells-ref-8). The rat spent **7.8%** of the tracked time within 10 cm of the preferred wall, where **44.7%** of its spikes occurred. Use this recording to inspect the matched rat and virtual robot replay and practice tuning the model before trying the Bjerknes barrier test.

```{figure} ../assets/animal-navigation/border-wall-band-comparison.webp
:label: border-firing-comparison
:alt: Recorded rat and simulated LiDAR-LIF robot side by side. Both show a band of high firing along the lower wall and low firing across most of the interior. Gray tracks and red spike locations appear above the common-scale rate maps. Held-out RMSE is 2.48 Hz for the fitted wall band.

The right wall in the original recording is rotated to the bottom in both panels. Gray lines mark the same tracked path and red dots mark measured or simulated spikes. Both rate maps use 10 × 10 cm tiles and one color scale. The error table gives occupancy-weighted RMSE on the calibration and held-out intervals. [Figure rendering code](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/render_border_firing_comparison.py).
```

### Matched arena, recording and analysis

| | Rat recording | Robot experiment |
| --- | --- | --- |
| Arena | 100 × 100 cm square. The plotted walls are at ±50 cm on both axes in the tracking coordinate system. | Same square, wall coordinates and scale. |
| Motion | Free exploration, with LED positions sampled at 50 Hz. | **Follow recorded rat track** replays the same positions on the 20 ms recording clock. The virtual robot points along the trajectory tangent. **Autonomous exploration** lets it choose its own targets for the same duration. |
| Signals | Tracked XY position and extracellular spike timestamps. | 36 simulated body-relative LiDAR rays and LIF threshold crossings. The LIF receives current from reconstructed LiDAR distances. |
| Output | Track with spike locations and occupancy-normalized firing map. | The same two plots with the same axes, 10 cm tile size, 1 s minimum dwell, and 0 to 16 Hz color scale. |

The [Chapter 7 LiDAR encoder](08-lidar-encoding.md) transforms the scan returns using the virtual robot pose. The distance to the south wall is $d$. The east-wall distance gives the along-wall coordinate $x$. A field centered at distance $d_0$ provides the wall-normal Gaussian drive $A_d=\exp[-(d-d_0)^2/(2\sigma_d^2)]$. With along-wall preference enabled, multiply it by $\exp[-(x-x_0)^2/(2\sigma_x^2)]$. A second optional field uses its own center and relative gain. The summed drive modulates the LIF input current $I=I_0+G A$. During a run, membrane voltage carries forward between samples, resets to $-65$ mV on each spike, and stays there for 2 ms. The plotted spikes come from those threshold crossings.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/border-calibration.html?recording=wall
:label: border-calibration-interactive
:class: border-calibration-lab
:title: Compare recorded rat and simulated robot firing maps in a matched arena
:width: 100%
```

[Open the wall-band experiment at full width](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/border-calibration.html?recording=wall).

### Student experiment

1. **Hold the track fixed.** Use **Follow recorded rat track** and **Calibration · first 60%**. Use **Play robot** or scrub the recording to follow the rat position and robot scan. Compare where the spike dots and high-rate tiles appear. Both paths give identical occupancy in this mode.
2. **Fit the wall band.** Use **Load fitted wall band**, then change the width, preferred wall distance, bias, gain, time constant or threshold one at a time. Compare the thickness and intensity of the lower strip in both maps and watch how much firing spills into the interior.
3. **Check the held-out map.** Lock the parameters and switch to **Held out · last 40%**. A lower occupancy-weighted map RMSE means the robot’s tile rates are closer to the rat’s. Rate patterns can shift between the two blocks, and biological spike timing varies from pass to pass.
4. **Change the route.** Keep the neuron settings and switch to **Autonomous exploration**. Compare which tiles the robot visits and where its spikes occur. The square and session duration are shared. Different dwell times and headings make this a transfer demonstration. The matched-track error is reported in the replay mode.

The fitted robot reproduces the continuous band and the low interior rates. Its band is more uniform along the wall than the recorded one. Held-out map RMSE is **2.48 Hz** with the fitted 16 cm Gaussian width and **2.56 Hz** with the 30 cm width baseline. The widths describe the input current profile.

The distance-only baseline pools firing along the wall into 10 cm distance bins. A bin requires 5 s of tracking per block. **Fit bias and gain** operates on that 1D baseline. Its **Run robot** and **Step** buttons run a separate feedback exercise for following the four walls. [Raw NWB download](https://api.dandiarchive.org/api/assets/dd4d7251-115a-4b67-aa6f-9dd376f3efd9/download/) · [Data extraction code](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_border_calibration_data.py).

**Two-field extension.** The earlier session shows both a wall-side hotspot and a stronger interior field. Try fitting it after you calibrate the single-wall band. [Two-field comparison figure](../assets/animal-navigation/border-firing-comparison.webp) · [Two-field interactive exercise](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/border-calibration.html).

## What the authors found

Solstad et al. found entorhinal cells that fired near geometric boundaries and could form an additional field at an inserted wall. Van Wijngaarden et al. found that many retrosplenial boundary responses were better described relative to the animal, while medial entorhinal responses in their comparison were more aligned with the world frame [[1]](#animal-border-cells-ref-1) [[2]](#animal-border-cells-ref-2). Use [Lab 9](../notebooks/border_cells.ipynb) to test whether a simulated response agrees across headings and whether it generalizes to the manipulated wall.

## References

(animal-border-cells-ref-1)=
[1] T. Solstad, C. N. Boccara, E. Kropff, M.-B. Moser, and E. I. Moser, “Representation of geometric borders in the entorhinal cortex,” *Science*, vol. 322, no. 5909, pp. 1865–1868, 2008, doi: [10.1126/science.1166466](https://www.science.org/doi/10.1126/science.1166466).

(animal-border-cells-ref-2)=
[2] J. B. G. van Wijngaarden, S. S. Babl, and H. T. Ito, “Entorhinal-retrosplenial circuits for allocentric-egocentric transformation of boundary coding,” *eLife*, vol. 9, Art. no. e59816, 2020, doi: [10.7554/eLife.59816](https://elifesciences.org/articles/59816).

(animal-border-cells-ref-3)=
[3] J. van Wijngaarden, S. Babl, and H. Ito, “Entorhinal-retrosplenial circuits for allocentric-egocentric transformation of boundary coding,” Dryad, 2020, doi: [10.5061/dryad.8cz8w9gnj](https://datadryad.org/dataset/doi%3A10.5061/dryad.8cz8w9gnj).

(animal-border-cells-ref-4)=
[4] K. Hardcastle, N. Maheswaranathan, S. Ganguli, and L. M. Giocomo, “A multiplexed, heterogeneous, and adaptive code for navigation in medial entorhinal cortex,” *Neuron*, vol. 94, no. 2, pp. 375–387.e7, 2017, doi: [10.1016/j.neuron.2017.03.025](https://pubmed.ncbi.nlm.nih.gov/28392071/). [Online]. Available: [MEC unit example](https://github.com/GiocomoLab/ln-model-of-mec-neurons/blob/643386b5e7bece1a7de6713b79cae2d375caea19/data_for_cell77.mat).

(animal-border-cells-ref-5)=
[5] E. Kropff, J. E. Carmichael, E. I. Moser, and M.-B. Moser, “Dataset: Frequency of theta rhythm is controlled by acceleration but not speed in running rats,” G-Node, 2021, doi: [10.12751/g-node.c84f73](https://doi.gin.g-node.org/10.12751/g-node.c84f73/). [Online]. Available: [Classified unit timestamps, session sheet and Axona archives](https://gin.g-node.org/KISN/Theta_acceleration_data).

(animal-border-cells-ref-6)=
[6] E. Kropff, J. E. Carmichael, E. I. Moser, and M.-B. Moser, “Frequency of theta rhythm is controlled by acceleration, but not speed, in running rats,” *Neuron*, vol. 109, no. 6, pp. 1029–1039.e8, 2021, doi: [10.1016/j.neuron.2021.01.017](https://pubmed.ncbi.nlm.nih.gov/33567253/).

(animal-border-cells-ref-7)=
[7] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” *Science*, vol. 312, no. 5774, pp. 758–762, 2006, doi: [10.1126/science.1125572](https://www.science.org/doi/10.1126/science.1125572).

(animal-border-cells-ref-8)=
[8] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151, 2025, doi: [10.48324/dandi.000582/0.251111.2151](https://dandiarchive.org/dandiset/000582/0.251111.2151).

(animal-border-cells-ref-9)=
[9] T. L. Bjerknes, E. I. Moser, and M.-B. Moser, “Representation of geometric borders in the developing rat,” *Neuron*, vol. 82, no. 1, pp. 71–78, 2014, doi: [10.1016/j.neuron.2014.02.014](https://pubmed.ncbi.nlm.nih.gov/24613417/).

(animal-border-cells-ref-10)=
[10] L. Muessig et al., “Environment geometry alters subiculum boundary vector cell receptive fields in adulthood and early development,” *Nat. Commun.*, vol. 15, Art. no. 982, 2024, doi: [10.1038/s41467-024-45098-1](https://www.nature.com/articles/s41467-024-45098-1).

(animal-border-cells-ref-11)=
[11] T. Wills et al., “Subiculum neuron data from adult and developing rats,” UCL Research Data Repository, 2023, doi: [10.5522/04/24864732](https://rdr.ucl.ac.uk/articles/dataset/Subiculum_neuron_data_from_adult_and_developing_rats/24864732).
