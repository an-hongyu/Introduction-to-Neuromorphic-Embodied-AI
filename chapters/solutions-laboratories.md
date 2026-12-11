---
title: "Solutions III — Spatial Models and Laboratories"
---

# Solutions to Exercises — Part III: Spatial Models and Computational Laboratories

Laboratory tasks that change parameters require running the supplied notebooks to obtain empirical plots and measured error statistics. The following provides analytical expectations and reproducible procedures; it does not invent experimental measurements.

Use each lab's submission checklist to collect the selected configuration, experiment JSON, plots, and interpretation. The [shared submission guide](course-reading-map.md#laboratory-submissions) explains the browser and notebook records. The checks below establish whether a result follows the stated model; they are not evidence of biological validity or a completed robot deployment.

## Grid-to-place model exercises

The former separate model exercises are now **Chapter 4, Exercises 11-16**. Their [worked solutions](solutions-foundations.md#spatial-solutions) are alongside the other spatial-cell solutions at the end of the book.

(laboratory-1-computational-neuron-models-l1-5-exercises)=
## Lab 1 — Computational Neuron Models, L1.5 Exercises

[Original exercises](../notebooks/lif_neuron.ipynb#l1-5-exercises-and-next-laboratory)

1. **Time-step refinement.** Run exactly the same LIF stimulus at 0.1 and 0.05 ms resolution. The Chapter 2 reference 200 pA model predicts a first crossing after approximately 27.73 ms from reset, before any offset due to stimulus start. Endpoint threshold detection quantizes spike times; refining the time step generally decreases this error. Compare measured first spike and mean ISI with analytical values.
2. **100 versus 200 pA.** $V_\infty=-65+100/10=-55$ mV is below the $-50$ mV threshold; $V_\infty=-65+200/10=-45$ mV is above it. Thus 100 pA remains subthreshold while sustained 200 pA can repeatedly cross and reset.
3. **Double capacitance.** With leak 10 nS and fixed current, $C_m$ from 200 to 400 pF doubles $\tau_m$ from 20 to 40 ms but leaves $V_\infty$ constant. The RC voltage rises more slowly; suprathreshold first-spike delay and mean ISI usually increase, lowering firing rate under otherwise identical settings.
4. **Spike events versus voltage peaks.** The LIF voltage trace is reset at threshold rather than showing an HH-like action-potential waveform. Search the separately returned event-time array for spikes; the reset trace alone cannot reconstruct the modeled sodium/potassium spike shape.
5. **Transition to place cells.** The neuron notebook maps prescribed current to a membrane-voltage trajectory and threshold/reset spikes. The Place Cell notebook maps known position to a prescribed rate field and samples spikes stochastically under a Poisson assumption. It changes both the source of rate input (trajectory) and the spike-generation model; neither is a demonstration of robot self-localization.

(lab-2-green-square-solution)=
## Lab 2 — Green square

[Return to the exercise](../notebooks/visual_perception.ipynb#lab-2-green-square-exercise).

Pure green RGB `(0, 255, 0)` normalizes to $(0,1,0)$. Here $M=1$, $m=0$, and $C=1$. The green branch gives $H=60^\circ[(0-0)/1+2]=120^\circ$, and $S=1$.

| Model neuron | Circular hue distance | Rate (Hz) |
| --- | ---: | ---: |
| Red | $120^\circ$ | $50e^{-8}\approx0.02$ |
| Yellow | $60^\circ$ | $50e^{-2}\approx6.77$ |
| Green | $0^\circ$ | $50e^0=50.00$ |

The green-preferring neuron has the highest rate. Its 500 ms raster contains 25 events. The yellow row has three events and the red row has zero, following the notebook's integer count rule.

For an achromatic square, saturation is zero and the model returns zero Gaussian rates; hue is undefined. In the later red-excess experiment, the supplied white and blue patches have zero feature value, whereas bright red exceeds dim red. That feature drives a separate current-based LIF model. Do not use the Gaussian raster's integer-count rule to predict its membrane events. [Submission checklist](../notebooks/visual_perception.ipynb#lab-2-submission).

(lab-3-lidar-solution)=
## Lab 3 — One beam from range to LIF activity

[Experiment and submission](../notebooks/lidar_encoding.ipynb#lab-3-submission).

1. **Check geometry and units.** The wall is at 4 m, so a robot at 2.5 m measures 1.5 m. The target is $5+45(1-1.5/5)=36.5$ Hz. Its period is $1000/36.5\approx27.40$ ms, leaving about 25.40 ms for charging after the 2 ms refractory interval. The inverse LIF relation gives about 208.59 pA with the stated parameters.
2. **Distinguish rate from count.** The first event requires charging from reset; subsequent cycles include charging and refractoriness. A finite one-second count is an integer and also depends on the first event and window boundary. A displayed 36.5 Hz rate therefore does not imply 36.5 observed events.
3. **Interpret the browser run.** Each selected distance has its own held-input voltage and event calculation. The approach animation changes the selected geometry; it does not establish a continuous sensor-driven membrane trajectory along that approach. Save the selected state and inspect the corresponding plots.
4. **Extend at the appropriate level.** Sector aggregation, invalid measurements, and coordinate transforms belong to the [Chapter 7 encoder](08-lidar-encoding.md#id-8-9-worked-neural-encoder-36-angular-sectors) and its [worked solutions](solutions-embodied.md#lidar-solutions). The Lab 3 download is a Markdown guide, not an executable Python encoder.

(lab-4-vibration-solution)=
## Lab 4 — Calibration, RMS, and a dynamic spike response

[Experiments and submission](../notebooks/vibration_encoding.ipynb#lab-4-submission).

1. **Locate every window in time.** At 200 Hz, samples are 5 ms apart. Windows of 10, 20, and 40 samples represent 50, 100, and 200 ms. The value is attached to the newest sample; do not move it to the center of the window. Stationary calibration uses the initial 60 samples, and the displayed initial unavailable RMS entries are not measured zero vibration.
2. **Compare window choices on the same signal.** A larger window averages over more recent history and changes peak height and persistence. Whether a particular threshold crossing moves earlier or later depends on that history, so obtain each onset from the rerun rather than adding half a window by assumption. Report the first LIF spike separately from the binary cue onset.
3. **Separate gain from cue detection.** With the window restored to 20 samples, changing the gain from 375 to 250 pA per m/s² changes neural current but not the RMS values or the 0.40 m/s² cue test. The same RMS supplies two-thirds as much current. Reduced drive can delay or eliminate spikes; it does not change the synthetic IMU acceleration.
4. **Read a missing response correctly.** If there is no spike, report a zero count and no first-spike time. If there is a spike, explain the latency through integration and the current history, rather than treating the cue's threshold crossing as a simultaneous neural event. The road/contact assumptions limit any interpretation as a real sensor experiment.

(lab-5-association-solution)=
## Lab 5 — Pairing controls and frozen recall

[Experiments and submission](../notebooks/hebbian_learning.ipynb#lab-5-submission).

1. **Check the bounded update.** For paired unit cues, initial weight $w_0=0.05$, and learning rate $0\leq\eta\leq1$, the declared rule gives $w_n=1-0.95(1-\eta)^n$. At $\eta=0.1$ and 12 pairings this is approximately 0.73169. The supplied unpaired schedule does not activate the postsynaptic update during its CS-only interval at the initial weight, and the US-only interval has no CS factor. Its weight therefore remains 0.05, as does the frozen control.
2. **Evaluate recall without learning.** The CS-only current is $50+200w$ pA, whereas a US-only probe supplies 250 pA. Passive rheobase is 150 pA. A CS-only weight above 0.5 permits sustained firing under constant input, but the motor rule additionally requires at least three spikes within 500 ms. Evaluate the event train; the rheobase inequality alone does not prove that finite-window criterion.
3. **Keep output and behavior distinct.** The helper returns a reverse-distance magnitude of 0.20 m when the motor criterion is met; the figure shows the corresponding position change as −0.20 m. The voltage, event train, and motor decision are separate outputs. The same deterministic motor command is an idealized model response, not a measured physical displacement or a measurement of fear.
4. **Interpret changes and controls.** More pairings increase the weight toward its bound under the stated conditions, but too few can leave recall absent and further pairings can have little effect near saturation. Compare paired learning with the unchanged unpaired/frozen controls and use the same frozen probes. Keep the optional outer-product memory and pair-STDP practice distinct from this trial-level conditioning rule.
5. **Additional practice.** Swapping output pairings swaps the corresponding learned associations; a shared feature can still activate both outputs. At a fixed positive lag, increasing the STDP time constant makes the positive update decay less; at a fixed negative lag, it increases the magnitude of the negative update. The sign stays fixed. Baseline assertions use independent reference inputs and should still pass after a valid student edit. See also the [Chapter 3 solutions](solutions-foundations.md).

(laboratory-2-place-cell-from-scratch-exercises)=
## Lab 6 — Place Cell from Scratch, Exercises

[Original exercises](../notebooks/place_cells.ipynb#exercises)

1. **Double $\sigma$.** The current notebook uses $r(d)=r_{\min}+(r_{\max}-r_{\min})e^{-d^2/(2\sigma^2)}$, with $r_{\min}=0.2$ Hz and $r_{\max}=25$ Hz. For these parameters, $r>10$ corresponds to $d<\sigma\sqrt{2\ln[(25-0.2)/(10-0.2)]}\approx1.36269\sigma$. Doubling $\sigma$ doubles that contour radius and *would* quadruple its area if the disk were entirely inside the arena. For the actual 1 m square, calculate the fraction of grid positions above 10 Hz before/after because walls may clip the disks. State center, rate parameters, width, and grid resolution.
2. **Halve $\Delta t$.** Expected total spike count is approximately $\sum_n r(\mathbf{x}_n)\Delta t$. With unchanged physical duration and trajectory, twice as many steps at half the step width preserve this time integral approximately. Realized counts still vary across runs.
3. **Five seeds.** Hold trajectory, true field, bins, smoothing, and duration fixed. Generate five independent spike realizations, calculate each occupancy-normalized field, and report binwise mean/sample SD plus error against the imposed field in sufficiently occupied bins. Numerical variation requires those five simulations; it cannot be inferred from a single map.
4. **Oracle pose versus localization.** The notebook supplies known simulator position to compute expected firing; the code does not need to estimate position from LiDAR or neural observations. To demonstrate localization, infer position without ground-truth pose as input, then compare decoded position with independent withheld ground truth on unseen trajectories.

[Submission checklist](../notebooks/place_cells.ipynb#lab-6-submission). The built-in common-event comparison at two observation-bin widths rebins one fine-time spike realization, so its observed total is exactly preserved. This differs from independently drawing new Poisson counts after changing a bin width. State which comparison you performed, and calculate rate-map error only on the reported adequately sampled bins.

(lab-7-grid-solution)=
## Lab 7 — Grid geometry, normalization, and aliases

[Experiments and submission](../notebooks/grid_to_place.ipynb#lab-7-submission).

Use [Chapter 4, solutions 11–16](solutions-foundations.md#spatial-solutions) for lattice translations, identical-input aliases, gain normalization, phase shifts, threshold changes, and a proposed learning control. Report spacing and phase in metres, orientation in degrees, frequency in rad/m, and the declared rate proxy in Hz. Dimensionless weights, gain, offset, and threshold must remain separately identified.

The three notebook panels compare one grid, six identical grids, and the current diverse population. Identical normalized fields average to the same field, so they retain repeated peaks. At zero offset and positive gain, scaling a raw grid rate also scales its theoretical maximum; normalization can therefore leave the readout unchanged. A changed raw-input image and an unchanged output can both be correct.

Preserve the arena, sampling resolution, and color scales in each comparison. A peak outside the cropped arena or between coarse samples can escape the plotted diagnostic. The declared zero-total-weight case gives zero output; use a threshold below one to avoid the singular readout denominator. None of these fixed-weight comparisons demonstrates learned place-field formation.

(lab-8-heading-solution)=
## Lab 8 — Angular integration and exposure controls

[Experiments and submission](../notebooks/head_direction_cells.ipynb#lab-8-submission).

1. **Check the sign and duration of a turn.** A $+30^\circ/\mathrm{s}$ turn for 3 s changes true yaw by $+90^\circ$ and drives the counterclockwise rotation pathway. Reversing the sign drives the clockwise pathway. Forward translation at fixed yaw contributes no angular velocity to the noiseless gyro in this model.
2. **Evaluate drift and correction.** After the robot stops, a constant gyro bias remains an angular input and can move the decoded bump. The enabled mapped landmark supplies an external orientation cue and can pull the estimate back. Compare the actual rate and LIF errors at the stated phase boundaries; their finite-step trajectories need not be identical or exactly error-free. The recurrent connections and shift gains are prescribed rather than learned.
3. **Use circular differences.** Moving from $170^\circ$ to $-170^\circ$ is a $20^\circ$ wrapped difference, not a $340^\circ$ physical rotation. Apply the same wrap convention to error, preferred angles, and plots. A weak or cancelling population vector does not support a reliable direction estimate.
4. **Separate exposure from tuning.** Raw counts depend on both activity and time spent at an angle. Divide by bin exposure to obtain Hz, mask bins below the chosen exposure threshold, and keep the underlying cell fixed when changing heading sampling. Normalization removes an exposure-duration contribution; finite Poisson samples and coarse bins can still affect the estimate. A smaller concentration broadens the specified curve.
5. **Report the correct network and sensor assumptions.** The three-ring experiment and the twelve-neuron tuning readout are separate examples. Identify which one generated a result. The landmark model assumes a mapped marker and known robot position, so orientation correction is not a demonstration of complete position localization.

(lab-9-border-solution)=
## Lab 9 — A measured-range perimeter response

[Experiments and submission](../notebooks/border_cells.ipynb#lab-9-submission).

1. **Trace the measured input.** At the center of the 2 m-radius arena, all ideal wall ranges are 2 m. Near the perimeter, the minimum valid range is shorter and supplies more current through $I(d)=100+180\exp[-d^2/(2\sigma^2)]$ pA. The neuron uses this range, while geometry separately generates the scan and protects the robot from collision.
2. **Interpret width and threshold together.** At any fixed nonzero range, reducing $\sigma$ reduces current. The constant-current boundary $I=150$ pA occurs at $d=\sigma\sqrt{2\ln(180/50)}\approx1.60058\sigma$. This gives a useful static scale, not an exact border for all emitted spikes: membrane history, finite dwell time, time discretization, and sampled trajectories matter. A narrower response may be poorly sampled or absent.
3. **Normalize accumulated activity.** Divide each visited bin's emitted spikes by its seconds of exposure. An unvisited bin is unknown; a visited bin with no events has a measured zero. Report occupancy beside a rate-map interpretation, because a large rate in a briefly visited bin can be unstable. Longer runs improve opportunities for coverage but do not require a perfectly filled ring.
4. **Compare scan summaries at fixed position.** Turning changes the forward beam's direction and can strongly change its range. The minimum of a dense full-circle scan is much closer to a heading-independent nearest-boundary distance. Discrete ray sampling permits small residual differences. This whole-perimeter encoder is not a model of every recorded border cell's boundary-specific or allocentric-direction selectivity.

(lab-10-speed-solution)=
## Lab 10 — Apparent speed tuning and a matched control

[Experiments and submission](../notebooks/speed_cells.ipynb#lab-10-submission).

1. **Check the physical variable.** A displacement of 0.05 m over 0.2 s is 0.25 m/s. With baseline 3 Hz and gain 40 Hz per (m/s), the prescribed speed-model rate is 13 Hz. Estimate observed rates from counts divided by seconds; a fitted slope has units Hz per (m/s).
2. **Identify the confound.** The direction-only function has no speed argument. In the confounded schedule, low speeds face away from its preferred direction and higher speeds face toward it, creating an apparent speed dependence. Equal total exposure at every speed does not remove this within-speed change in heading.
3. **Use balanced exposure.** The balanced schedule presents the same four headings for the same duration at every speed. The direction-only control therefore has the same expected heading-averaged rate at each speed, although realized counts and fitted slopes fluctuate. In the default configuration, each speed receives $4\times300\times0.05=60$ s of exposure in each schedule. Recompute this value if sample count or interval changes.
4. **Interpret gain and rectification.** Zero gain gives a constant 3 Hz prescribed speed rate. For a negative gain, the rate reaches zero at $v=3/|k|$ when that speed is in the tested range. A fitted straight line across positive and clipped portions is a summary of that range, not necessarily the underlying gain.
5. **Report uncertainty and scope.** Repeat smaller-sample experiments across several seeds, keeping the model and schedule fixed. Report the spread of a named slope statistic rather than an invented universal value. A slope remaining after this particular heading control is evidence about this synthetic comparison; a biological analysis also needs appropriate controls for other covarying behavior and state.
