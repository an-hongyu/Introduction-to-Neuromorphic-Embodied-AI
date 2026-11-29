# Chapter 3: selected Hebbian source figures

Chapter 3 uses four original illustrations from Hongyu An's supplied PowerPoint, *Neuromorphic Robotic Systems — Topic 3: Computational Models of Neural Systems, Hebbian's Rule* (Michigan Technological University, undated). The source deck has 37 physical pages; the title counts as page 1. The chapter integrates one complete image per concept and explains it in continuous prose.

| Published asset | Source pages | Extraction and content |
|---|---|---|
| `hebbian-pairing-protocol.png` | 21, completing the reveals on 18–21 | Direct PDF viewport rendering of the original native shapes, curves, arrows, and labels; title and page number excluded |
| `four-hebbian-threshold-rules.png` | 24–28 | Original `ppt/media/image11.png`, copied byte for byte; all four alternatives appear once |
| `rate-threshold-plasticity.png` | 29 | Original `ppt/media/image12.png`, copied byte for byte |
| `stdp-timing-window.jpeg` | 32–34 | Original `ppt/media/image14.jpeg`, copied byte for byte |

`manifest.json` records the source file hash, image hashes and dimensions, rendering viewport, figure labels, and selection decisions. For the pairing image, LibreOffice exported the source deck to PDF and PyMuPDF rendered page index 20 at 2× scale, with viewport `(0, 58, 900, 539)` points. No scientific objects were redrawn or relabeled.

## Deduplication

The complete chemical-transmission illustration embedded as `image4.png` is already published in Chapter 1 as `assets/ch1-neuroscience/chemical-synapse-panels.webp` (`fig-chemical-transmission`). Chapter 3 links to that figure. The title, objectives, repeated reveals, closing and backup pages are omitted; the existing discussion of Hebb's proposal, local updates, LTP/LTD, and stability covers the remaining overlapping content.

## Scientific notation and attribution

The source pairing diagram is qualitative: it provides no calibrated axes or complete induction protocol. Its `x` and `y` label EPSP amplitudes before and after pairing, rather than the chapter's presynaptic and postsynaptic activity variables.

The four threshold maps are alternatives, with light gray for potentiation, dark gray for depression, and white for no update. Miller's *An Introductory Course in Computational Neuroscience*, chapter 8, is listed in the deck and provides related rate-rule background; the chapter does not assert an unverified exact source figure number.

The continuous-rate image has zero update both at zero postsynaptic activity and at the chosen 15 Hz threshold. Its vertical values have no stated physical calibration. The text normalizes rates explicitly and retains the chapter's weight-index convention.

The STDP source image uses presynaptic neuron `j`, postsynaptic neuron `i`, and horizontal coordinate `s = t_pre - t_post`. Chapter 3 retains input `i`, output `j`, weight `w_ji`, and `delta t = t_post - t_pre = -s`. The original picture is unchanged; the conversion is explained immediately below it. The plotted relative change after repeated pairings is distinguished from the chapter's absolute update for one idealized spike pair.

The deck credits [Sjöström and Gerstner, Scholarpedia (2010)](https://www.scholarpedia.org/article/Spike-timing_dependent_plasticity) for the STDP window; that source identifies it as schematically redrawn after Bi and Poo (1998). The corresponding data-point/window panel is also described in [Gerstner et al., *Neuronal Dynamics*, Fig. 19.4F](https://neuronaldynamics.epfl.ch/online/Ch19.S1.html). The full colored course composition is not claimed to be an original panel from Bi and Poo's paper.

The four earlier SVG redraws remain in this directory as archived assets. They are no longer embedded in Chapter 3; in particular, the archived STDP SVG uses the chapter's sign convention, while the published source JPEG preserves the opposite horizontal convention.
