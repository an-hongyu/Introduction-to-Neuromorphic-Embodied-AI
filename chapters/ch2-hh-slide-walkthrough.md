# Chapter 2 HH Lecture — Slide-by-Slide Read-Along

This companion reading is linked directly from **Part II** of [Chapter 2](03-computational-neuron-models.md). It follows **every page of the author's 58-slide HH lecture in its original order**, including the dated announcement, cumulative equation reveals, and backup slides. The explanations below describe what is visible or stated on each slide and connect it to the model; supplemental corrections are explicitly identified. This is a **slide-by-slide textual interpretation, not a claim that the full slide artwork is embedded in this page**. The original slide-image archive is maintained as a separate companion artifact.

**How to use this reading:** keep the original slides open and move one page at a time. For each page, first identify the image's input/output and physical meaning, then read the explanatory text; use the equations in [Chapter 2](03-computational-neuron-models.md) to check units and sign conventions. The lecture's repeated reveal slides are intentionally preserved rather than silently collapsed.

## A. Engineering and modeling context (slides 1–9)

### Slide 01 — Course title

The lecture belongs to *Neuromorphic Robotic Systems*, Topic 3. Connect the biophysical spike model to the larger goal of neuromorphic robotic computation.

### Slide 02 — Historical class announcement

This is a dated class logistics slide (no in-person class and a February quiz); it is **not** a scientific statement or a current assignment.

### Slide 03 — Original HH learning objectives

The guiding questions are the input current, output voltage, meaning of the biophysical components, the three gates $m,h,n$, and the accuracy-versus-computation tradeoff.

### Slide 04 — Resistors and the current–voltage question

The physical resistor motivates $I=V/R=gV$. In an ionic branch the correct driving voltage is $V-E_x$, not simply the transmembrane voltage $V$.

### Slide 05 — From device physics to an engineering model

The transistor and its $I$–$V$ characteristic demonstrate the chain physical device → measured characteristic → mathematical approximation. The HH model applies the same modeling discipline to a membrane.

### Slide 06 — Animal models

A photograph of a rat illustrates an experimental organism. An animal model provides observations against which computational hypotheses may be tested; it is not an electrical substitute for a neuron.

### Slide 07 — Animal model versus computational model

Compare the biological rat photograph with an input/output neural schematic. The latter is an abstraction aimed at predicting selected measurements, not recreating every biological feature.

### Slide 08 — Specify inputs, outputs, features, and validation

The morphology image and current-injection response motivate a design checklist: Which stimulus is controlled? Which electrophysiological responses are measured? How should a model be falsified?

### Slide 09 — Electrophysiological target

The recording sketch distinguishes imposed current pulses from voltage responses. Spike shape, latency, and subthreshold charging are different targets from spike count alone.

## B. Action potentials, membrane physiology, and Nernst potentials (slides 10–25)

### Slide 10 — What generates an action potential?

The membrane-voltage trace rises, overshoots, falls, and undershoots. Ask which ionic mechanisms explain each segment rather than merely plotting a fixed spike-shaped template.

### Slide 11 — Ion-channel origin of the waveform

The ion-channel membrane drawing introduces separate sodium and potassium conductances. Their voltage-dependent timing produces qualitatively different inward and outward current contributions.

### Slide 12 — Squid giant-axon experiments

The historical photograph accompanies the HH squid axon result. It establishes the experimental inspiration: voltage-dependent ionic currents inferred through electrophysiology, not a purely fitted curve.

### Slide 13 — Connect structure, ion pathways, and recording

The neuron anatomy, membrane-channel sketch, and electrode image emphasize three distinct scales: neural morphology, membrane transport, and electrical measurement.

### Slide 14 — Membrane compartments and concentration differences

The two-sided ion diagram shows why inside and outside cannot be treated as one solution. The concentration ratio provides chemical driving force; electrical balance requires charge and permeability.

### Slide 15 — Ion pumps maintain gradients

The concentration-flow drawing introduces pumps that use energy to maintain nonequilibrium ion distributions. The pump is not the same thing as a voltage-gated channel.

### Slide 16 — Sodium concentration example

The slide gives approximately 10 mM intracellular versus 145 mM extracellular sodium as an illustration. Higher external sodium makes $E_{Na}$ positive under inside-minus-outside convention.

### Slide 17 — Connect concentration gradient to voltage

The positive sodium equilibrium potential is illustrated as roughly +67 mV. This is an **equilibrium potential for sodium**, not a claim that the resting membrane potential is +67 mV.

### Slide 18 — Define the Nernst potential

At electrochemical equilibrium, net passive flux of one ion vanishes. The Nernst voltage depends on temperature, valence, and the concentration ratio.

### Slide 19 — Derive the Nernst formula

Read the diagram together with $E_x=(k_BT/z_xe)\ln(c_{out}/c_{in})$. Be explicit that the logarithm is dimensionless and the charge sign determines voltage polarity.

### Slide 20 — Potassium Nernst example, setup

The slide defines a potassium-specific use of the formula. Potassium usually has a high intracellular concentration, making the inside-relative equilibrium voltage negative.

### Slide 21 — Potassium Nernst example, numerical values

Insert potassium concentrations and absolute temperature in kelvin. Show how a negative logarithm appears when outside concentration is lower than inside.

### Slide 22 — Nernst values across ion species

The source table compares Na$^+$, K$^+$, Ca$^{2+}$ and Cl$^-$. Calcium uses charge +2; chloride's negative valence reverses the sign. These are example mammalian values, not the squid HH parameter set.

### Slide 23 — Passive ion channels

Ion channels permit ions to move under electrochemical driving force without directly spending ATP per ion. Their conductance and gating determine when that movement becomes appreciable.

### Slide 24 — Ion pumps versus ion channels

The paired comparison separates active gradient maintenance from passive channel conduction. The distinction is essential to interpret the voltage-source and conductance branches of the HH circuit.

### Slide 25 — Resting membrane voltage

Multiple channel species contribute simultaneously to a typical approximately −65 mV resting example. The value cannot generally be identified with one isolated Nernst potential.

## C. Building the HH equivalent circuit, step by step (slides 26–46)

### Slide 26 — First electrical analogy

The lecture asks how to represent ion gates with circuit elements. A branch's reversal potential supplies the electrochemical driving force and its conductance determines instantaneous current.

### Slide 27 — Equivalent source and resistor

The slide adds voltage-source and resistor symbols beside the membrane image. Read them as an **effective representation of one ionic branch**, not physical batteries installed by pumps.

### Slide 28 — Variable resistive channel

The resistor alone is insufficient: voltage-gated channels require conductances that change with state. The role of voltage sources remains distinct from channel opening.

### Slide 29 — Declare HH input

The current injection electrode and membrane circuit identify $I(t)$ as the experimental input. The current must be expressed consistently as density or total current with capacitance and conductance.

### Slide 30 — Map input to membrane network

The parallel electrical branches show current splitting into capacitive, sodium, potassium, and leak pathways. The measured $V_m(t)$ is shared across those branches.

### Slide 31 — Ion channel branches

The Na and K components represent passive flow down the electrochemical driving force at a given open state. **Opening** is voltage dependent, so the whole neuron remains nonlinear.

### Slide 32 — Two branches, distinct behavior

Although both ionic currents use conductance times driving force, sodium activation/inactivation and potassium activation do not share the same kinetics.

### Slide 33 — From pumps to effective reversal sources

The title introduces a pedagogical mapping: pumps maintain gradients, and Nernst potentials act as fixed sources over short simulations. Do not interpret a voltage source as the direct instantaneous pump current.

### Slide 34 — Define the voltage output

The circuit readout $V_m(t)$ is the potential inside relative to outside. The action potential is a *time-varying voltage*, unlike a model's imposed spike counter.

### Slide 35 — Mark the two voltage reference sides

Inside/outside labels fix the sign convention. Without a common polarity reference, the current terms and reversal potentials can be interpreted backward.

### Slide 36 — Collect the model components

The full circuit contains the input source, membrane capacitor, leak, and sodium/potassium branches. Identify each element by its biological interpretation.

### Slide 37 — One electrical element per modeled mechanism

The slide states the equivalent-circuit principle. Modeling requires approximations: a single compartment does not capture dendritic cable effects or multiple channel subtypes.

### Slide 38 — Membrane as a capacitor

Read $I_C=C_m\,dV/dt$. A nonzero current can change voltage even before any action potential occurs.

### Slide 39 — Channels as time- and voltage-dependent conductance

Unlike a fixed resistor, the sodium and potassium conductances depend on gates that are dynamic functions of membrane voltage.

### Slide 40 — Equilibrium voltages for ionic branches

Each branch combines a conductance with an effective reversal voltage. The correct branch current is $I_x=g_x(V-E_x)$ under the stated outward-positive convention.

### Slide 41 — Applied stimulus current

The incremental reveal highlights $I(t)$. This is the source of externally imposed charge flow, not the same term as membrane capacitance current.

### Slide 42 — Capacitive branch current

The circuit reveal introduces $I_C=C_m\,dV/dt$. The capacitor is necessary for temporal integration of the difference between applied and ionic currents.

### Slide 43 — Ionic branch currents

The next reveal introduces the sum of ionic currents. $I_{ext}=I_C+\sum_xI_x$ is the Kirchhoff current balance at the membrane node.

### Slide 44 — Combine the full current balance

The equation evolves from a circuit statement to a differential equation. Show the sign choice explicitly before expanding Na, K, and leak terms.

### Slide 45 — State the membrane ODE

Collect $C_m\dot V=I_{ext}-I_{Na}-I_K-I_L$. The resting and spiking solutions emerge from the coupled conductance dynamics, not a prescribed reset.

### Slide 46 — Prepare to model variable ionic conductances

Voltage cannot be solved independently of channel states. The next slide therefore introduces additional differential equations.

## D. Gating variables, parameters, application, and backup (slides 47–58)

### Slide 47 — Three gates $m,h,n$

The lecture defines sodium activation $m$, sodium inactivation $h$, and potassium activation $n$. Their classic conductance factors are $m^3h$ and $n^4$.

### Slide 48 — HH parameter table, first view

Read capacitance, maximal conductances, reversal potentials and rate parameters together with their units and temperature. The textbook's executable laboratory declares its own consistent squid-axon parameter set.

### Slide 49 — HH parameter table, continued

Confirm initial gate states and the rate functions before integration. Compare voltage origin and units before copying constants between sources.

### Slide 50 — Example HH response

The plotted voltage waveform connects input stimulus to spike shape and recovery; the peaks emerge from nonlinear gating. The lecture links to an additional reference model.

### Slide 51 — Modified HH models in Parkinson's disease

The network diagram from Fleming et al. (2020) uses modified HH-type neurons in a cortical–basal-ganglia framework. This is a **published application example**, not the same numerical model as the single-cell squid-axon laboratory.

### Slide 52 — Closed-loop DBS application, continued

The subsequent figure continues the cited Parkinson's modeling example. Keep network-level pathological beta suppression and control experiments separate from the mechanism of one HH spike.

### Slide 53 — Strengths and limitations

HH models explicit Na/K membrane physics, but require many parameters, ODE integration, and appropriate time resolution. The classical three-current model omits many channel types and compartments.

### Slide 54 — End slide

This is an end marker in the original teaching deck, not a new scientific result.

### Slide 55 — Backup separator

This indicates that the following slides are supplementary material from the instructor's deck.

### Slide 56 — Blank backup page

No substantive visible lecture statement is present on this page. It is retained in the source slide archive for slide-number fidelity.

### Slide 57 — Backup: pumps versus channels

The backup repeats the active-transport versus passive-channel distinction, useful as a recap when interpreting the equivalent electrical sources.

### Slide 58 — Backup: HH model definition

The final slide summarizes HH as nonlinear differential equations describing excitation. Its wording is introductory: the standard single-compartment equations model *membrane electrical dynamics*, while propagation along an axon requires spatial coupling.

## Scientific caution and attribution

The slide images and their underlying source figures belong to the original course presentation and its credited third-party sources; reproducing the visuals publicly may require additional source-specific permission. The text above is an original pedagogical commentary, not a claim of permission to republish external figures. In particular, stock/watermarked images visible in the original presentation should not be published as new public image assets without appropriate licensing. For a mathematically validated HH simulation, use [Laboratory 4](../notebooks/hodgkin_huxley.ipynb) and the equations in [Chapter 2](03-computational-neuron-models.md).
