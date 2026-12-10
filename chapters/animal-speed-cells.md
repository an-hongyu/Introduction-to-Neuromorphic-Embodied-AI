---
title: "10.7 Speed Cells"
---

# 10.7 · Speed Cells

## How the experiment was run

Kropff et al. recorded medial entorhinal activity in rats under three conditions. A bottomless moving frame set the running speed on a linear track. In the other conditions, rats moved freely on the same track or foraged in an open field. Varying speed experimentally gives stronger leverage to distinguish speed effects from a simple preference for particular locations or routes [[1]](#animal-speed-cells-ref-1).

```{figure} ../assets/animal-navigation/speed-cells-setup.webp
:alt: Rat with a position marker runs on a stationary track inside an open-bottom car moving at a controlled speed, while tracking and medial entorhinal spikes are recorded.

Bottomless-car condition redrawn from Kropff et al. [[1]](#animal-speed-cells-ref-1). The moving frame regulates the rat’s running speed as it runs on the stationary track. Compare imposed speeds with free runs on the same track and with open-field foraging. [Original Methods and figures](https://www.nature.com/articles/nature14622).
```

## What the instruments produced

The dedicated Ye archive provides tracked positions and separately stored unit spike timestamps. The Drive subset has matching cleaned track and unit files from four animals [[2]](#animal-speed-cells-ref-2). The figure uses the smaller Sargolini NWB recording, which provides track and spikes with documented scale and timestamps [[3]](#animal-speed-cells-ref-3). Public tracking typically measures location. Linear speed is derived from change in calibrated position over time, and the smoothing window affects the estimate.

```{figure} ../assets/animal-navigation/speed-tuning.webp
:alt: Occupancy-normalized firing of an entorhinal unit by measured speed and the corresponding exposure in each speed bin.

Open-field example from the Sargolini recording. The position smoother uses a Gaussian with a standard deviation of about 0.10 s. Bins with less than 5 s of exposure are masked in the firing curve. This unit illustrates the analysis and has no speed-cell classification in this example.
```

### Data sources and downloads

| Dataset and contents | Associated publication | Original download | Google Drive copy |
| --- | --- | --- | --- |
| NIRD speed-cell release. Cleaned positions and matching MATLAB unit files. | Ye et al., *Proceedings of the National Academy of Sciences* [[4]](#animal-speed-cells-ref-4). NIRD release [[2]](#animal-speed-cells-ref-2). | [NIRD source files](https://archive.sigma2.no/dataset/760051d3-2801-4bfa-8680-903ea8ebab8c) | [Ye four-session ZIP](https://drive.google.com/file/d/1TjMceB7zj1xQzTFbOrMuvl4eqJ-5uCn7/view) |
| DANDI 000582. The page’s example curve is from session 10073-17010302. | Sargolini et al., *Science* [[5]](#animal-speed-cells-ref-5). DANDI release [[3]](#animal-speed-cells-ref-3). | [Pinned collection](https://dandiarchive.org/dandiset/000582/0.251111.2151) · [Download example NWB](https://api.dandiarchive.org/api/assets/2b9e441b-56bc-4be2-893e-0e02d22d239d/download/) | [10073 NWB](https://drive.google.com/file/d/1cNnxIYZyCzoTQa6xINcbtwOesALyQnuQ/view), [10697 NWB](https://drive.google.com/file/d/1_y1cpcQ1rbqkoxUZwi2ZHvBJ0Np_LFbP/view), [10704 NWB](https://drive.google.com/file/d/1hVLfTPAy6tZZn3foCGpFV8Kod3t3dnM1/view) |

## How to analyze speed tuning

Compute speed in physical units from consecutive positions, rejecting tracking jumps, missing samples, and turns or stops according to the declared analysis. Report the occupied speed range and the threshold for each bin. For each unit compare rate-versus-speed slope, goodness of fit and saturation. Compare models with and without speed on held-out runs, then test whether speed adds prediction after conditioning on position, head direction, acceleration or route. Sample reverse directions and low-speed periods so the model sees the range it will use on the robot.

(speed-calibration-lab)=
## Interactive experiment · Match the rat's speed tuning

Drive the [Chapter 2 leaky integrate-and-fire neuron](03-computational-neuron-models.md) with a speed-dependent current $I(v)=I_0+kv$, with $v$ in m/s. The membrane follows $\tau_m\dot V=V_{\mathrm{rest}}-V+RI(v)$. A threshold crossing produces a spike, resets the voltage to $-65$ mV, and holds it there for 2 ms. The resistance is fixed at $100$ MΩ. For each speed-bin center, the model curve uses the steady-state firing rate from the interspike interval at that constant current. The lower plot shows the simulated voltage and individual spikes at the selected test speed.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/speed-calibration.html
:label: speed-calibration-interactive
:class: speed-calibration-lab
:title: Compare a speed-driven LIF neuron with measured rat firing rates
:width: 100%
```

[Open the experiment at full width](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/speed-calibration.html).

1. **Find the threshold for firing.** Set the test speed to zero. Raise the bias current until the membrane crosses threshold. Check what happens to the rate near zero speed.
2. **Tune the speed input.** Adjust the speed current gain to match the measured points at higher speeds, or select **Fit bias and gain**. This searches for low occupancy-weighted error using the calibration block and the selected membrane settings.
3. **Test the membrane parameters.** Change the time constant or threshold at a fixed test speed. Watch the interval between spikes change. Then fit the bias and gain again and compare validation errors. Several combinations can give similar tuning curves. The fit estimates parameters of this teaching model from firing rates.

The experiment uses MEC unit 0 from Sargolini session `10073-17010302` [[3]](#animal-speed-cells-ref-3). The first 60% of tracking samples supplies the calibration block and the remaining 40% supplies validation. Positions within each block are smoothed independently with a Gaussian of approximately 0.10 s standard deviation. Within each 5 cm/s bin, firing rate is the recorded spike count divided by the tracked time. Both error scores use bins with at least 5 s in each block and weight the squared errors by that block's tracked time. This is a within-session calibration of an example MEC unit. [Data extraction code](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_speed_calibration_data.py).

## What the authors found

Kropff et al. described a population of MEC neurons whose firing rate increased approximately linearly with running speed and was relatively stable across contexts. The population result and the behavior of individual units should both guide model choice [[1]](#animal-speed-cells-ref-1). In [Lab 10](../notebooks/speed_cells.ipynb), calibrate gain and speed range by comparing a heading-balanced sample and the same occupancy rule across recorded and simulated activity.

## References

(animal-speed-cells-ref-1)=
[1] E. Kropff, J. E. Carmichael, M.-B. Moser, and E. I. Moser, “Speed cells in the medial entorhinal cortex,” *Nature*, vol. 523, pp. 419–424, 2015, doi: [10.1038/nature14622](https://www.nature.com/articles/nature14622).

(animal-speed-cells-ref-2)=
[2] J. Ye, “Speed cell data Ye et al. (2017),” NIRD Research Data Archive, 2018, doi: [10.11582/2018.00004](https://archive.sigma2.no/dataset/760051d3-2801-4bfa-8680-903ea8ebab8c).

(animal-speed-cells-ref-3)=
[3] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151. [Online]. Available: [NWB recordings](https://dandiarchive.org/dandiset/000582/0.251111.2151).

(animal-speed-cells-ref-4)=
[4] J. Ye, M. P. Witter, M.-B. Moser, and E. I. Moser, “Entorhinal fast-spiking speed cells project to the hippocampus,” *Proc. Natl. Acad. Sci. U.S.A.*, vol. 115, no. 7, pp. E1627–E1636, 2018, doi: [10.1073/pnas.1720855115](https://www.pnas.org/doi/10.1073/pnas.1720855115).

(animal-speed-cells-ref-5)=
[5] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” *Science*, vol. 312, no. 5774, pp. 758–762, 2006, doi: [10.1126/science.1125572](https://www.science.org/doi/10.1126/science.1125572).
