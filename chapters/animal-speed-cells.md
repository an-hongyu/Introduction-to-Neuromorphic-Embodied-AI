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

### Research video and recorded-data replay

[Watch the CONICET Dialoga video about Emilio Kropff’s research](https://www.youtube.com/watch?v=E0ct5PDJjuk), linked by his institution, Instituto Leloir [[6]](#animal-speed-cells-ref-6). This Spanish-language research introduction provides background on speed cells. It is not the synchronized camera recording for the neural data used below.

The [side-by-side experiment](#speed-calibration-lab) reconstructs movement from recorded position samples. Its rat icon follows an actual tracked path, and its rat spike ticks come from the recorded unit. The robot follows the same path and drives an independent LIF neuron with the same derived speed. This is a **recorded-data animation**, not original camera footage. For speed tuning, the useful comparison is firing versus running speed and time; a spatial hotspot alone does not establish a speed cell.

## How to analyze speed tuning

Compute speed in physical units from consecutive positions, rejecting tracking jumps, missing samples, and turns or stops according to the declared analysis. Report the occupied speed range and the threshold for each bin. For each unit compare rate-versus-speed slope, goodness of fit and saturation. Compare models with and without speed on held-out runs, then test whether speed adds prediction after conditioning on position, head direction, acceleration or route. Sample reverse directions and low-speed periods so the model sees the range it will use on the robot.

(speed-calibration-lab)=
## Interactive experiment · Rat and robot side by side

Like the [place-cell](animal-place-cells.md#place-calibration-lab) and [grid-cell](animal-grid-cells.md#grid-calibration-lab) comparisons, the two panels share a trajectory, spatial scale, and replay clock. The left panel displays the recorded rat and its measured spike locations. The right panel displays a virtual robot and independently generated model spikes. **Play**, **Pause**, **Reset replay**, and the time slider control both panels together. The common speed trace, two spike rasters, and trailing firing-rate traces show how neural activity changes as the rat speeds up and slows down.

Drive the [Chapter 2 leaky integrate-and-fire neuron](03-computational-neuron-models.md) with a speed-dependent current $I(v)=I_0+kv$, with $v$ in m/s. The membrane follows $\tau_m\dot V=V_{\mathrm{rest}}-V+RI(v)$. A threshold crossing produces a spike, resets the voltage to $-65$ mV, and holds it there for 2 ms. The resistance is fixed at $100$ MΩ. During replay, the model carries its membrane voltage and refractory state between tracking intervals and integrates the changing speed input. Recorded rat spikes never determine when the model fires.

This robot is a controlled playback model: its speed input is the calibrated speed derived from the rat track, treated as ideal odometry. It does not estimate speed from simulated LiDAR or learn to navigate. Shared input lets the comparison focus on the neural encoder. The speed preprocessing uses offline Gaussian smoothing, so the replay does not demonstrate causal speed estimation on a physical robot.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/speed-calibration.html
:label: speed-calibration-interactive
:class: speed-calibration-lab
:title: Replay recorded rat movement and spikes beside a speed-driven LIF robot
:width: 100%
```

[Open the experiment at full width](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/speed-calibration.html).

1. **Replay a speed change.** Start with Block A and play the two panels. Scrub to a pause, a slow run, and a fast run. Compare the common speed trace with the recorded and simulated spike rasters. The trailing rates count spikes over the previous 2 s; they summarize activity rather than predict individual recorded spike times.
2. **Tune the speed input.** Adjust the bias and speed-current gain, or select **Fit bias and gain**. The fit minimizes occupancy-weighted error using Block A and the selected membrane settings. The replay recomputes the robot spikes when parameters change; the rat recording stays fixed.
3. **Hold the parameters fixed.** Select **Lock model parameters**, then switch to Block B. Inspect the speed tuning and the temporal response on the held-out part of the recording. Rate agreement does not imply millisecond-by-millisecond spike agreement.
4. **Inspect spike generation.** In the constant-speed membrane panel, set the test speed to zero and raise the bias until the membrane crosses threshold. Change the membrane time constant or threshold, then fit again. Several parameter combinations can produce similar tuning curves.

The experiment uses MEC unit 0 from Sargolini session `10073-17010302` [[3]](#animal-speed-cells-ref-3). The first 60% of tracking samples supplies Block A for calibration and the remaining 40% supplies Block B for validation. Positions within each block are smoothed independently with a Gaussian of approximately 0.10 s standard deviation. Speed is the distance between successive smoothed positions divided by their timestamp difference. Each retained recorded spike is aligned to its preceding valid tracking interval. The animation draws these smoothed positions and breaks a path at an invalid interval; it does not invent movement across missing data.

The replay retains 1,127 recorded spikes across 359.98 s in Block A and 632 across 239.98 s in Block B. The 0.02 s tracking interval between blocks is omitted. All retained speeds appear in the replay, including brief values above 50 cm/s; those speeds are outside the fitted tuning range. The tuning curve uses 5 cm/s bins between 0 and 50 cm/s. Recorded rate is the spike count divided by tracked time in that bin. Both error scores use bins with at least 5 s in each block and weight squared errors by that block's tracked time. The orange tuning curve and its RMSE use the **steady-state LIF rate at each speed-bin center**. The replay’s spike rasters and 2 s rate traces instead come from integrating the neuron over the changing speed input. They are different summaries and need not coincide exactly. The lower membrane panel isolates the response to a selected constant test speed.

This is a within-session calibration of an **example MEC unit, not a cell independently classified here as a speed cell**. It does not reproduce Kropff’s bottomless-car experiment or validate the model against a population of identified speed cells. [Download both tracking blocks and recorded spikes (ZIP)](/sargolini-speed-replay.zip) · [Data extraction code](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/tools/build_speed_calibration_data.py).

## What the authors found

Kropff et al. described a population of MEC neurons whose firing rate increased approximately linearly with running speed and was relatively stable across contexts. The population result and the behavior of individual units should both guide model choice [[1]](#animal-speed-cells-ref-1). In [Lab 10](../notebooks/speed_cells.ipynb), calibrate gain and speed range by comparing a heading-balanced sample and the same occupancy rule across recorded and simulated activity.

## References

(animal-speed-cells-ref-1)=
[1] E. Kropff, J. E. Carmichael, M.-B. Moser, and E. I. Moser, “Speed cells in the medial entorhinal cortex,” *Nature*, vol. 523, pp. 419–424, 2015, doi: [10.1038/nature14622](https://www.nature.com/articles/nature14622).

(animal-speed-cells-ref-2)=
[2] J. Ye, “Speed cell data Ye et al. (2017),” NIRD Research Data Archive, 2018, doi: [10.11582/2018.00004](https://archive.sigma2.no/dataset/760051d3-2801-4bfa-8680-903ea8ebab8c).

(animal-speed-cells-ref-3)=
[3] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” DANDI Archive, Dandiset 000582, ver. 0.251111.2151, 2025, doi: [10.48324/dandi.000582/0.251111.2151](https://dandiarchive.org/dandiset/000582/0.251111.2151).

(animal-speed-cells-ref-4)=
[4] J. Ye, M. P. Witter, M.-B. Moser, and E. I. Moser, “Entorhinal fast-spiking speed cells project to the hippocampus,” *Proc. Natl. Acad. Sci. U.S.A.*, vol. 115, no. 7, pp. E1627–E1636, 2018, doi: [10.1073/pnas.1720855115](https://www.pnas.org/doi/10.1073/pnas.1720855115).

(animal-speed-cells-ref-5)=
[5] F. Sargolini et al., “Conjunctive representation of position, direction, and velocity in entorhinal cortex,” *Science*, vol. 312, no. 5774, pp. 758–762, 2006, doi: [10.1126/science.1125572](https://www.science.org/doi/10.1126/science.1125572).

(animal-speed-cells-ref-6)=
[6] Instituto Leloir, “Video del CONICET sobre los estudios del GPS cerebral liderados por el Dr. Emilio Kropff,” Jul. 5, 2018. [Online]. Available: [Institutional video introduction](https://www.leloir.org.ar/video-del-conicet-sobre-los-estudios-del-gps-cerebral-liderados-por-el-dr-emilio-kropff).
