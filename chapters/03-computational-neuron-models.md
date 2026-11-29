---
title: "Chapter 2 · Computational Models of Neurons"
---

## 2.1 Learning objectives and the modeling question

A computational neuron model uses mathematical equations to describe a neuron's electrophysiological behavior. This chapter focuses on three models: the **leaky integrate-and-fire (LIF) model**, the **Hodgkin-Huxley (HH) model**, and the **Izhikevich model**. They provide different ways to describe membrane potential, action-potential generation, and neuronal firing patterns [[1]](#models-ref-1), [[2]](#models-ref-2), [[3]](#models-ref-4).

By the end of this chapter, you should be able to:

- Derive the LIF model from an equivalent RC circuit and explain leakage, integration, threshold, and reset.
- Implement and test an LIF neuron using consistent physical units.
- Explain how voltage-dependent sodium and potassium conductances generate action potentials in the HH model.
- Write the Izhikevich equations and reset rules, and explain the roles of the voltage and recovery variables.
- Analyze how input current and model parameters influence membrane voltage, spike timing, firing rate, and adaptation.
- Compare LIF, HH, and Izhikevich models in biological detail, computational requirements, and suitability for neuromorphic applications.

**Learn by changing a model.** Worked examples are part of the chapter, before the exercises. Follow **predict → run → change one parameter → explain**. The [self-contained LIF notebook](../notebooks/lif_neuron.ipynb) reproduces all four examples and plots. [Open it in Google Colab](https://colab.research.google.com/github/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/notebooks/lif_neuron.ipynb) to edit code and rerun it, or {download}`download the notebook <../notebooks/lif_neuron.ipynb>` for JupyterLab. The embedded interactive example below runs directly in this page. To edit the Python implementation itself, use Colab or JupyterLab.

## 2.2 Three models, three levels of detail

**Chapter organization.** The body of the chapter is structured into three main parts: **Part I — LIF**, **Part II — Hodgkin–Huxley**, and **Part III — Izhikevich**. Read the existing LIF examples first to understand the membrane as an RC circuit; use the HH section to discover where an action-potential waveform comes from; finish with Izhikevich to explore an economical alternative.

The main sequence is **LIF -> HH -> Izhikevich**. LIF introduces membrane integration and event-based spiking; HH explains action potentials through ionic conductances; Izhikevich offers a compact description of varied firing patterns [[1]](#models-ref-1), [[2]](#models-ref-2), [[3]](#models-ref-4).

| Main model | Description | What to learn |
|---|---|---|
| **LIF** | Passive membrane dynamics with threshold and reset | How an RC-like membrane converts inputs into spike events |
| **Hodgkin-Huxley** | Membrane voltage coupled to sodium and potassium gating variables | How voltage-dependent ionic currents generate the action-potential waveform |
| **Izhikevich** | Nonlinear voltage and recovery dynamics with an after-spike reset | How a two-variable model produces different spiking and bursting patterns |

The [Gaussian place field in Chapter 4](02-spatial-cells.md) is a tuning model: it prescribes an expected firing rate from position. The Poisson example below provides supporting background on converting such a rate into stochastic events; it is not a fourth core neuron-dynamics model. Adaptive exponential and FitzHugh-Nagumo models are retained only as optional comparisons.

## Part I — Leaky Integrate-and-Fire (LIF) Model

This first part builds an event-generating neuron from an equivalent RC membrane. We begin with firing rates and spike counts, then derive membrane leakage, integration, threshold crossing, reset, and controlled temporal and spatial summation. A LIF spike is an **event**, not a simulated sodium-channel action-potential waveform.

## 2.3 A rate model with Poisson spike counts

Let $r_i(t)$ be a nonnegative rate in Hz. A convenient conditional model for counts in bins of duration $\Delta t$ seconds is

$$
N_i[n]\sim\operatorname{Poisson}\!\left(r_i[n]\Delta t\right).
$$

The expected count and count variance are both $r_i[n]\Delta t$. For a Poisson bin count, the probability of at least one spike is

$$
P\bigl(N_i[n]\geq1\bigr)=1-e^{-r_i[n]\Delta t}.
$$

**Worked example.** At 20 Hz with a 5 ms bin, the expected count is 0.1 and the probability of at least one spike is approximately 0.0952. A count model can produce more than one event per bin. Replacing its count with a Boolean event loses multiplicity.

```python
import numpy as np
rng = np.random.default_rng(2026)
rate_hz = 20.0
dt_s = 0.005
counts = rng.poisson(rate_hz * dt_s, size=200)
print("Spikes in one simulated second:", counts.sum())
```

The expected total is 20; an individual realization need not equal 20. Independent Poisson sampling does not include an absolute refractory period, adaptation, or history-dependent firing. It is a baseline assumption to test, not a definition of biological spiking [[1]](#models-ref-1).

## 2.4 Leaky integrate-and-fire: integrate, cross threshold, reset

The **leaky integrate-and-fire (LIF)** model uses a passive voltage equation between spikes:

$$
C_m\frac{dV}{dt}=-g_L(V-E_L)+I(t).
$$

When $V$ reaches $V_{\mathrm{th}}$, the model emits an event and applies a reset:

$$
V\geq V_{\mathrm{th}}\quad\Longrightarrow\quad
\text{emit spike},\qquad V\leftarrow V_{\mathrm{reset}}.
$$

During an optional absolute refractory period $t_{\mathrm{ref}}$, hold $V$ at the reset voltage. This event rule replaces the action-potential waveform; a plotted vertical spike marker is not a simulated sodium-current-driven upstroke.

With $\tau_m=C_m/g_L$ and $R_m=1/g_L$, the subthreshold equation becomes

$$
\tau_m\frac{dV}{dt}=-(V-E_L)+R_m I(t).
$$

For constant input during a step, an exact subthreshold update is

$$
V_{n+1}=V_\infty+(V_n-V_\infty)e^{-\Delta t/\tau_m},
\qquad V_\infty=E_L+I/g_L.
$$

The exponential update is exact between events under the constant-input assumption. Detecting a threshold crossing only at time-step endpoints still quantizes spike times.

### 2.4.1 Where are the resistor and capacitor?

Yes: the passive part of LIF has an **RC equivalent circuit**. The membrane separates charge, represented by capacitance $C_m$. A leak path is represented by resistance $R_m=1/g_L$. A reversal-potential source $E_L$ sets the voltage to which the membrane relaxes without input. The capacitor is connected between the intracellular node and extracellular reference; the resistor and reversal source form the parallel leak branch. See the standard [*Neuronal Dynamics*, Fig. 1.6 and Section 1.3.1](https://neuronaldynamics.epfl.ch/online/Ch1.S3.html) [[1]](#models-ref-1).

```{figure} ../assets/lif-rc-circuit.svg
:label: fig-lif-rc-circuit
:alt: Original equivalent circuit with an input current source, membrane capacitor, leak resistor in series with a signed leak-reversal voltage source, and a separate abstract threshold and reset block
:width: 100%

**From membrane circuit to LIF.** Original teaching schematic based on the RC formulation in [[1]](#models-ref-1), sec. 1.3.1; the linked reference contains the source textbook's Fig. 1.6. The signed source voltage is −65 mV with the polarity shown. The dashed connection senses voltage for an abstract event rule; it is not an additional ionic-current branch or a transistor-level implementation.
```

| Circuit element | Neuron interpretation | What the student changes |
|---|---|---|
| Capacitor $C_m$ | Membrane stores charge; $I_C=C_m\,dV/dt$ | `capacitance_pf` changes charging speed |
| Leak resistor $R_m=1/g_L$ | Passive leak current $(V-E_L)/R_m$ | `leak_ns` changes leak, input resistance, and time constant |
| Signed source $E_L$ | Effective leak reversal potential | `rest_mv` changes the no-input equilibrium |
| Current source $I(t)$ | Injected current or an approximation to summed synaptic currents | Current amplitude, duration, and arrival times |
| Threshold/reset rule | Records events and restarts the state after a spike | `threshold_mv`, `reset_mv`, and `refractory_ms` |

Kirchhoff's current law gives

$$
I(t)=I_C+I_R=C_m\frac{dV}{dt}+\frac{V-E_L}{R_m}.
$$

Rearranging gives the LIF subthreshold equation. With 10 nS leak, $R_m=100$ MΩ; with 200 pF capacitance, $R_mC_m=20$ ms. The source represents a reversal potential phenomenologically, not a literal cellular battery. **An RC circuit alone charges and discharges; the threshold/reset rule adds the “fire” part.** Changing capacitance while keeping resistance fixed changes the speed but not the constant-current equilibrium $E_L+R_m I$.

## 2.5 A worked LIF neuron with units

Use these pedagogical parameters:

| Parameter | Value | Meaning |
|---|---:|---|
| $C_m$ | 200 pF | Total capacitance |
| $g_L$ | 10 nS | Leak conductance |
| $E_L$ | −65 mV | Leak reversal potential |
| $V_{\mathrm{reset}}$ | −65 mV | Reset voltage |
| $V_{\mathrm{th}}$ | −50 mV | Threshold |
| $t_{\mathrm{ref}}$ | 2 ms | Absolute refractory duration |
| $I$ | 200 pA | Constant input current |

Then $\tau_m=20$ ms and $V_\infty=-45$ mV. Starting from reset, the subthreshold crossing time is

$$
t_{\mathrm{cross}}=\tau_m\ln\!\left(
\frac{V_\infty-V_{\mathrm{reset}}}{V_\infty-V_{\mathrm{th}}}
\right)=20\ln(4)\approx27.73\ \mathrm{ms}.
$$

The steady firing rate including the refractory interval is approximately

$$
f=\frac{1000}{t_{\mathrm{cross}}+t_{\mathrm{ref}}}
\approx33.64\ \mathrm{Hz},
$$

where 1000 converts a period in milliseconds into events per second. The expression assumes $V_\infty>V_{\mathrm{th}}$ and periodic constant drive. At or below the asymptotic threshold, this deterministic model does not repeatedly fire from reset.

(lif-interactive-example)=

### Interactive example — tune a LIF neuron in this page

Drag a slider: no installation or external notebook is needed. Start with **Below threshold**, return to **Reset defaults**, then try **Double capacitance**. Watch the voltage trace, spike events, and current–firing-rate curve update together. The parameters and units match the Python implementation below.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/lif-interactive.html
:label: lif-live-playground
:class: lif-playground
:title: Interactive LIF neuron explorer
:width: 100%
```

[Open the interactive experiment in a wider window](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/lif-interactive.html).

**Read the results.** The simulated steady rate uses the mean interspike interval (ISI), while the spike count uses a fixed 500 ms observation window. With fewer than two events, an interval rate cannot be estimated; the display uses a dash when the analytical model predicts firing but the window is too short. The current–rate curve is the analytical constant-input prediction; its red marker is the simulated interval rate. Changing current moves the operating point; changing capacitance, leak, threshold, reset, or refractory duration changes the curve itself. The membrane-potential panel shows only voltage and threshold. The separate spike-train panel shows event times without a voltage axis. Both use the same 0–160 ms time scale so that a threshold crossing can be matched to its output event; no action-potential waveform is synthesized.

**Predict before moving a slider.** Which parameter changes first-spike time without changing the passive equilibrium? Which parameter leaves the first spike unchanged but slows later spikes? This browser simulation uses the same exact passive update, 0.1 ms endpoint detection, and fixed teaching assumptions as the notebook [[1]](#models-ref-1).

(lif-editable-simulator)=

### 2.5.1 A simulator with editable physical parameters

Run this definition once before the example cells below. It accepts a **current array**, one value per time interval. Unlike a fixed-time-constant implementation, it computes `tau_ms = capacitance_pf / leak_ns`, so changing capacitance or resistance changes the dynamics correctly. Returned voltage includes the initial state and is one sample longer than the input. A separate event list stores spikes because the trace resets immediately after detection.

```python
import numpy as np
import matplotlib.pyplot as plt

def simulate_lif(current_pa, dt_ms=0.1, capacitance_pf=200.0,
                 leak_ns=10.0, rest_mv=-65.0, threshold_mv=-50.0,
                 reset_mv=-65.0, refractory_ms=2.0, spiking=True):
    """One current value per time interval; return time, voltage, spike times.

    Units: pA, ms, pF, nS, mV. Initial voltage is reset_mv.
    Exact passive update for piecewise-constant current; endpoint events.
    spiking=False exposes the passive RC response without threshold/reset.
    """
    current = np.asarray(current_pa, dtype=float)
    if current.ndim != 1 or current.size == 0 or not np.isfinite(current).all():
        raise ValueError('Supply a nonempty, finite 1-D current array.')
    if dt_ms <= 0 or capacitance_pf <= 0 or leak_ns <= 0 or refractory_ms < 0:
        raise ValueError('dt, capacitance, and leak must be positive; refractory >= 0.')
    if reset_mv >= threshold_mv:
        raise ValueError('Reset must be below threshold.')
    tau_ms = capacitance_pf / leak_ns
    decay = np.exp(-dt_ms / tau_ms)
    time = np.arange(current.size + 1) * dt_ms
    voltage = np.empty(time.size)
    voltage[0] = reset_mv
    spikes, hold = [], 0
    # Round refractory duration upward to a whole number of time steps.
    refractory_steps = int(np.ceil(refractory_ms / dt_ms - 1e-12))
    for k, injected_pa in enumerate(current):
        if hold > 0:
            voltage[k + 1] = reset_mv
            hold -= 1
        else:
            steady_mv = rest_mv + injected_pa / leak_ns
            voltage[k + 1] = steady_mv + (voltage[k] - steady_mv) * decay
            if spiking and voltage[k + 1] >= threshold_mv:
                spikes.append(time[k + 1])
                voltage[k + 1] = reset_mv
                hold = refractory_steps
    return time, voltage, np.asarray(spikes)

def pulse_train(time_ms, starts_ms, width_ms=4.0, amplitude_pa=600.0):
    """Rectangular current pulses; time_ms contains interval start times."""
    current = np.zeros_like(time_ms, dtype=float)
    for start in starts_ms:
        current += amplitude_pa * ((time_ms >= start) & (time_ms < start + width_ms))
    return current
```

Use pF, nS, mV, pA, and ms throughout: pF × mV/ms and nS × mV both give pA. Current is held constant within each interval. The passive update is exact under that assumption, but spike times are detected only at endpoints. The refractory interval rounds upward to whole steps. Halve the time step to check timing sensitivity.

### 2.5.2 Example 1 — Change current, capacitance, leak, and threshold

**Predict.** A 100 pA current approaches −55 mV and remains below threshold. A 200 pA current approaches −45 mV and produces repeated events. What happens if capacitance doubles while the input stays at 200 pA?

```python
# Change ONE parameter, then rerun this cell.
dt_ms = 0.1
current_pa = 200.0
capacitance_pf = 200.0
leak_ns = 10.0
threshold_mv = -50.0
refractory_ms = 2.0
current = np.full(round(500 / dt_ms), current_pa)
t, v, spikes = simulate_lif(
    current, dt_ms=dt_ms, capacitance_pf=capacitance_pf,
    leak_ns=leak_ns, threshold_mv=threshold_mv,
    refractory_ms=refractory_ms)
print("Spike count:", len(spikes), "First events (ms):", spikes[:5])
plt.plot(t, v, label="Voltage (resets after a spike)")
plt.axhline(threshold_mv, ls="--", color="gray", label="Threshold")
plt.xlabel("Time (ms)"); plt.ylabel("Voltage (mV)")
plt.legend(); plt.show()
```

**Reference result.** At the defaults, the first detected event is 27.8 ms, compared with the analytical 27.73 ms. Subsequent intervals are 29.8 ms, or about 33.56 Hz. There are 16 events in 500 ms; that finite-window count gives 32 Hz, which differs from the interval-based steady rate because of the initial transient and window boundaries.

| Change one parameter | Try | Predict and explain |
|---|---|---|
| Input current | 100, 200, 300 pA | Does the passive equilibrium exceed threshold? |
| Capacitance | 100, 200, 400 pF | How does first-spike time change at fixed leak and current? |
| Leak conductance | 5, 10, 20 nS | Both the time constant and equilibrium change; stronger leak need not mean faster spiking |
| Threshold | −55, −50, −45 mV | At −45 mV, the 200 pA equilibrium equals threshold and is approached asymptotically |
| Refractory duration | 0, 2, 5 ms | The first spike is unchanged, while later interspike intervals change |

```{figure} ../assets/lif-neuron-model.png
:label: fig-lif-model
:alt: Default LIF voltage trace with separate spike events and a current-rate curve comparing simulation with the analytical prediction
:width: 100%

**Example 1 reference output.** The notebook displays separate event markers and compares simulated long-run interval rates with the analytical curve. Vertical markers are events, not modeled action-potential waveforms. All parameters are teaching assumptions.
```

### 2.5.3 Example 2 — Watch the capacitor charge

**Predict.** Inject the same 100 pA step into cells with 100, 200, and 400 pF capacitance while keeping leak at 10 nS. All have the same passive equilibrium of −55 mV. Their time constants are 10, 20, and 40 ms.

```python
sample = np.arange(1000) * 0.1
current = pulse_train(sample, [10], width_ms=80, amplitude_pa=100)
for cap in [100, 200, 400]:
    t, v, _ = simulate_lif(current, capacitance_pf=cap, spiking=False)
    plt.plot(t, v, label=f"C = {cap} pF")
plt.xlabel("Time (ms)"); plt.ylabel("Voltage (mV)")
plt.legend(); plt.show()
```

**Explain.** For a step beginning at $t_0$, $V(t)=V_\infty+[V(t_0)-V_\infty]e^{-(t-t_0)/\tau_m}$. After one time constant, about 63.2% of the final voltage shift is complete. A short pulse may end before that equilibrium is reached. `spiking=False` deliberately removes threshold/reset to isolate the circuit response. **Try:** shorten the pulse to 10 ms and explain why larger capacitance now gives a smaller peak shift.

```{figure} ../assets/lif-rc-charging.png
:label: fig-lif-rc-charging
:alt: Three passive RC voltage traces for different capacitances driven by the same rectangular 100 pA current step
:width: 100%

**Example 2 reference output.** Capacitance controls the approach to equilibrium and the return toward rest after the current ends. The right panel shows the common input; no spike/reset mechanism is active.
```

### 2.5.4 Example 3 — Temporal integration: same source, different arrival times

One source delivers two identical 600 pA pulses, each lasting 4 ms. Compare onset separations of 6 ms and 40 ms. The charge per pulse stays fixed. In the closer pair, the second pulse arrives while much of the first voltage response remains.

```python
sample = np.arange(1000) * 0.1
for separation_ms in [6.0, 40.0]:  # edit these separations
    current = pulse_train(sample, [20, 20 + separation_ms],
                          width_ms=4, amplitude_pa=600)
    t, v, spikes = simulate_lif(current)
    print(separation_ms, "ms separation:", len(spikes), "spikes")
    plt.plot(t, v, label=f"Separation = {separation_ms:g} ms")
plt.axhline(-50, ls="--", color="gray")
plt.xlabel("Time (ms)"); plt.ylabel("Voltage (mV)")
plt.legend(); plt.show()
```

**Reference result.** A single pulse raises the passive voltage by $60(1-e^{-4/20})\approx10.88$ mV. At the end of the second pulse, the passive shift is approximately $10.88(1+e^{-\Delta/20})$ mV for nonoverlapping pulses with onset separation $\Delta$. It is about 18.93 mV at 6 ms, exceeding the 15 mV distance to threshold, versus 12.35 mV at 40 ms. The LIF model therefore emits one event for the close pair and none for the separated pair. The passive prediction continues above threshold only when reset is disabled.

**Try:** change separation to 12 or 20 ms, then change capacitance to 400 pF. Predict again: capacitance changes both voltage rise during a finite pulse and decay between pulses. If the separation is less than 4 ms, the pulses overlap and their currents add.

```{figure} ../assets/lif-temporal-integration.png
:label: fig-lif-temporal-integration
:alt: Identical paired current pulses with 6 ms and 40 ms onset separation, showing one versus zero LIF spikes and the corresponding passive RC predictions
:width: 100%

**Example 3 reference output.** Top: LIF reset trace and passive RC prediction without reset. Bottom: identical-charge input pulses at different separations. Matching voltage and current scales support comparison.
```

### 2.5.5 Example 4 — Spatial integration: different input sources

At the point-neuron level, spatial summation means combining **distinct input sources** into the same compartment. Write their current contributions as

$$
I_{\mathrm{total}}[n]=\sum_j w_j I_j[n].
$$

Here $I_j$ is a prescribed current waveform in pA and $w_j$ is a dimensionless, fixed weight. A and B each deliver 250 pA for 8 ms; a third channel delivers −150 pA at the same time.

```python
sample = np.arange(800) * 0.1
a = pulse_train(sample, [30], width_ms=8, amplitude_pa=250)
b = pulse_train(sample, [30], width_ms=8, amplitude_pa=250)
negative = pulse_train(sample, [30], width_ms=8, amplitude_pa=-150)
weight_b = 1.0  # try 0.0, 0.5, 1.0, 1.5
for label, current in [("A only", a), ("A + B", a + weight_b * b),
                       ("A + B + negative current", a + weight_b * b + negative)]:
    t, v, spikes = simulate_lif(current)
    print(label, ":", len(spikes), "spikes")
    plt.plot(t, v, label=label)
plt.axhline(-50, ls="--", color="gray")
plt.xlabel("Time (ms)"); plt.ylabel("Voltage (mV)")
plt.legend(); plt.show()
```

**Reference result.** One channel produces a passive peak shift of $25(1-e^{-8/20})\approx8.24$ mV. Two synchronous channels produce about 16.48 mV and cross threshold. Adding the negative current gives 350 pA total, with a passive shift of about 11.54 mV, below threshold. The respective LIF event counts are **0, 1, and 0**.

**Try:** delay B by changing its onset from 30 to 40 ms, or vary `weight_b`. Explain why multiple sources still require favorable timing. The notebook keeps each source in a separate array and combines them with a weight vector so that the origin of every contribution remains visible.

```{figure} ../assets/lif-spatial-integration.png
:label: fig-lif-spatial-integration
:alt: One current channel, two synchronous channels, and two channels plus a negative input, with LIF voltage and passive RC predictions above total-current plots
:width: 100%

**Example 4 reference output.** Two individually subthreshold input channels can jointly trigger an event. A simultaneous negative current prevents that event in the stated example. All three conditions use the same membrane parameters.
```

**Scope of the example.** A single-compartment LIF model has no dendritic coordinates: it cannot predict the difference between a distal and proximal synapse or branch-specific nonlinear integration. Those questions need cable or multicompartment models [[1]](#models-ref-1), secs. 1.4.4, 3.2, and 3.4. Also, a negative prescribed current is an inhibitory *approximation*: it does not implement conductance-dependent shunting, changing input resistance, or a reversal potential. The [conductance example in Chapter 1](01-neuroscience-background.md#fig-conductance-balance) explains that distinction. Passive voltage shifts superpose before threshold/reset; full spike-output responses need not superpose.

## Part II — Hodgkin–Huxley (HH) Model

The second part asks a deeper question: **what physical processes generate the shape of an action potential?** Following the author's 58-slide lecture, we move from biological ion gradients to reversal potentials, model channels as variable conductances, build an equivalent electrical circuit, and derive the coupled voltage and gating equations. All **58 slides of the original HH lecture are embedded directly below in this chapter**, next to the discussion of the biological mechanisms and equations. The incremental circuit reveals are intentionally preserved so students can follow the derivation visually.

## 2.6 Conductance-based models and Hodgkin–Huxley

The Hodgkin–Huxley framework describes voltage through ionic conductances and gating variables [[2]](#models-ref-2). In a modern inward-positive input convention, a representative equation is

$$
C_m\frac{dV}{dt}=I_{\mathrm{ext}}
-\overline g_{\mathrm{Na}}m^3h(V-E_{\mathrm{Na}})
-\overline g_{\mathrm{K}}n^4(V-E_{\mathrm{K}})
-g_L(V-E_L).
$$

Each gate $q\in\{m,h,n\}$ evolves according to voltage-dependent opening and closing rates,

$$
\frac{dq}{dt}=\alpha_q(V)(1-q)-\beta_q(V)q.
$$

Here $m$ and $h$ describe sodium activation and inactivation, while $n$ describes potassium activation in the classical model. If conductances are specified per membrane area, capacitance and current must also be specified per area. Do not mix a current density with the total capacitance used in the LIF example.

### 2.6.1 Biological foundations of the Hodgkin–Huxley model

An action potential is a transient change in membrane voltage generated by time-dependent ionic currents. Following an applied stimulus, membrane voltage may rise sharply, overshoot zero, repolarize, and briefly fall below its resting value. Rather than prescribing this waveform, the Hodgkin–Huxley (HH) model explains how sodium and potassium channel kinetics generate it. The classical theory was established using electrophysiological measurements of the squid giant axon [[2]](#models-ref-2). Applied membrane current is the controlled input; membrane voltage, ion currents, and channel states are observable or inferred responses. A rate-only description may reproduce spike counts but cannot explain the ionic origin of a spike waveform.

```{figure} ../assets/ch2-hh-slides/slide-10.webp
:label: fig-ch2-hh-slide-10
:alt: Membrane-voltage action-potential waveform
:width: 90%

**Action-potential dynamics.** Depolarization, repolarization, and recovery reflect ionic currents with distinct voltage-dependent kinetics.
```

#### Ionic concentration gradients and equilibrium potentials

A cell membrane separates fluids with unequal intracellular and extracellular ionic concentrations. Ion pumps and other energy-dependent transport processes help maintain these gradients, while ion channels provide pathways through which ions move in response to electrochemical driving forces. For a single ion species, the electrical and chemical contributions balance at its Nernst equilibrium potential:

$$
E_x=\frac{k_BT}{z_x e}\ln\left(\frac{[x]_{\mathrm{out}}}{[x]_{\mathrm{in}}}\right)
=\frac{RT}{z_x F}\ln\left(\frac{[x]_{\mathrm{out}}}{[x]_{\mathrm{in}}}\right).
$$

Here \(T\) is absolute temperature, \(z_x\) is ionic valence, and \(k_B\), \(e\), \(R\), and \(F\) are the Boltzmann constant, elementary charge, gas constant, and Faraday constant. The voltage convention is intracellular relative to extracellular potential. Consequently, both the sign of the ion's charge and the concentration ratio determine the equilibrium voltage.

For a representative mammalian potassium example at \(37^\circ\mathrm C\), the intracellular and extracellular concentrations are 150 mM and 6 mM. Using \(RT/F\approx26.7\) mV gives

$$
E_K=(26.7\ \mathrm{mV})\ln(6/150)\approx -86.0\ \mathrm{mV}.
$$

This value is the equilibrium potential of potassium under the stated assumptions, not the resting potential of the whole neuron. The latter depends on several permeant species. Likewise, example mammalian ion concentrations should not be substituted into the classical squid-axon parameter set, which uses different experimental reference conditions.

```{figure} ../assets/ch2-hh-slides/slide-22.webp
:label: fig-ch2-hh-slide-22
:alt: Comparison of ionic equilibrium potentials from different concentration ratios
:width: 90%

**Ionic equilibrium potentials.** Sodium, potassium, calcium, and chloride have different concentration ratios and valences; concentration units must be made consistent before using the Nernst equation.
```

#### The membrane equivalent circuit

The lipid membrane separates electric charge and acts as a capacitance \(C_m\). Ionic channels are represented by parallel conductance branches, each with an associated reversal voltage \(E_x\). The reversal-voltage source models the electrochemical driving force maintained by the underlying ionic gradients; it is not a physical battery or a direct representation of the instantaneous ion-pump current. Under an outward-positive convention, an ionic branch carries current

$$
I_x(t)=g_x(V,t)(V-E_x).
$$

A leak branch has an approximately constant conductance \(g_L\). In contrast, sodium and potassium channel conductances vary with membrane voltage and internal gate states. The HH approximation writes

$$
g_{\mathrm{Na}}(V,t)=\overline g_{\mathrm{Na}}m^3h,\qquad
g_{\mathrm K}(V,t)=\overline g_{\mathrm K}n^4.
$$

The maximal conductances are \(\overline g_{\mathrm{Na}}\) and \(\overline g_{\mathrm K}\), while \(m\), \(h\), and \(n\) are dimensionless gating variables between zero and one. Thus, a channel pathway differs from a fixed resistor: its instantaneous conductance changes as gating variables respond to voltage.

```{figure} ../assets/ch2-hh-slides/slide-39.webp
:label: fig-ch2-hh-slide-39
:alt: Conductance-based membrane circuit with voltage-dependent ionic channels
:width: 90%

**Voltage-dependent conductances.** Sodium and potassium current pathways vary with the membrane's electrical state rather than behaving as fixed resistors.
```

#### Deriving the membrane equation

The injected stimulus current, \(I_{\mathrm{ext}}(t)\), is distributed among capacitive and ionic currents. Kirchhoff's current law therefore gives

$$
I_{\mathrm{ext}}=I_C+I_{\mathrm{Na}}+I_{\mathrm K}+I_L,\qquad
I_C=C_m\frac{dV}{dt}.
$$

Combining current conservation with the ionic driving forces yields

$$
C_m\frac{dV}{dt}=I_{\mathrm{ext}}
-\overline g_{\mathrm{Na}}m^3h(V-E_{\mathrm{Na}})
-\overline g_{\mathrm K}n^4(V-E_{\mathrm K})
-g_L(V-E_L).
$$

Under this convention, a positive applied current drives depolarization, while positive ionic current is outward. An inward sodium current has a negative value in the ionic-current convention and can accelerate membrane depolarization. Potassium efflux generally opposes depolarization and supports recovery. The membrane capacitor integrates the imbalance between applied and ionic currents. If a model expresses ionic currents per unit membrane area, its capacitance and conductances must also be expressed per area; total-cell and area-normalized quantities cannot be mixed.

```{figure} ../assets/ch2-hh-slides/slide-45.webp
:label: fig-ch2-hh-slide-45
:alt: Kirchhoff current balance in the Hodgkin–Huxley equivalent circuit
:width: 90%

**Current balance at the membrane.** The applied current is partitioned into capacitor charging and sodium, potassium, and leak currents.
```

#### The three voltage-dependent gating processes

The voltage equation is coupled to three additional state equations describing ion-channel gating. Sodium activation \(m\) responds rapidly to depolarization and increases sodium conductance through the factor \(m^3\). Sodium inactivation \(h\) decreases channel availability following depolarization. Potassium activation \(n\) responds more slowly and increases potassium conductance through \(n^4\). In the classical HH model, each gate \(q\in\{m,h,n\}\) follows voltage-dependent opening and closing rates:

$$
\frac{dq}{dt}=\alpha_q(V)(1-q)-\beta_q(V)q.
$$

For fixed voltage, the corresponding equilibrium gate value and time constant are

$$
q_\infty(V)=\frac{\alpha_q(V)}{\alpha_q(V)+\beta_q(V)},\qquad
\tau_q(V)=\frac{1}{\alpha_q(V)+\beta_q(V)},\qquad
\frac{dq}{dt}=\frac{q_\infty(V)-q}{\tau_q(V)}.
$$

The equilibrium value describes the gate state approached at a given voltage, while the time constant describes the speed of approach. Rapid sodium activation creates positive feedback during the rising phase of an action potential. Sodium inactivation and delayed potassium activation reduce the inward drive and promote repolarization. Recovery of these states influences the response to subsequent stimuli. The spike arises from the coupled equations themselves; unlike the LIF model, classical HH does not require an imposed spike threshold and reset.

```{figure} ../assets/ch2-hh-slides/slide-47.webp
:label: fig-ch2-hh-slide-47
:alt: Hodgkin–Huxley gating variables for sodium and potassium channels
:width: 90%

**Sodium and potassium channel gating.** The historical lecture figure contains an error in its sodium-inactivation equation: its closing-rate factor should be \(\beta_h(V)h\), not \(\beta_m(V)h\). The equations in this chapter use the corrected form.
```

#### Model responses and scope

The timing and shape of an HH action potential depend on applied current, maximal conductances, reversal potentials, initial gate states, temperature, and numerical integration accuracy. These quantities must be specified before results from different simulations or biological preparations can be compared. The following sections introduce a consistent classical squid-axon parameter set and a controlled experiment removing sodium conductance. Such an ablation establishes the role of sodium current in that particular numerical model, rather than proving that all biological neurons respond identically.

```{figure} ../assets/ch2-hh-slides/slide-50.webp
:label: fig-ch2-hh-slide-50
:alt: Example action-potential trace from a Hodgkin–Huxley-type model
:width: 90%

**Emergent action-potential waveform.** The voltage response results from coupled ionic conductances, rather than a predefined spike-shaped signal.
```

Conductance-based descriptions can be extended to interacting neurons in larger networks. For example, J. E. Fleming, E. Dunn, and M. M. Lowery, “Simulation of closed-loop deep brain stimulation control schemes for suppression of pathological beta oscillations in Parkinson’s disease,” *Front. Neurosci.*, vol. 14, Art. no. 166, 2020, doi: [10.3389/fnins.2020.00166](https://doi.org/10.3389/fnins.2020.00166), uses modified HH-type neurons in a cortical–basal ganglia network. Network-level oscillations and closed-loop stimulation outcomes require separate validation and should not be confused with the single-neuron squid-axon example.

```{figure} ../assets/ch2-hh-slides/slide-51.webp
:label: fig-ch2-hh-slide-51
:alt: Application of modified conductance-based neurons in a cortical–basal ganglia network
:width: 90%

**A network-level application.** Conductance-based neurons can form components of neural-circuit simulations, but network behavior depends on connectivity and further assumptions beyond the single-cell membrane equations.
```

The classical HH formulation makes ionic currents and channel-gating mechanisms interpretable, but its additional state variables and parameters increase numerical requirements. The standard sodium–potassium–leak model also omits numerous channel subtypes and neuronal compartments. To investigate propagation along axons or dendrites, a spatial cable model adds coupling between neighboring membrane segments. The single-compartment HH equations developed here primarily describe local membrane electrical dynamics.

### 2.6.2 A circuit with voltage-dependent conductances

The capacitor still stores membrane charge. The sodium, potassium, and leak branches conduct in parallel; each branch has an effective reversal-potential source. Now $g_{\mathrm{Na}}=\overline g_{\mathrm{Na}}m^3h$ and $g_{\mathrm K}=\overline g_{\mathrm K}n^4$ vary with voltage and time. A reversal source represents an electrochemical driving force. Ion pumps maintain concentration gradients over longer times; the ideal source is not a literal pump circuit. Positive ionic current below is outward, whereas positive applied current drives depolarization.

Sodium activation provides rapid positive feedback. Sodium inactivation and delayed potassium activation contribute to recovery. The action potential emerges from these dynamics: **there is no LIF-style threshold/reset rule**. Counting upward crossings of 0 mV is an analysis choice, not a mechanism that creates the waveform.

### 2.6.3 Complete classical parameters and gate rates

The [HH notebook](../notebooks/hodgkin_huxley.ipynb) implements a single compartment with the classical squid-axon kinetics at 6.3 °C, using the equations in the [Brian 2 reference implementation](https://brian2.readthedocs.io/en/stable/examples/compartmental.hodgkin_huxley_1952.html) with a shifted voltage origin [[2]](#models-ref-2). These are teaching parameters, not a fitted hippocampal neuron. The cortical parameter table in *Neuronal Dynamics* is a different parameterization.

| Quantity | Value | Units |
|---|---:|---|
| $C_m$ | 1 | µF/cm² |
| $\overline g_{\mathrm{Na}},\overline g_{\mathrm K},g_L$ | 120, 36, 0.3 | mS/cm² |
| $E_{\mathrm{Na}},E_{\mathrm K},E_L$ | 50, −77, −54.387 | mV |
| Applied current during 10–50 ms | 10 | µA/cm² |
| Initial $V$; integration step | −65; 0.01 | mV; ms |

For $V$ in mV, rate constants in ms$^{-1}$ are

$$
\begin{aligned}
\alpha_m&=\frac{0.1(V+40)}{1-e^{-(V+40)/10}}, &\beta_m&=4e^{-(V+65)/18},\\
\alpha_h&=0.07e^{-(V+65)/20}, &\beta_h&=\frac{1}{1+e^{-(V+35)/10}},\\
\alpha_n&=\frac{0.01(V+55)}{1-e^{-(V+55)/10}}, &\beta_n&=0.125e^{-(V+65)/80}.
\end{aligned}
$$

The apparent singularities at −40 and −55 mV have finite limits: $\alpha_m=1$ and $\alpha_n=0.1$ ms$^{-1}$. Evaluate these limits explicitly; do not allow a numerical `0/0`. At initialization set $q=\alpha_q/(\alpha_q+\beta_q)$. The notebook integrates all four states with fourth-order Runge–Kutta and no temperature rescaling. Brian's example uses resting voltage near 0 mV: converting it here requires shifting reversal potentials **and** rate-function arguments by −65 mV.

```{figure} ../assets/hh-course-dynamics.png
:label: fig-hh-course-dynamics
:alt: Separate HH panels for applied current, membrane voltage, sodium and potassium gates, and signed ionic current densities
:width: 100%

Original notebook output: applied current, action-potential waveform, gates, and outward-positive ionic currents. Negative sodium current is inward. Membrane voltage is not combined with event markers.
```

### 2.6.4 Worked experiment — remove sodium conductance

Run the definitions in [Laboratory 4](../notebooks/hodgkin_huxley.ipynb), then change one parameter:

```python
# simulate_hh is defined in Laboratory 4; units match the table above.
t, applied, state, ionic, events = simulate_hh(drive=10, g_na=120, g_k=36)
print("Upward 0 mV crossings (ms):", events)
# Rerun with g_na=0, drive=5, or dt=0.005. Predict before running.
```

The default gives crossings near 11.901, 26.823, and 41.472 ms. Setting $\overline g_{\mathrm{Na}}=0$ eliminates these crossings under the same drive. This isolates a mechanism in this model; it is not a universal description of every pharmacological experiment.

```{figure} ../assets/hh-course-ablation.png
:label: fig-hh-course-ablation
:alt: Voltage comparison for standard HH and sodium conductance removed, with a separate panel showing detected events
:width: 100%

Original controlled comparison with identical applied current. Events are detected from the waveform and shown in their own panel.
```

**Numerical checks.** The notebook checks near-rest stability without drive, bounded gates, finite singularity limits, sodium ablation, and time-step refinement. Halving the default step preserves event count and changes crossing times by less than 0.05 ms. Try larger steps deliberately: a curve that looks smooth is not sufficient evidence of numerical accuracy.

[Open the complete HH experiment in Colab](https://colab.research.google.com/github/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/blob/main/notebooks/hodgkin_huxley.ipynb), or {download}`download it <../notebooks/hodgkin_huxley.ipynb>`.


## Part III — Izhikevich Model

The third part shows how nonlinear voltage and a recovery variable can produce several firing patterns with fewer state variables than the classical HH model. Unlike the fully biophysical HH formulation, the Izhikevich model uses a phenomenological spike cutoff and reset, making it useful when reproducing spiking dynamics matters more than explicitly identifying individual ionic conductances.

## 2.7 The Izhikevich model

The Izhikevich model combines nonlinear voltage dynamics, a recovery variable, and an after-spike reset to reproduce diverse firing patterns [[3]](#models-ref-4).

### 2.7.1 Equations and reset

$$
\frac{dv}{dt}=0.04v^2+5v+140-u+I(t),
\qquad
\frac{du}{dt}=a(bv-u).
$$

When the spike reaches its peak cutoff,

$$
v\geq30\quad\Longrightarrow\quad
\text{record spike},\qquad v\leftarrow c,\qquad u\leftarrow u+d.
$$

Here $v$ represents membrane voltage, $u$ provides recovery feedback, and $I$ is input drive. The conventional coefficients give voltage and time mV and ms scales. This normalized formulation does **not** assign $I$ a universal pA calibration. The +30 mV cutoff marks the spike peak, not a fixed physiological spike-initiation threshold [[3]](#models-ref-4).

### 2.7.2 Parameters and firing patterns

| Parameter | Role |
|---|---|
| $a$ | Recovery rate; smaller values give slower recovery |
| $b$ | Coupling of subthreshold voltage to recovery |
| $c$ | Voltage reset after a spike |
| $d$ | Increment of recovery after a spike |

Example parameter sets from the original paper are [[3]](#models-ref-4):

| Firing pattern | $a$ | $b$ | $c$ | $d$ |
|---|---:|---:|---:|---:|
| Regular spiking | 0.02 | 0.2 | -65 | 8 |
| Fast spiking | 0.1 | 0.2 | -65 | 2 |
| Intrinsically bursting | 0.02 | 0.2 | -55 | 4 |

These are qualitative examples, not fitted parameters for a particular recorded cell. Unlike HH, this model does not explicitly track sodium and potassium gates.

### 2.7.3 Comparing the three main models

| Model | Continuous state variables | Spike treatment | Main limitation |
|---|---|---|---|
| **LIF** | Membrane voltage $V$ | Fixed threshold and reset; optional refractory timer | Does not generate an ionic action-potential waveform |
| **HH** | $V,m,h,n$ in the classical single-compartment model | Waveform emerges from ionic currents; no imposed reset | Requires channel kinetics, parameter calibration, and appropriate numerical resolution |
| **Izhikevich** | Voltage $v$ and recovery $u$ | Nonlinear upstroke followed by peak cutoff and reset | Firing-pattern similarity does not identify individual channel mechanisms |

The number of state equations is only one part of implementation cost. Compare numerical accuracy, time step, event handling, and measured runtime or energy before choosing a model for a neuromorphic system.

### Optional extension: adaptive exponential integrate-and-fire

The adaptive exponential integrate-and-fire model adds an exponential spike-initiation term and a recovery current [[4]](#models-ref-3):

$$
C_m\dot V=-g_L(V-E_L)+g_L\Delta_Te^{(V-V_T)/\Delta_T}-w+I,
\qquad
\tau_w\dot w=a(V-E_L)-w.
$$

On a chosen spike event, voltage is reset and $w$ is increased by a specified amount. $w$ is an adaptation current, $a$ a conductance, $\tau_w$ an adaptation time constant, and $\Delta_T$ a voltage scale. These parameters allow richer responses than a passive LIF model, but must be calibrated for the intended application.

## 2.8 Synaptic input and model validation

A current-based synapse prescribes a current waveform. A conductance-based synapse uses a term such as $g_{\mathrm{syn}}(t)(E_{\mathrm{syn}}-V)$ and therefore changes both current and effective membrane conductance. State which form you use, along with its time course, delay, units, and sign convention.

Before using a neuron model in a spatial network, test a zero-input baseline, a subthreshold input, a suprathreshold input, and the effect of a smaller time step. Compare quantities that matter to the task: firing rate, spike timing, adaptation, stability, latency, or hardware energy. Energy efficiency must be measured on the stated implementation; it cannot be inferred from the presence of spikes.

For the running LIF example, verify $\tau_m=20$ ms and $t_{\mathrm{cross}}\approx27.73$ ms analytically. Then compare the simulated interspike interval at 0.1 ms and 0.05 ms resolution. Agreement under refinement is more informative than an attractive voltage plot alone.

### Optional extension: a two-variable excitable system

Mallot introduces the FitzHugh–Nagumo system as a reduced description for studying excitation and recovery [[5]](#models-ref-5). One dimensionless form is

$$
\frac{dv}{ds}=v(a-v)(v-1)-w+j, \qquad
\frac{dw}{ds}=bv-\gamma w.
$$

Here $v$ is an excitation variable, $w$ is a recovery variable, $s$ is scaled time, $j$ is an applied drive, and $a$, $b$, and $\gamma$ are model parameters. These variables are dimensionless; they must not be inserted into the LIF notebook as mV, ms, or pA without defining a transformation. The curves $w=v(a-v)(v-1)+j$ and $w=(b/\gamma)v$, for nonzero $\gamma$, are the nullclines. Their intersections are equilibrium candidates. Stability requires analysis of the dynamics near an intersection, rather than merely finding a crossing.

This example adds a useful comparison: Hodgkin–Huxley describes explicit channel-gating variables; a two-variable reduction emphasizes excitation and recovery; LIF uses a passive voltage equation with discrete threshold/reset events. A reduced model can clarify qualitative behavior while leaving channel-specific questions unanswered. The present executable laboratory implements the four LIF/RC worked examples; no FitzHugh–Nagumo implementation is claimed here.

Begin the practical sequence with the [Computational Models of Neurons laboratory guide](computational-neuron-models-lab.md), then run Laboratory 1 before the Place Cell rate-model experiment.

## 2.9 Exercises

1. Compute the expected spike count and probability of at least one event for 50 Hz in a 2 ms bin.
2. For the LIF parameters above, explain why 100 pA does not produce sustained firing from reset.
3. Change capacitance to 400 pF while keeping conductance and current fixed. Which steady-state quantities remain the same, and which timing quantities change?
4. Explain the difference between a reset rule and a modeled action-potential waveform.
5. Choose a model for (a) occupancy-map uncertainty, (b) adaptation, and (c) sodium-channel dynamics. Defend each choice.

## References

(models-ref-1)=

[1] W. Gerstner, W. M. Kistler, R. Naud, and L. Paninski, *Neuronal Dynamics: From Single Neurons to Networks and Models of Cognition*. Cambridge, U.K.: Cambridge University Press, 2014, chs. 1–3 and 5–6. [Online]. Available: [Online textbook](https://neuronaldynamics.epfl.ch/online/).

(models-ref-2)=

[2] A. L. Hodgkin and A. F. Huxley, “A quantitative description of membrane current and its application to conduction and excitation in nerve,” *J. Physiol.*, vol. 117, no. 4, pp. 500–544, 1952, doi: [10.1113/jphysiol.1952.sp004764](https://pubmed.ncbi.nlm.nih.gov/12991237/).

(models-ref-4)=

[3] E. M. Izhikevich, “Simple model of spiking neurons,” *IEEE Trans. Neural Netw.*, vol. 14, no. 6, pp. 1569–1572, 2003, doi: [10.1109/TNN.2003.820440](https://pubmed.ncbi.nlm.nih.gov/18244602/).

(models-ref-3)=

[4] R. Brette and W. Gerstner, “Adaptive exponential integrate-and-fire model as an effective description of neuronal activity,” *J. Neurophysiol.*, vol. 94, no. 5, pp. 3637–3642, 2005, doi: [10.1152/jn.00686.2005](https://pubmed.ncbi.nlm.nih.gov/16014787/).

(models-ref-5)=

[5] H. A. Mallot, *Computational Neuroscience: A First Course*. Cham, Switzerland: Springer, 2013, sec. 1.3, doi: [10.1007/978-3-319-00861-5](https://link.springer.com/book/10.1007/978-3-319-00861-5). [Online]. Available: [Publisher](https://link.springer.com/book/10.1007/978-3-319-00861-5).


## Additional Reading Materials

Read *Neuronal Dynamics*, chs. 1–2 [[1]](#models-ref-1), for the transition from membrane circuit to ion-channel kinetics. Compare the original HH paper and the linked Brian implementation [[2]](#models-ref-2) with Laboratory 4, recording voltage origin, temperature, and density units before comparing curves. Read Izhikevich's original paper [[3]](#models-ref-4), especially its model equations and firing-pattern examples, for the third core model. The adaptive exponential model [[4]](#models-ref-3) and Mallot's reduced excitation-recovery discussion, sec. 1.3 [[5]](#models-ref-5), are optional extensions.
