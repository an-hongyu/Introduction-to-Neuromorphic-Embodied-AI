---
title: "Chapter 3 · Hebbian Learning and Synaptic Plasticity"
---

## 3.1 Learning objectives: changing connections through experience

The previous chapters introduced biological signaling and computational neuron dynamics. A network with fixed parameters can respond to input without learning. This chapter introduces rules that change connections according to activity, beginning with the organizing idea associated with Hebb [[1]](#hebb-ref-1).

By the end of this chapter, you should be able to:

- Explain how paired neural activity can increase the response to the same presynaptic stimulus.
- Write a local two-factor Hebbian update and compare potentiation and depression in four rate-threshold rules.
- Explain why unconstrained Hebbian growth can be unstable and how Oja's rule addresses it.
- Interpret a continuous rate-dependent learning threshold.
- Distinguish firing-rate plasticity from spike-timing-dependent plasticity (STDP), using a stated spike-time sign convention.
- Explain how a third factor can modulate a stored eligibility trace.

Hebb's proposal concerns strengthening a connection when presynaptic activity repeatedly contributes to postsynaptic activation. A simple correlation rule is one mathematical interpretation, not the complete original theory and not a universal rule for every synapse. Biological plasticity depends on cell type, signaling pathways, activity history, and experimental conditions [[2]](#hebb-ref-2).

## 3.2 A two-factor Hebbian rule

Let $x_i$ be presynaptic activity, $y_j$ postsynaptic activity, and $w_{ji}$ the weight **from input $i$ to output $j$**. For dimensionless activities sampled once per learning step, a simple rule is

$$
\Delta w_{ji}=\eta y_jx_i,
\qquad
w_{ji}\leftarrow w_{ji}+\Delta w_{ji}.
$$

$\eta$ is a learning-rate parameter. This is called a **two-factor** rule because the update depends on both presynaptic and postsynaptic activity. Locality means that the required variables are available at or near the synapse in the model; it does not mean that all needed biological mechanisms have been demonstrated.

**Worked example.** With $x_i=0.5$, $y_j=0.6$, and $\eta=0.01$, the increment is 0.003. A weight of 0.2 becomes 0.203. If either activity is zero, this particular rule gives no update. If activities carry physical units such as Hz, the learning coefficient must have corresponding units; do not reuse a dimensionless coefficient without specifying the normalization.

For vector activities, the same update is an outer product,

$$
\Delta\mathbf W=\eta\mathbf y\mathbf x^\top.
$$

If there are three inputs and two outputs, $\mathbf W$ has shape $2\times3$. Reversing this convention silently changes the interpretation of a connection matrix.

## 3.3 Biological potentiation and a computational learning rule

The [chemical transmission diagram in Chapter 1](01-neuroscience-background.md#fig-chemical-transmission) follows a presynaptic spike through calcium entry, transmitter release, and a graded postsynaptic response. Plasticity concerns how that input–response relationship changes with experience. Under matched test conditions, the same presynaptic input can subsequently evoke a larger or smaller response. A synaptic weight summarizes this effective influence without separately representing every release and receptor process [[2]](#hebb-ref-2).

Long-term potentiation (LTP) describes a persistent increase in synaptic efficacy under specified experimental protocols; long-term depression (LTD) describes a persistent decrease. A classic study demonstrated lasting potentiation in the rabbit dentate area following stimulation of the perforant path [[3]](#hebb-ref-3). These observations motivate plasticity models, but “LTP,” “Hebbian learning,” and “memory” are not interchangeable terms.

For example, a positive numerical weight update is not by itself an LTP experiment. It specifies no transmitter, receptor, induction protocol, or persistence mechanism. Conversely, synaptic changes can involve mechanisms that a scalar weight does not distinguish. Our goal is to make a useful model with an explicit scope and connect it to relevant evidence, not assign every line of code a unique biological mechanism.

### 3.3.1 What changes after a Hebbian pairing protocol?

```{figure} ../assets/hebb-course/hebbian-pairing-protocol.png
:label: fig-hebbian-pairing-protocol
:alt: Original three-stage pairing schematic: a presynaptic test spike evokes an EPSP of amplitude x, both neurons are active during pairing, and the same test input later evokes a larger EPSP of amplitude y without a postsynaptic spike.
:width: 100%

**A test–pair–test comparison of synaptic efficacy.** Original course illustration [[4]](#hebb-ref-8). The waveforms are a qualitative teaching schematic, not measured results from this book.
```

The three rows separate the initial response, the period of coactivity, and the later test. At the top, one presynaptic spike produces a small excitatory postsynaptic potential (EPSP), labeled $x$, that remains below the firing threshold. In the middle, presynaptic and postsynaptic spikes occur during the same training episode; the schematic does not specify exact spike coincidence or a complete induction protocol. At the bottom, the same test input produces the larger response labeled $y$, while the postsynaptic neuron still does not fire. The comparison therefore concerns the amplitude of the response to a controlled input, rather than the number of spikes produced during training. Here $x$ and $y$ label EPSP amplitudes, whereas $x_i$ and $y_j$ in Section 3.2 denote the activities used by the learning rule. The source's $W_{ij}$ denotes the illustrated connection; this chapter consistently writes the weight from input $i$ to output $j$ as $w_{ji}$.

To interpret a larger test response as a lasting synaptic change, the induction and test conditions, recording site, baseline stability, and duration of persistence must be specified. A larger EPSP by itself does not identify the underlying receptor or release mechanism; simultaneous voltage summation and altered intrinsic excitability also need suitable controls.

### 3.3.2 Four rate-threshold variants of Hebbian plasticity

```{figure} ../assets/hebb-course/four-hebbian-threshold-rules.png
:label: fig-hebbian-threshold-rules
:alt: Four original quadrant diagrams with presynaptic rate on the horizontal axis and postsynaptic rate on the vertical axis: light gray marks LTP, dark gray marks LTD, and white marks no update.
:width: 88%

**Four alternatives for rate-dependent plasticity.** Original four-panel image embedded in the course materials [[4]](#hebb-ref-8). Light gray denotes potentiation, dark gray denotes depression, and white denotes no modeled update. Related rate-rule examples are discussed by Miller [[5]](#hebb-ref-9), ch. 8.
```

Each panel places the presynaptic firing rate on the horizontal axis and the postsynaptic rate on the vertical axis. The dotted lines mark the threshold $r_T$, dividing activity into *high* rates above the threshold and *low* rates at or below it. All four rules potentiate high/high activity and leave low/low activity unchanged. They differ in which mismatched activity states cause depression, as summarized below. These are alternative definitions of the learning rule, with different consequences for which inputs are retained.

| Presynaptic / postsynaptic activity | Rule 1 | Rule 2 | Rule 3 | Rule 4 |
|---|---|---|---|---|
| High / high | LTP | LTP | LTP | LTP |
| High / low | No update | LTD | LTD | No update |
| Low / high | No update | LTD | No update | LTD |
| Low / low | No update | No update | No update | No update |

For **Rule 1**, a continuous-time illustrative gate is

$$
\tau_w\frac{dw_{ji}}{dt}=
H(r_{\mathrm{pre}}-r_T)\,
H(r_{\mathrm{post}}-r_T),
$$

where $H(z)=1$ for $z>0$ and $H(z)=0$ for $z\leq0$. Here $w_{ji}$ is a dimensionless weight and $\tau_w$ sets an update time scale. The choice at exactly $r_T$ is a modeling convention. The rule ignores spike ordering and gives no depression. Rules 2–4 instead prescribe depression for different mismatched activity states.

These rate-threshold diagrams are simple phenomenological descriptions of activity-dependent strengthening and weakening. They should not be interpreted as universally applicable biological induction protocols.

## 3.4 Correlation, covariance, and uncontrolled growth

With nonnegative $x_i$ and $y_j$, the basic rule only increases active weights. If $y_j$ is itself driven by those weights, positive feedback can make them grow without bound. Setting a smaller learning rate slows growth but does not provide a general stability guarantee.

A covariance-style alternative uses deviations from running mean activity:

$$
\Delta w_{ji}=\eta(y_j-\overline y_j)(x_i-\overline x_i).
$$

This distinguishes above- and below-average activity in the model. It can produce positive or negative updates; it also requires a definition of how means are estimated and on what time scale. A negative update to an excitatory weight means weakening that weight, not automatically converting it into a biologically inhibitory synapse.

Several constraints are possible: bounded weights, decay, normalization, competition, and homeostatic regulation. Each changes the learning dynamics. A model should name the constraint and test its effect rather than add it invisibly when weights become numerically inconvenient [[2]](#hebb-ref-2).

### 3.4.1 A continuous rule with a postsynaptic rate threshold

```{figure} ../assets/hebb-course/rate-threshold-plasticity.png
:label: fig-hebbian-continuous-threshold
:alt: Original continuous plasticity curve: zero update at zero postsynaptic rate, negative updates between zero and 15 Hz, zero at 15 Hz, and positive updates above 15 Hz for fixed positive presynaptic activity.
:width: 88%

**A continuous transition between depression and potentiation.** Original course image [[4]](#hebb-ref-8), with an illustrative threshold of 15 Hz. The plotted vertical magnitude is a scaled model quantity. See also Miller [[5]](#hebb-ref-9), ch. 8.
```

The curved line replaces an abrupt choice between activity states with an update that varies smoothly with the postsynaptic firing rate. For a fixed positive presynaptic rate, the curve begins at zero, becomes negative at low but nonzero postsynaptic rates, and crosses zero again at the 15 Hz threshold. Beyond that threshold, increasing postsynaptic activity strengthens the connection. The gray region identifies the range associated with depression, but the boundary at zero activity still gives no change. Presynaptic activity scales the magnitude of this curve; an inactive input receives no update. This is a phenomenological rate rule, and its vertical scale does not specify a measured biological change per second.

To express the model with explicit units, normalize firing rates using a declared reference $r_0>0$: $\rho_{\mathrm{pre}}=r_{\mathrm{pre}}/r_0$, $\rho_{\mathrm{post}}=r_{\mathrm{post}}/r_0$, and $\rho_T=r_T/r_0$. A dimensionally consistent rule with the illustrated shape is

$$
\tau_w\frac{dw_{ji}}{dt} =
\rho_{\mathrm{pre}}\,\rho_{\mathrm{post}}
(\rho_{\mathrm{post}}-\rho_T).
$$

Here $w_{ji}$ and the normalized rates are dimensionless, and $\tau_w$ has units of time. The source labels the same effective connection by $W_{ij}$; the chapter's index order remains $w_{ji}$. With $\rho_{\mathrm{pre}}>0$ and $\rho_T>0$, the postsynaptic factors determine the sign and the two zero crossings:

| Condition (assuming $\rho_{\mathrm{pre}}>0$, $\rho_T>0$) | Weight change |
|---|---|
| $\rho_{\mathrm{post}}=0$ | No change |
| $0<\rho_{\mathrm{post}}<\rho_T$ | Depression (LTD in this teaching rule) |
| $\rho_{\mathrm{post}}=\rho_T$ | No change |
| $\rho_{\mathrm{post}}>\rho_T$ | Potentiation (LTP in this teaching rule) |

When $\rho_{\mathrm{pre}}=0$, every case instead gives zero change. A depression branch alone does not guarantee bounded learning: if both activities remain above threshold, the connection can continue to strengthen. The model still needs a declared constraint or additional adaptive mechanism when stability is required.

**Worked comparison.** Set $r_0=10$ Hz, $r_{\mathrm{pre}}=10$ Hz, $r_T=15$ Hz, and $\tau_w=10$ s. At $r_{\mathrm{post}}=5$ Hz, the right-hand side is $(1)(0.5)(0.5-1.5)=-0.5$, giving $dw/dt=-0.05\,\mathrm{s}^{-1}$. At $r_{\mathrm{post}}=20$ Hz, it is $(1)(2)(2-1.5)=1$, giving $dw/dt=+0.10\,\mathrm{s}^{-1}$. These are chosen normalized teaching values, not measured plasticity rates.

## 3.5 Oja's rule: learning with a stabilizing term

For a single linear output $y=\mathbf w^\top\mathbf x$, Oja's rule adds activity-dependent normalization [[6]](#hebb-ref-4):

$$
\Delta\mathbf w=\eta y(\mathbf x-y\mathbf w).
$$

The first term is Hebbian; the second opposes growth along the current weight vector. With suitably small learning steps and appropriate assumptions on stationary, zero-mean inputs, the rule is related to learning a principal direction of the input covariance. This does not mean that any nonlinear spiking circuit using an Oja-like term is guaranteed to perform principal-component analysis.

**Worked example.** Let $\mathbf x=(1,0)$ and $\mathbf w=(0.6,0.8)$. Then $y=0.6$. At $\eta=0.1$, $\Delta\mathbf w=(0.0384,-0.0288)$. The new weight vector is $(0.6384,0.7712)$. Its norm remains near one for this small step, but discrete updates do not enforce exact normalization at every iteration.

## 3.6 Spike-timing-dependent plasticity

```{figure} ../assets/hebb-course/stdp-timing-window.jpeg
:label: fig-hebbian-stdp-ordering
:alt: Original STDP illustration with a presynaptic red spike preceding a postsynaptic green spike and a relative weight-change plot whose negative horizontal values represent pre-before-post timing and potentiation.
:width: 88%

**Timing-dependent changes in synaptic efficacy.** Original image embedded in the course materials [[4]](#hebb-ref-8). The timing window is schematically redrawn after Bi and Poo [[7]](#hebb-ref-5); the source credited by the course describes changes after repeated spike pairings [[8]](#hebb-ref-10), Fig. 1. Its horizontal coordinate is presynaptic time minus postsynaptic time.
```

The red and green traces show a presynaptic spike followed by a postsynaptic spike. In the lower plot, this ordering lies to the left of zero and is associated with a positive relative change in synaptic efficacy. Reversing the order moves the timing difference to the right and is associated with depression. The points and curve describe the outcome of a repeated-pairing protocol, rather than the effect of one isolated spike pair. **Spike-timing-dependent plasticity (STDP)** therefore introduces information about temporal order that average firing rates alone cannot retain. Bi and Poo demonstrated this timing dependence in cultured hippocampal neurons, while also showing that the effects depend on initial synaptic strength and postsynaptic cell type [[7]](#hebb-ref-5).

The original image labels the presynaptic neuron $j$ and the postsynaptic neuron $i$, so its horizontal coordinate is $s=t_{\mathrm{pre}}-t_{\mathrm{post}}$. For the equations below, this chapter retains input $i$, output $j$, and weight $w_{ji}$, and defines the timing difference in the opposite direction:

$$
\Delta t=t_{\mathrm{post}}-t_{\mathrm{pre}}=-s.
$$

Thus the potentiating pre-before-post sequence appears at negative $s$ in the source image and positive $\Delta t$ in the chapter's equations. This conversion changes the notation while preserving the physiological ordering. An illustrative update for a single spike pair is

$$
\Delta w=
\begin{cases}
 A_+e^{-\Delta t/\tau_+}, & \Delta t>0,\\
 -A_-e^{\Delta t/\tau_-}, & \Delta t<0,\\
 0, & \Delta t=0.
\end{cases}
$$

Here $A_+$ and $A_-$ set update magnitudes; $\tau_+$ and $\tau_-$ set time scales. The zero-lag value is an explicit convention in this teaching model. The sign convention matters: a presynaptic spike followed 10 ms later by a postsynaptic spike has $\Delta t=+10$ ms.

For $A_+=0.01$ and $\tau_+=20$ ms, that pair produces $\Delta w\approx0.00607$. A postsynaptic spike occurring first gives a negative timing difference and uses the depression branch. This absolute, single-pair update cannot be read directly from the image's relative change $\Delta w/w$ after repeated pairings. A complete implementation must also state how pairs are selected, how repeated spikes are handled, and how weights are bounded. This exponential window is a phenomenological approximation, not a fit to every synapse.

Biological STDP windows may differ in shape, polarity, and cell-type dependence; the sign convention and model parameters must be specified independently of the diagram.

## 3.7 Eligibility traces and a third factor

A reward may arrive after the neural events that should receive credit. A **three-factor** learning rule can retain a local eligibility state and modulate its effect with another signal [[9]](#hebb-ref-6):

$$
\tau_e\frac{de_{ji}}{dt}=-e_{ji}+f\!\left(x_i,y_j\right),
\qquad
\frac{dw_{ji}}{dt}=\eta M(t)e_{ji}(t).
$$

$e_{ji}$ is an eligibility trace; $\tau_e$ is its decay time constant; $f$ forms local coactivity; and $M(t)$ is a modulatory signal. Here $f$ and $e$ share units, and $\eta$ must make the weight derivative dimensionally consistent. The modulator might represent a reward-related quantity in a chosen algorithm; it is not automatically identical to a measured dopamine signal.

If a trace is set to 1 at $t=0$ and receives no further input, it follows $e(t)=e^{-t/\tau_e}$. With $\tau_e=0.5$ s, a reward arriving 0.5 s later encounters a trace of approximately $e(0.5)=e^{-1}=0.368$. A much later reward has less effect under this chosen decay law.

**Worked example — how does delayed reward actually change the weight?** To make the second differential equation calculable, suppose $e$ and $M$ are dimensionless, $\eta=0.1\ \mathrm{s}^{-1}$, and the reward-related modulator is $M(t)=1$ from $t=0.5$ to $0.6$ s and zero otherwise. The trace **continues to decay** throughout the 0.1 s reward pulse:

$$
\begin{aligned}
\Delta w
&=\int_{0.5}^{0.6}\eta M(t)e(t)\,dt\\
&=(0.1\ \mathrm{s}^{-1})\int_{0.5\ \mathrm{s}}^{0.6\ \mathrm{s}}
e^{-t/(0.5\ \mathrm{s})}\,dt\\
&=0.05\,(e^{-1}-e^{-1.2})\\
&\approx\boxed{0.00333}.
\end{aligned}
$$

For a pulse of the **same strength and duration delivered immediately** from 0 to 0.1 s, the corresponding result is $\Delta w=0.05(1-e^{-0.2})\approx0.00906$. Delaying this pulse therefore reduces the update in this example. A single instantaneous reward value $M(0.5)$, without a defined duration or impulse area, is **not sufficient** to calculate a finite weight change from $dw/dt$. These numbers describe a chosen credit-assignment mechanism, not a measured dopamine-to-weight conversion.

**Worked weight update.** Suppose the reward signal is $M=1$ for 0.1 s, beginning when the trace has decayed to $e^{-1}\approx0.368$. Choose dimensionless weights and trace, with $\eta=0.1\,\mathrm{s}^{-1}$. With no further coactivity, the trace continues to decay during the reward, giving

$$
\Delta w=\eta\int_0^{0.1}e^{-1}e^{-t/0.5}\,dt
=0.1(0.368)(0.5)(1-e^{-0.2})
\approx0.00333.
$$

An initial weight of 0.5 therefore increases to approximately 0.50333. Without the modulatory signal ($M=0$), the weight stays unchanged even while the trace is present. These are chosen teaching values.

## 3.8 Worked example: association, partial cues, and interference

Consider three input features and two output labels. During an explicitly supplied pairing phase, present

$$
\mathbf x^{(1)}=(1,1,0)^\top,\quad\mathbf y^{(1)}=(1,0)^\top,
\qquad
\mathbf x^{(2)}=(0,1,1)^\top,\quad\mathbf y^{(2)}=(0,1)^\top.
$$

Starting with zero weights, eight repetitions of both pairs at $\eta=0.1$ give

$$
\mathbf W=
\begin{bmatrix}
0.8&0.8&0\\
0&0.8&0.8
\end{bmatrix}.
$$

```python
import numpy as np
patterns = np.array([[1., 1., 0.], [0., 1., 1.]])
paired_outputs = np.eye(2)
weights = np.zeros((2, 3))
for _ in range(8):
    for x, y in zip(patterns, paired_outputs):
        weights += 0.1 * np.outer(y, x)
for cue in ([1., 0., 0.], [0., 0., 1.], [0., 1., 0.]):
    print(cue, "->", weights @ np.array(cue))
```

The first two partial cues produce output scores $(0.8,0)$ and $(0,0.8)$. The shared feature produces $(0.8,0.8)$ and is ambiguous. The scores are not calibrated probabilities, and a tie-breaking decision would be an additional rule.

The output patterns are supplied during pairing. This is a controlled associative-memory demonstration, not evidence that an autonomous agent discovered the labels, learned a navigation policy, or consolidated a biological memory. The [Hebbian learning notebook](../notebooks/hebbian_learning.ipynb) reproduces the matrix and plots both partial-cue responses and the illustrative STDP window.

```{figure} ../assets/hebbian-learning.png
:label: fig-hebbian-learning
:alt: Learned association matrix, partial-cue output scores including an ambiguous shared cue, and a synthetic STDP learning window
:width: 100%

A bounded-duration teaching experiment: paired-pattern outer-product learning, partial-cue recall, and a separately illustrated STDP rule. The STDP window does not train the matrix shown in the first panel.
```

### 3.8.1 Course case — a visual cue acquires a motor response

Use a red visual cue as the conditioned stimulus (CS) and vibration as the unconditioned stimulus (US). Before training, US alone drives the output; CS alone does not. Pair them, freeze learning, then probe CS alone. This course variant is motivated by associative robotic learning [[10]](#hebb-ref-7). The published system uses different visual processing, network details, and hardware; our small example is not its reproduction.

Let $x,u\in\{0,1\}$ denote detected CS and US, $w$ the CS weight, and $y=\mathbf1[wx+u>0.5]$ a trial-level teaching response. Choose a **bounded coactivity rule**:

$$
w_{k+1}=w_k+\eta x_k y_k(1-w_k),\qquad 0\leq\eta\leq1.
$$

All variables here are dimensionless. This is a chosen saturation rule, not Oja's rule or STDP. During paired trials $x=y=1$, so $w_k=1-(1-w_0)(1-\eta)^k$. With $w_0=0.05$, $\eta=0.1$, and 12 pairings, $w_{12}\approx0.73169$. Nonoverlapping CS and US presentations leave the weight unchanged in the default unpaired control because isolated CS never crosses the teaching threshold.

```python
# Standalone trial-level calculation; no simulator required.
w, eta = 0.05, 0.1
for _ in range(12):
    cs, us = 1.0, 1.0
    response = float(w * cs + us > 0.5)
    w += eta * cs * response * (1 - w)
print(w)  # 0.73169194034305
```

A separate LIF readout receives $I=50+200(wx+u)$ pA. CS alone therefore supplies 60 pA before learning and about 196.34 pA afterward. Use the Chapter 2 parameters and a fixed 500 ms probe; at least three events count as a response. Learning stays disabled throughout every probe. The trial-level variable $y$ trains the weight; the spiking readout evaluates its consequence. It does not retroactively supply spike-timing-dependent updates.

```{figure} ../assets/conditioning-course-learning.png
:label: fig-conditioning-learning
:alt: Paired, unpaired, and frozen learning weights and before versus after frozen-probe spike counts
:width: 100%

Original synthetic results. Both unpaired and frozen-learning controls retain the initial weight. A larger learned weight alone is insufficient: compare the held-out response conditions too.
```

[The paired-cue experiment in Lab 5](../notebooks/hebbian_learning.ipynb#paired-cue-conditioning) contains the complete training function, physical-unit LIF readout, and controls. Change learning rate, trial count, or initial weight. A larger initial weight can make CS effective before pairing and change the unpaired control; state these conditions when interpreting results. [Chapter 9](10-associative-learning-robot.md) turns this example into a staged robot experiment with separate sensing, learning, and behavioral evaluation.

## 3.9 Connecting spatial representations to behavior

A place-like population might provide context, an action population might describe a candidate movement, and a reward-related signal might modulate a local trace. This is a useful way to formulate a testable robot learning architecture. It still requires explicit action selection, weight constraints, exploration, and evaluation.

For example, test whether a robot can recall an association from a partial cue, whether unrelated associations interfere, whether the rule changes behavior after a goal moves, and whether the same behavior appears with learning disabled. Keep training experiences separate from held-out evaluation conditions. A weight heatmap alone demonstrates a parameter change; a controlled behavioral comparison is needed to establish a benefit to navigation.

Later SFN material will build on these ideas as a proposed research framework. Its rules, capacity, and consolidation behavior should be identified as hypotheses until evaluated; they should not be presented as consequences of Hebb's original proposal.

## 3.10 Exercises

1. Starting at $w=0.4$, compute ten updates with $x=y=1$ and $\eta=0.02$. Why does this rule need a growth constraint?
2. Derive the shape of $\mathbf y\mathbf x^\top$ for 36 inputs and 10 outputs.
3. Calculate the STDP update at $\Delta t=-10$ ms for $A_-=0.012$ and $\tau_-=20$ ms.
4. Explain why the shared cue in the association example cannot distinguish the two stored patterns.
5. Compare recall before learning, after learning, and after shuffling the supplied pairings.
6. Design a reward-delay experiment that separates an eligibility-trace model from an instantaneous two-factor rule.

**Figure sources.** The pairing schematic, four rate-threshold maps, continuous curve, and STDP illustration are supplied in the author's course materials [[4]](#hebb-ref-8). Miller [[5]](#hebb-ref-9) provides related background on rate-based plasticity; the STDP timing window is credited to Sjöström and Gerstner [[8]](#hebb-ref-10), following Bi and Poo [[7]](#hebb-ref-5).

## Additional Reading Materials

Read Hebb's original proposal [[1]](#hebb-ref-1) alongside the course lecture's pairing and threshold-rule illustrations [[4]](#hebb-ref-8). For further background on rate-based modeling, see Miller [[5]](#hebb-ref-9). Then compare the explicit stabilization in Oja [[6]](#hebb-ref-4), the experimental timing dependence in Bi and Poo [[7]](#hebb-ref-5), and the delayed modulation discussed in Gerstner et al. [[9]](#hebb-ref-6). Read the robot chapter [[10]](#hebb-ref-7) alongside our course variant and list the differences in cues, learning rule, and deployment.

## References

(hebb-ref-1)=

[1] D. O. Hebb, *The Organization of Behavior: A Neuropsychological Theory*. New York, NY, USA: Wiley, 1949. [Online]. Available: [Original-edition catalog record](https://wellcomecollection.org/works/g4sfzum4); [publisher's 2002 reissue](https://www.routledge.com/The-Organization-of-Behavior-A-Neuropsychological-Theory/Hebb/p/book/9780805843002).

(hebb-ref-2)=

[2] E. R. Kandel, J. H. Schwartz, T. M. Jessell, S. A. Siegelbaum, and A. J. Hudspeth, Eds., *Principles of Neural Science*, 5th ed. New York, NY, USA: McGraw-Hill, 2013, chs. 65–67. [Online]. Available: [Publisher](https://www.mheducation.com/highered/mhp/product/principles-neural-science-fifth-edition.html).

(hebb-ref-3)=

[3] T. V. P. Bliss and T. Lømo, “Long-lasting potentiation of synaptic transmission in the dentate area of the anaesthetized rabbit following stimulation of the perforant path,” *J. Physiol.*, vol. 232, no. 2, pp. 331–356, 1973, doi: [10.1113/jphysiol.1973.sp010273](https://pubmed.ncbi.nlm.nih.gov/4727084/).

(hebb-ref-8)=

[4] H. An, “Neuromorphic Robotic Systems: Computational Models of Neural Systems—Hebbian's Rule,” course lecture slides, Dept. Electr. Comput. Eng., Michigan Technological University, Houghton, MI, USA, n.d., slides 6–7 and 18–34.

(hebb-ref-9)=

[5] P. Miller, *An Introductory Course in Computational Neuroscience*. Cambridge, MA, USA: MIT Press, 2018, ch. 8. [Online]. Available: [Author's textbook resources](https://www.brandeis.edu/biology/faculty/millerp-research/textbook.html).

(hebb-ref-4)=

[6] E. Oja, “A simplified neuron model as a principal component analyzer,” *J. Math. Biol.*, vol. 15, no. 3, pp. 267–273, 1982, doi: [10.1007/BF00275687](https://pubmed.ncbi.nlm.nih.gov/7153672/).

(hebb-ref-5)=

[7] G.-Q. Bi and M.-M. Poo, “Synaptic modifications in cultured hippocampal neurons: Dependence on spike timing, synaptic strength, and postsynaptic cell type,” *J. Neurosci.*, vol. 18, no. 24, pp. 10464–10472, 1998, doi: [10.1523/JNEUROSCI.18-24-10464.1998](https://pubmed.ncbi.nlm.nih.gov/9852584/).

(hebb-ref-10)=

[8] J. Sjöström and W. Gerstner, “Spike-timing dependent plasticity,” *Scholarpedia*, vol. 5, no. 2, Art. no. 1362, 2010, doi: [10.4249/scholarpedia.1362](https://www.scholarpedia.org/article/Spike-timing_dependent_plasticity).

(hebb-ref-6)=

[9] W. Gerstner, M. Lehmann, V. Liakoni, D. Corneil, and J. Brea, “Eligibility traces and plasticity on behavioral time scales: Experimental support of neoHebbian three-factor learning rules,” *Front. Neural Circuits*, vol. 12, Art. no. 53, 2018, doi: [10.3389/fncir.2018.00053](https://pubmed.ncbi.nlm.nih.gov/30108488/).

(hebb-ref-7)=

[10] N. Zins, Y. Zhang, and H. An, “Implementation of Associative Memory Learning in Mobile Robots Using Neuromorphic Computing,” in *Neuromorphic Computing*, 2023, doi: [10.5772/intechopen.110364](https://www.intechopen.com/chapters/86265).
