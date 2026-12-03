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

**Interactive neural-network demos (larger, high-contrast labels and graph axes):** [Open the seven-stage Forward–Backward LIF simulator](https://neuromorphic-research-chapter-2.vercel.app/stages.html?v=20261203-animated-training-final). Every Stage shows **both** a forward LIF network and its synchronized backward ± error-LIF network; hidden neurons and corresponding backward populations are added together. All seven stages now have animated weight-learning visualizations: each update recomputes Forward/Backward spikes, live weight values and loss curves, with Start / Pause / Reset. Stage 1–6 use a clearly labeled educational local-eligibility baseline; Stage 7 uses the original full research-model weight updates. Requires your authorized private-site login.

**七阶段交互模拟（网络图、膜电位图、误差脉冲图和训练曲线的字体与对比度已统一优化）：** [直接打开交互实验](https://neuromorphic-research-chapter-2.vercel.app/stages.html?v=20261203-animated-training-final)。从 Stage 1 开始，每个 Stage 同时显示 Forward Network 和 Backward ± Error LIF Network；增加 hidden neurons 时，反向误差神经元也同步扩展。全部七个 Stage 都可以启动动态训练：每一步重新计算 Forward/Backward spikes、权重变化和 Learning Curve，支持开始、暂停与重置。Stage 1–6 使用明确标注的教学局部学习规则；Stage 7 使用原始研究模型的权重更新。

**How it is calculated / 公式与计算示例：** Each protected interactive stage now includes Forward LIF current-and-voltage equations, signed Backward Error LIF equations, and a numerical worked example that updates as you move the sliders. Stage 6 additionally explains eligibility traces and local synaptic-weight updates; Stage 7 distinguishes the original full research implementation from the introductory model.

**计算过程说明：** 每个 Stage 的图表下方新增了 **“怎么算？· Step-by-step derivation”**。逐步解释突触电流、膜电位、阈值放电、正负反向误差脉冲；实时计算表格会跟随权重、阈值和目标时间变化。Stage 6 说明 eligibility 与 Δw，Stage 7 说明完整研究网络的实现。

**Foundational lab:** [Stage 1 — one input → one output LIF, with an interactive simulation](./research-chapter-2-stage1.md). This public teaching example is separate from the protected research manuscript.
