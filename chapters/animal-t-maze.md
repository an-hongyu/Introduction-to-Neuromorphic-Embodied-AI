---
title: "10.2 T-Maze"
---

# 10.2 · T-Maze

## What the experiment tests

The animal travels up a common stem and then chooses a left or right arm. The stem is shared by different choices. This lets researchers ask whether hippocampal firing depends on spatial position alone or also on trial history and the upcoming route.

## How the experiments were run

| Experiment | Task and recording |
| --- | --- |
| **Wood et al.** [[1]](#animal-t-maze-ref-1) | Rats performed continuous left–right alternation with return paths. Hippocampal units and the animal's position were recorded while the rat traversed the stem on its way to either arm. |
| **Pastalkova et al.** [[2]](#animal-t-maze-ref-2) | Rats ran on a wheel during a delay between alternation choices. The wheel interval held the animal near the same location while CA1 activity evolved over time. |
| **Carey, Tanaka and van der Meer** [[3]](#animal-t-maze-ref-3) | Four rats had a free choice between food and water at different arms. Food or water restriction before the session changed the preferred outcome. The design included pauses and rest periods for studying replay. |

```{figure} ../assets/animal-navigation/tmaze-paths.webp
:alt: Schematic of the T-maze choice and recorded positions from the Carey rat R050 session.

Left, the food/water choice drawn schematically. Right, positions recorded in the maze-task interval of MotivationalT session `R050-2014-03-30`. It shows the whole task interval, including positions outside the running surface. Camera axes are preserved and the schematic uses behavioral left and right.
```

## What the instruments produced

The **MotivationalT** archive provides `.nvt` camera positions with timestamps, `.nev` events, per-unit sorted spikes (`.t` and lower-confidence `._t`), MATLAB session keys and trial metadata, and separate LFP files [[4]](#animal-t-maze-ref-4). The Drive teaching copy supplies three session ZIPs with tracking, events, spikes and keys. The full source includes six sessions per rat. Use `convFact` in a session’s keys to scale pixel axes, keep the native clock during alignment, and mask lost tracking rather than converting zeros into coordinates. The `.nev` file and the trial metadata serve different purposes: the former contains timestamped events and the latter gives analysis intervals and choice labels. The classic **CRCNS hc-5** archive provides sorted spikes and LFP from bilateral CA1 and right entorhinal cortex plus behavior for wheel and maze sessions. Check tracking coverage by session [[5]](#animal-t-maze-ref-5).

## How to analyze the shared stem

1. Identify outbound trajectories from the recorded choice labels and gate the analysis to the same portion of the common stem. Keep the return path, reward and rest intervals separate. Check `forcedTrials` in the session keys before estimating free-choice fractions.
2. Compute firing rates for left- and right-bound trials with separate occupancy denominators. Compare runs matched for position, travel direction and speed. Use complete held-out trials and compare with a position-and-speed-only decoder to test whether neural signals add information.
3. In strict alternation, the previous arm determines the required next arm. Include error trials or conditions that dissociate previous and next arm before assigning a firing difference specifically to future choice. The food/water task uses outcome preference instead of an alternation success rule.

## What the authors found

Wood et al. reported that many hippocampal neurons active on the common stem fired differently on left- and right-bound trials after accounting for measured movement differences. Pastalkova et al. reported internally evolving hippocampal sequences during the wheel delay that predicted choices, including errors. Carey et al. reported that rats shifted their **choices toward** the restricted outcome, while decoded **replay shifted away** from it. Choice behavior and off-track neural replay answer distinct questions [[1]](#animal-t-maze-ref-1) [[2]](#animal-t-maze-ref-2) [[3]](#animal-t-maze-ref-3).

For the robot lab, begin with a matched path segment and the same choice rule. Score first arm entered, direction changes and time on the shared stem. For neural replays with real trajectories, use the single-unit workflow in [Place Cells](animal-place-cells.md).

## References

(animal-t-maze-ref-1)=
[1] E. R. Wood, P. A. Dudchenko, R. J. Robitsek, and H. Eichenbaum, “Hippocampal neurons encode information about different types of memory episodes occurring in the same location,” *Neuron*, vol. 27, no. 3, pp. 623–633, 2000, doi: [10.1016/S0896-6273(00)00071-4](https://pubmed.ncbi.nlm.nih.gov/11055443/).

(animal-t-maze-ref-2)=
[2] E. Pastalkova, V. Itskov, A. Amarasingham, and G. Buzsáki, “Internally generated cell assembly sequences in the rat hippocampus,” *Science*, vol. 321, no. 5894, pp. 1322–1327, 2008, doi: [10.1126/science.1159775](https://www.science.org/doi/10.1126/science.1159775).

(animal-t-maze-ref-3)=
[3] A. A. Carey, Y. Tanaka, and M. A. A. van der Meer, “Reward revaluation biases hippocampal replay content away from the preferred outcome,” *Nat. Neurosci.*, vol. 22, pp. 1450–1459, 2019, doi: [10.1038/s41593-019-0464-6](https://www.nature.com/articles/s41593-019-0464-6).

(animal-t-maze-ref-4)=
[4] M. A. A. van der Meer, “MotivationalT,” DataLad. [Online]. Available: [Dataset and files](https://datasets.datalad.org/?dir=/labs/mvdm/MotivationalT).

(animal-t-maze-ref-5)=
[5] E. Pastalkova, Y. Wang, K. Mizuseki, and G. Buzsáki, “Hippocampus: hc-5,” CRCNS.org. [Online]. Available: [Dataset documentation](https://crcns.org/data-sets/hc/hc-5/about-hc-5).
