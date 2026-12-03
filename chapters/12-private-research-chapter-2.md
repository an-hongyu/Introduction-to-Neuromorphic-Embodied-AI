---
title: "Research Chapter 2 · Step-by-Step Forward–Backward LIF Networks"
---

# Research Chapter 2 · Step-by-Step LIF Learning

**Public foundational tutorial · 私人研究正文仍受保护**

This chapter starts with **one input neuron, one output LIF neuron, and one synaptic weight**. Each stage introduces one additional scientific question. The public examples below explain standard LIF dynamics and a deliberately simplified local learning baseline. They **do not disclose or reproduce** the unpublished backward-network experiments.

## The learning path

| Stage | Architecture | Scientific question |
|---|---|---|
| 1A | Input → Output | How does a single synaptic event trigger a LIF spike? |
| 1B | Input → Output | Can a direct local rule correct one missing target spike? |
| 1C | Input → Output + backward error cells | How can LIF cells represent signed error events? **Planned, private research** |
| 1D | Input → Output + eligibility trace | Can delayed error reach an earlier active synapse? **Planned** |
| 2 | Input → Hidden → Output | How does a hidden neuron receive useful learning feedback? **Planned** |
| 3 | Input → Hidden 1 → Hidden 2 → Output | How does error propagate through greater depth? **Planned** |

## Stage 1A — One input, one output

The forward architecture is:

\[
\boxed{x[k]\;\xrightarrow{\quad w\quad}\;\mathrm{LIF}\;\longrightarrow\;y[k]}
\]

One binary input neuron emits \(x[k]\in\{0,1\}\). A single trainable synapse has weight \(w\). The output LIF neuron emits \(y[k]\in\{0,1\}\).

### Step 1 — Synaptic current

For an input spike at time step \(k-1\), the current-based discrete LIF model is

\[
\boxed{I[k]=a_s I[k-1]+w\,x[k-1]},\qquad
a_s=\exp(-\Delta t/\tau_s).
\]

The factor \(a_s\) controls how quickly synaptic current decays. The term \(x[k-1]\) explicitly represents a **one-step synaptic delay**.

### Step 2 — Membrane integration

\[
\boxed{\widetilde V[k]=a_mV[k-1]+I[k]},\qquad
a_m=\exp(-\Delta t/\tau_m).
\]

Here \(\widetilde V[k]\) is the voltage *before* the spike/reset decision.

### Step 3 — Threshold and reset

Outside a refractory period,

\[
y[k]=
\begin{cases}
1,&\widetilde V[k]\ge\theta,\\
0,&\widetilde V[k]<\theta,
\end{cases}
\]

\[
V[k]=
\begin{cases}
0,&y[k]=1,\\
\widetilde V[k],&y[k]=0.
\end{cases}
\]

We use **reset to zero** here for consistency with the forward LIF convention of the private research model. For simplicity the teaching lab does not apply a refractory period.

### Step 4 — Calculate one trial by hand

Set \(\Delta t=1\,\mathrm{ms}\), \(\tau_s=7\,\mathrm{ms}\), \(\tau_m=15\,\mathrm{ms}\), \(\theta=1\), \(w=0.6\), and \(I[0]=V[0]=0\). Let \(x[0]=1\) and the remaining input bins equal zero.

\[
I[1]=a_s\cdot0+0.6\cdot1=0.6,
\]

\[
\widetilde V[1]=a_m\cdot0+0.6=0.6<1,
\qquad \boxed{y[1]=0}.
\]

The output **does not fire** at step 1. This is only an error when the training target requires a spike at this step.

## Stage 1B — One local learning update

### Step 5 — Define the target and the teaching error

Suppose the target is \(y^*[1]=1\). For this elementary example, define a **missing-spike-positive** error

\[
\boxed{m[1]=y^*[1]-y[1]=1-0=+1}.
\]

This teaching convention is the **opposite sign** from the private research chapter's filtered comparator \(e(t)=r_O(t)-r_T(t)\). Thus the two must not be interchanged when connecting to the private backward-network error rails.

### Step 6 — Change the one weight

For this one-spike example, with a learning rate \(\eta=0.7\), define the *baseline* correction

\[
\Delta w=\eta\,m[1]x[0]
=0.7\times1\times1=0.7.
\]

\[
\boxed{w_{\mathrm{new}}=0.6+0.7=1.3}.
\]

Restart the forward network from zero and present the same input spike:

\[
I[1]=\widetilde V[1]=1.3\ge1
\quad\Rightarrow\quad
\boxed{y[1]=1}.
\]

We corrected the **first target bin**. Because the synaptic current decays rather than disappearing immediately, **extra later output spikes must still be checked**. This toy result does not establish exact spike-timing learning or the benefits of a backward SNN.

### Step 7 — Interactive lab

Change the weight, threshold, or learning rate. The plot shows membrane potential *before reset*, and the table displays each discrete step. **Apply one learning update** implements precisely the simple baseline above, not the proposed parallel backward-SNN algorithm.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/research-chapter-2-stage1.html
:label: research-chapter-2-stage1
:class: research-stage1-playground
:title: Stage 1 single-synapse LIF experiment
:width: 100%
```

## Next research question — Why add a backward LIF network?

The one-synapse experiment computes \(m[1]\) directly; it does **not** use a backward LIF neuron. The next private experiment will investigate a two-rail backward error representation and a local eligibility trace,

\[
z[k]=a_z z[k-1]+x[k-1],
\]

to bridge delayed error events to earlier presynaptic activity. Then the architecture can expand to \(1\to1\to1\), where hidden-neuron credit assignment must be studied explicitly.

## Protected research manuscript

**The full Forward–Backward LIF architecture, unpublished error-propagation results, numerical experiments and research figures remain in the author-only manuscript**, not in this public GitHub repository.

Like the preceding private LIF chapter, Research Chapter 2 now includes an **in-book access panel**. The underlying protected manuscript still requires your authorized ChatGPT account; this is **not** a GitHub OAuth sign-in. The new panel does not expose unpublished content to the public site.

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/research-chapter-2-access.html
:label: research-chapter-2-private-access
:class: research-chapter2-private-access
:title: Private Research Chapter 2 access
:width: 100%
```

> **Security:** GitHub Pages is static and public here. True GitHub account-based protection of unpublished manuscript content requires a separate authentication and authorization backend, or supported private Pages hosting.
