---
title: "Research Chapter 2 · Parallel Forward–Backward LIF Networks (Private)"
---

# Research Chapter 2 · Parallel Forward–Backward LIF Networks

**Private research chapter · 私密研究章节**

The complete *Parallel Forward–Backward LIF Networks for Surrogate-Free Spike-Timing Learning* manuscript (Sections 2.1–2.13), figures, and original interactive SNN experiment are hosted at an **authenticated standalone research website**. Sign in once in a new tab, then return here and click **Reload chapter** to read it within the textbook.

本章与 Research Chapter One 使用相同的书内阅读方式：先在新标签页登录受保护的独立研究站点，再回到教材点击 **重新加载本章**，即可尝试在下方直接阅读完整章节。若浏览器阻止第三方嵌入，请在独立页面阅读。

```{iframe} /Introduction-to-Neuromorphic-Embodied-AI/research-chapter-2-access.html
:label: research-chapter-2-private-access
:class: research-chapter2-private-access
:title: Private Research Chapter 2 – embedded full manuscript and interactive demo
:width: 100%
```

If the protected content does not appear inside the book, [open Research Chapter 2 in its own authenticated window](https://neuromorphic-research-chapter-2.vercel.app/).

**Interactive neural-network demos (larger, high-contrast labels and graph axes):** [Open the seven-stage Forward–Backward LIF simulator](https://neuromorphic-research-chapter-2.vercel.app/stages.html?v=20261204-adjustable-iterations). Every Stage now includes **time-resolved playback**, a scrubber for individual milliseconds, and both a forward LIF network and its synchronized backward ± error-LIF network; hidden neurons and corresponding backward populations are added together. All seven stages now show analog error construction, backward-LIF input currents/voltage, target-versus-actual spike alignment, and animated weight-learning visualizations: each update recomputes Forward/Backward spikes, live weight values and loss curves, with Start / Pause / Reset. Stage 1–6 use a clearly labeled educational local-eligibility baseline; Stage 7 uses the original full research-model weight updates. Requires your authorized private-site login.

**七阶段交互模拟（网络图、膜电位图、误差脉冲图和训练曲线的字体与对比度已统一优化）：** [直接打开交互实验](https://neuromorphic-research-chapter-2.vercel.app/stages.html?v=20261204-adjustable-iterations)。从 Stage 1 开始，每个 Stage 同时显示 Forward Network 和 Backward ± Error LIF Network；增加 hidden neurons 时，反向误差神经元也同步扩展。全部七个 Stage 均可逐时间步播放 analog error、backward LIF 的输入电流与膜电位，并动态显示 target/actual spike 对齐，以及 timing-gap 和 objective 的真实变化。全部七个 Stage 都可以启动动态训练：每一步重新计算 Forward/Backward spikes、权重变化和 Learning Curve，支持开始、暂停与重置。Stage 1–6 使用明确标注的教学局部学习规则；Stage 7 使用原始研究模型的权重更新。

**How it is calculated / 公式与计算示例：** Each protected interactive stage now includes Forward LIF current-and-voltage equations, signed Backward Error LIF equations, and a numerical worked example that updates as you move the sliders. Stage 6 additionally explains eligibility traces and local synaptic-weight updates; Stage 7 distinguishes the original full research implementation from the introductory model.

**计算过程说明：** 每个 Stage 的图表下方新增了 **“怎么算？· Step-by-step derivation”**。逐步解释突触电流、膜电位、阈值放电、正负反向误差脉冲；实时计算表格会跟随权重、阈值和目标时间变化。Stage 6 说明 eligibility 与 Δw，Stage 7 说明完整研究网络的实现。


## From output spike mismatch to a backward-SNN learning signal

**Every interactive Stage now exposes the full computational chain** rather than only showing the final weight update:

**Target spikes + actual output spikes → filtered analog traces → signed analog error → positive/negative backward-LIF input → backward error spikes → synaptic update → re-evaluated output spike timing.**

The backward SNN is **not** driven by the scalar objective or a raw difference of two spike timestamps. In the introductory Stages 1–6, the actual simulator first constructs leaky traces from the target and forward output events:

$
r_{\mathrm{out}}[k]=\alpha_e r_{\mathrm{out}}[k-1]+s_{\mathrm{out}}[k],
\qquad
r_{\mathrm{target}}[k]=\alpha_e r_{\mathrm{target}}[k-1]+s_{\mathrm{target}}[k],
\qquad \alpha_e=e^{-1/5}.
$

It then sends two nonnegative analog drives to separate backward-LIF neurons:

$
e[k]=r_{\mathrm{out}}[k]-r_{\mathrm{target}}[k],
\qquad
u^+[k]=g\max(e[k],0),\quad
u^-[k]=g\max(-e[k],0).
$


### Live signal playback · 真正的逐时间步动画

The first implementation redrew the analog-error and backward-LIF plots **only after each training iteration**. This made the figures appear static when consecutive trials produced the same spikes. **That has now been fixed.**

Each Stage 1–7 has synchronized time-resolved visualization of the actual simulated signals. Select **▶ Replay signal propagation** directly beside the plots (or **▶ Run dynamics** above) to watch the target and actual traces, signed analog error, backward synaptic currents, membrane potentials and error spikes be revealed chronologically. You can **Pause** at an arbitrary point or drag the **simulation-time slider** to inspect the numerical values at a specific millisecond.

Choose **Training iterations** (1–500, default 10), then click **▶ Animate N iterations** directly beside the plots or in the main controls to see the complete causal cycle. The two count inputs stay synchronized, and each teaching Stage remembers its own count. The interface reveals one full forward/backward trial first; **only then** does the learning rule update the synaptic weights and compute the next trial. The spike alignment and actual loss curves update between trials, while the time cursor runs within each trial.

**中文提示：** 如果下面的 Analog error / Backward LIF 曲线看起来静止，请直接点击旁边的 **▶ Replay signal propagation**。现在时间光标会沿曲线移动，逐步显示波形和 error spikes。可拖动滑块查看某个毫秒的实际 \(e[k]\)、正负误差电流、膜电位以及 spike；在 **Training iterations** 输入框中自行设置 **1–500 次**（默认 10），再点击 **▶ Animate N iterations**，即可按照指定轮数连续播放真实的学习更新。页面顶部与图表旁的训练次数设置自动同步。**注意：权重更新后 spike 时间未必每次改变，静止的 spike 本身也可能是真实仿真结果。**

### What to look for while training · 每一步看什么？

1. **Spike alignment:** The target spike stays fixed while the simulated forward output spikes change. The original output and current output are shown together for comparison.
2. **Analog error:** The filtered target/output traces, signed difference and the positive/negative analog inputs are plotted explicitly.
3. **Backward LIF:** The actual synaptic input currents, pre-reset membrane potentials, thresholds and positive/negative backward spikes are plotted from the same run.
4. **Timing convergence:** The nearest-spike timing gap, extra-spike penalty and total objective are tracked separately after every real weight update.

**解释：** 训练动画不是预先安排的“逐渐接近”。每一次点击 **Animate training**，网页都会重新计算 Forward/Backward LIF、局部权重更新及新的输出 spike。实际 timing gap 可能降低、不变，也可能变大；如果没有 output spike，页面会明确显示 missing spike，而不会假装已经对齐。

**Stage 7** retains the original multispike research prototype (target events at 35, 100 and 154 ms). Its error comparator uses its *own* double-exponential filtered traces and learning dynamics; its three ordered timing gaps are shown **only** if the model emits exactly three output spikes. The published figure distinguishes these gap measurements from the original training loss, particularly when spike counts differ.

[Open the seven-stage analog-error and convergence simulator](https://neuromorphic-research-chapter-2.vercel.app/stages.html?v=20261204-adjustable-iterations). The interactive research implementation stays on the protected website; it is **not** copied into this public GitHub repository.

**Foundational lab:** [Stage 1 — one input → one output LIF, with an interactive simulation](./research-chapter-2-stage1.md). This public teaching example is separate from the protected research manuscript.
