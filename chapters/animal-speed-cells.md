---
title: "10.7 Speed Cells"
---

# 10.7 · Speed Cells

## How the experiment was run

Kropff et al. recorded medial entorhinal activity in rats under three conditions. A bottomless moving frame set the running speed on a linear track. In the other conditions, rats moved freely on the same track or foraged in an open field. Varying speed experimentally gives stronger leverage to distinguish speed effects from a simple preference for particular locations or routes [[1]](#animal-speed-cells-ref-1).

## What the instruments produced

The dedicated Ye archive provides tracked positions and separately stored unit spike timestamps. The Drive subset has matching cleaned track and unit files from four animals [[2]](#animal-speed-cells-ref-2). The figure uses the smaller Sargolini NWB recording, which provides track and spikes with documented scale and timestamps [[3]](#animal-speed-cells-ref-3). Public tracking typically measures location. Linear speed is derived from change in calibrated position over time, and the smoothing window affects the estimate.

```{figure} ../assets/animal-navigation/speed-tuning.webp
:alt: Occupancy-normalized firing of an entorhinal unit by measured speed and the corresponding exposure in each speed bin.

Open-field example from the Sargolini recording. The position smoother uses a Gaussian with a standard deviation of about 0.10 s. Bins with less than 5 s of exposure are masked in the firing curve. This unit illustrates the analysis and has no speed-cell classification in this example.
```

## How to analyze speed tuning

Compute speed in physical units from consecutive positions, rejecting tracking jumps, missing samples, and turns or stops according to the declared analysis. Report the occupied speed range and the threshold for each bin. For each unit compare rate-versus-speed slope, goodness of fit and saturation. Compare models with and without speed on held-out runs, then test whether speed adds prediction after conditioning on position, head direction, acceleration or route. Sample reverse directions and low-speed periods so the model sees the range it will use on the robot.

## What the authors found

Kropff et al. described a population of MEC neurons whose firing rate increased approximately linearly with running speed and was relatively stable across contexts. The population result and the behavior of individual units should both guide model choice [[1]](#animal-speed-cells-ref-1). In [Lab 10](../notebooks/speed_cells.ipynb), calibrate gain and speed range by comparing a heading-balanced sample and the same occupancy rule across recorded and simulated activity.

## References

(animal-speed-cells-ref-1)=
[1] E. Kropff, J. E. Carmichael, M.-B. Moser, and E. I. Moser, “Speed cells in the medial entorhinal cortex,” *Nature*, vol. 523, pp. 419–424, 2015, doi: [10.1038/nature14622](https://www.nature.com/articles/nature14622).

(animal-speed-cells-ref-2)=
[2] J. Ye, “Speed cell data Ye et al. (2017),” NIRD Research Data Archive, 2018, doi: [10.11582/2018.00004](https://archive.sigma2.no/dataset/760051d3-2801-4bfa-8680-903ea8ebab8c).

(animal-speed-cells-ref-3)=
[3] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151. [Online]. Available: [NWB recordings](https://dandiarchive.org/dandiset/000582/0.251111.2151).
