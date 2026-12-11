---
title: Curriculum and Development Roadmap
---

# Curriculum and Development Roadmap

The book has ten numbered chapters and ten numbered labs. Chapter 4 covers spatial-cell models, and Chapter 10 connects animal-navigation recordings with model calibration. The [course-to-book map](course-reading-map.md) identifies the lecture topics, lab preparation, and expected submissions. Available text, browser experiments, executable notebooks, and recorded-data examples are distinguished from validation of a complete robot or hardware deployment.

## Part I — Foundations: available

1. [Neurons and Synapses](01-neuroscience-background.md)
2. [Computational Models of Neurons](03-computational-neuron-models.md): LIF, HH, reduced models, and model selection
3. [Hebbian Learning and Synaptic Plasticity](04-hebbian-learning.md): association, Oja, STDP, and eligibility traces
4. [Spatial Cells and Their Models](02-spatial-cells.md)

## Part II — Encoding and embodied learning: available

5. [Visual Perception and Cue Encoding](06-visual-perception.md)
6. [Inertial Sensing and Vibration Encoding](07-inertial-sensing.md)
7. [LiDAR and Thirty-Six-Channel Spatial Encoding](08-lidar-encoding.md)
8. [Nengo, ROS 2, and Gazebo Integration](09-nengo-ros-gazebo.md)
9. [Capstone: An Associative Learning Robot](10-associative-learning-robot.md)

The HH, conditioning, sensory, and single-neuron Nengo examples execute in Python. Chapter 8 also supplies a [ROS 2/Gazebo LiDAR-to-LIF closed-loop implementation](ros2-lidar-closed-loop.md), including a world, controller, and automated headless acceptance procedure with measured-response logs. The wider multisensor and associative robot remains staged work, and no neuromorphic hardware result is claimed by these teaching examples.

## Part III — Animal evidence and calibration: available

10. [Calibrating Embodied AI with Animal Navigation Data](14-animal-navigation-calibration.md): Barnes-maze and T-maze behavior; place, grid, head-direction, border, speed, and time-cell evidence; selected recording replays and model-comparison activities.

These activities make animal evidence available for analysis and comparison. A replay or fitted tuning curve does not, by itself, validate an integrated robot, establish biological cell identity, or demonstrate that the robot uses the animal's neural mechanism.

## Computational laboratories: available

See the [laboratory table](course-reading-map.md#eight-executable-laboratories) for the complete sequence and the [run guide](course-reading-map.md#laboratory-run-modes) for the distinction between browser and Python work. Lab 3 is browser-only. The other nine numbered labs contain executable Python; the publishing workflow runs their code cells. Each lab includes a submission checklist, expected trends, and interpretation limits.

## Advanced spatial representations and networks: planned

- Learned place-cell models, remapping, and grid-to-place connectivity (the [fixed readout and interactive grid example](02-spatial-cells.md#grid-place-live-example) are now available)
- Time-cell laboratory
- Path integration and multimodal spatial representations
- Learning spatial representations and population decoding
- Associative memory capacity, interference, and consolidation
- Reward-guided navigation, goal relocation, and planning

## Embodied validation and hardware: planned

- Recorded camera/IMU association trials and physical-robot transfer beyond the supplied LiDAR closed-loop project
- Spatial-cell networks driven by robot measurements
- Neuromorphic hardware implementation and measured energy
- End-to-end comparison of a complete robot against held-out rodent behavior and electrophysiology, extending the recording-level activities already available in Chapter 10
- Benchmarks, ablations, failure cases, and open problems

## Writing and evidence conventions

Define variables and units at their first use and distinguish biological observations from chosen model assumptions.

This roadmap describes the public textbook's teaching and validation scope. Further research methods require a separate, explicit decision about what is ready for public teaching; they are not promised as forthcoming chapters here.

The neuroscience foundation uses *Principles of Neural Science*, fifth edition, as a reference. Original teaching figures and examples are created for this book. A chapter should distinguish prior experimental evidence, established modeling precedents, pedagogical assumptions, and proposed research. Planned material is not evidence of a completed model or validated robot.


(reference-book-reading-map)=
## Reference-book reading map

The following editions were supplied as course references. The reading selections connect biological explanation, mathematical abstraction, and reproducible experiments; each book has a different emphasis. The current online edition of a living textbook may differ from the supplied snapshot.

| Reference | Selected reading | Role in this textbook |
|---|---|---|
| *Principles of Neural Science*, 5th ed. [[1]](#reading-ref-1) | Chs. 2, 4, 6–8, and 10 | Biological foundations: neurons, membrane signaling, and synapses in Chapter 1 |
| *Neuroscience: Exploring the Brain*, 4th ed. [[2]](#reading-ref-2) | Chs. 2–5; Ch. 25 for learning | An accessible route from cellular structure to resting voltage, action potentials, transmission, and plasticity |
| *Computational Neuroscience: A First Course* [[3]](#reading-ref-3) | Ch. 1; Ch. 2; Secs. 4.3–4.4; Ch. 5 | Membrane equations and reduced models; tuning; association and Oja's rule; population representations |
| *Computational Cognitive Neuroscience*, 1st ed. [[4]](#reading-ref-4) | Chs. 2–4; Ch. 8 | The conceptual progression from neuron to network, learning mechanism, and memory |
| *Artificial Intelligence in the Age of Neural Networks and Brain Computing* [[5]](#reading-ref-5) | Ch. 1, “Nature's Learning Rule: The Hebbian-LMS Algorithm”; Ch. 6, “Evolving and Spiking Connectionist Systems for Brain-Inspired Artificial Intelligence” | Supplementary perspectives on learning algorithms, spike representations, and network design |

For beginners, read the cellular foundations first, then work through the neuron-model guide and LIF notebook. Compare the Place Cell notebook's imposed spatial rate with the dynamical LIF model. Only then study weight updates and their evaluation in the Hebbian laboratory. Learning-rule names should not conceal their differences: the Hebbian-LMS algorithm discussed in the edited volume is a specific construction, not a synonym for every Hebbian or STDP rule.

The explanations and teaching assets in this textbook are original. References support the relevant concepts; numerical teaching parameters and robot examples are explicitly chosen assumptions. Experimental spatial-cell findings continue to be linked to their primary research papers.

### Book references

(reading-ref-1)=
[1] E. R. Kandel, J. H. Schwartz, T. M. Jessell, S. A. Siegelbaum, and A. J. Hudspeth, Eds., *Principles of Neural Science*, 5th ed. New York, NY, USA: McGraw-Hill, 2013. [Online]. Available: [Publisher](https://neurology.mhmedical.com/book.aspx?bookID=1049).

(reading-ref-2)=
[2] M. F. Bear, B. W. Connors, and M. A. Paradiso, *Neuroscience: Exploring the Brain*, 4th ed. Philadelphia, PA, USA: Wolters Kluwer, 2016. [Online]. Available: [National Library of Medicine catalog](https://www.ncbi.nlm.nih.gov/nlmcatalog/101647616).

(reading-ref-3)=
[3] H. A. Mallot, *Computational Neuroscience: A First Course*. Cham, Switzerland: Springer, 2013, doi: [10.1007/978-3-319-00861-5](https://link.springer.com/book/10.1007/978-3-319-00861-5). [Online]. Available: [Publisher](https://link.springer.com/book/10.1007/978-3-319-00861-5).

(reading-ref-4)=
[4] R. C. O'Reilly, Y. Munakata, M. J. Frank, T. E. Hazy, and Contributors, *Computational Cognitive Neuroscience*, 1st ed. Wiki Book, 2012, supplied PDF snapshot generated Aug. 25, 2016. [Online]. Available: [Institutional publication record](https://experts.colorado.edu/display/pubid_85822); [current online edition](https://book.compcogneuro.org/).

(reading-ref-5)=
[5] R. Kozma, C. Alippi, Y. Choe, and F. C. Morabito, Eds., *Artificial Intelligence in the Age of Neural Networks and Brain Computing*. London, U.K.: Academic Press, 2019. [Online]. Available: [Publisher](https://www.sciencedirect.com/science/book/9780128154809).
