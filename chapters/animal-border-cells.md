---
title: "10.6 Border Cells"
---

# 10.6 · Border Cells

## How the experiment was run

Solstad et al. recorded medial entorhinal units as rats explored enclosures. Changing the geometry and adding an interior boundary tested whether firing was tied to the edge of navigable space [[1]](#animal-border-cells-ref-1). Van Wijngaarden et al. used environmental manipulations and recordings in entorhinal and retrosplenial areas to compare fixed locations of walls in the world with their bearings relative to the animal [[2]](#animal-border-cells-ref-2).

```{figure} ../assets/animal-navigation/border-cells-setup.webp
:alt: Two square arena configurations showing the baseline condition and a partial internal wall parallel to an existing boundary during entorhinal recording.

Redrawn boundary manipulation based on Solstad et al. [[1]](#animal-border-cells-ref-1). Record the animal in the baseline enclosure and then introduce a partial wall. Define the wall geometry for each condition so each spike can be related to the correct boundary.
```

```{figure} ../assets/animal-navigation/border-coordinate-frames.webp
:alt: Same west wall and two opposite headings show how a fixed boundary can appear on the left or right of the animal.

Coordinate-frame schematic. Two headings visit equally near the same west wall. The allocentric wall identity stays the same while the egocentric bearing switches sides.
```

## What the instruments produced

The van Wijngaarden source archive documents the original boundary-coding analysis files and conditions [[3]](#animal-border-cells-ref-3). A smaller Hardcastle example supplies one MEC unit, XY tracking and per-bin spikes for a practice analysis. Estimate its tuning before assigning a border label [[4]](#animal-border-cells-ref-4). Kropff’s G-Node archive contains author-labeled border units with spike timestamps and a session sheet. The original archive stores paired Axona `.pos` tracking separately from the spike database, including the version in Drive [[5]](#animal-border-cells-ref-5).

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| Van Wijngaarden boundary-coding dataset. The authors’ `data_share.mat` and field descriptions. | Van Wijngaarden, Babl, and Ito, *eLife* [[2]](#animal-border-cells-ref-2). Dryad release [[3]](#animal-border-cells-ref-3). | [Dryad source files](https://datadryad.org/dataset/doi%3A10.5061/dryad.8cz8w9gnj) | Available from Dryad. |
| Giocomo lab MEC example, `data_for_cell77.mat`. One unit with position and binned spikes. | Hardcastle et al., *Neuron* [[4]](#animal-border-cells-ref-4). | [Download original MAT](https://raw.githubusercontent.com/GiocomoLab/ln-model-of-mec-neurons/643386b5e7bece1a7de6713b79cae2d375caea19/data_for_cell77.mat) | [MEC cell 77 MAT](https://drive.google.com/file/d/1pfswP9MUyEDPO3MpDW06JzT93Y0FZf3o/view) |
| G-Node theta and running dataset. Author-labeled border, grid, head-direction and speed units. | Kropff et al., *Neuron* [[6]](#animal-border-cells-ref-6). G-Node release [[5]](#animal-border-cells-ref-5). | [G-Node recordings, session keys and Axona tracking](https://gin.g-node.org/KISN/Theta_acceleration_data) | [Spikes part 1](https://drive.google.com/file/d/1z9ovOBQkdC0DBwryHrsTPRjwM2QUgEBN/view), [Spikes part 2](https://drive.google.com/file/d/1ZGhZw9g0uEX_xr7pbA18lWsmXKDxfb0k/view), [Spikes part 3](https://drive.google.com/file/d/1Ny4Z_ZNgvsGHs-TTKeLasVmQgzK3aLtj/view), [Open-field part 1](https://drive.google.com/file/d/1w3sAqG3ADy15bv1e1gEsAUd7_T-r3yiZ/view), [Open-field part 2](https://drive.google.com/file/d/1n6qWvk_G0YYwQESkzNn2uqZpJAx32yrl/view). [Session sheet](https://docs.google.com/spreadsheets/d/1CavaSM-ZNpBKC1GYwZzXASjB1BMwm5_5/edit). Use the reconstruction commands in the [Drive folder README](https://drive.google.com/drive/folders/1Pro96880vMVayrONI5wJmVzOmTB9wVWe). |

## How to analyze boundary tuning

1. Calibrate arena geometry from the recording and define the actual wall segments. Calculate the nearest distance to each wall and the bearing from the animal’s heading to the nearest point on that wall.
2. Estimate occupancy-normalized firing across wall identity and distance, then across relative bearing and distance. Compare held-out prediction and include position, speed and heading controls. A border score uses how extensively the firing field touches a wall and how far the firing distribution lies from walls. It requires a declared field threshold and a reference null.
3. Validate on headings held out from fitting and on trials with a new barrier. In the robot lab, record the true wall geometry as well as the LiDAR ranges. Forward range depends on heading as well as wall distance.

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
