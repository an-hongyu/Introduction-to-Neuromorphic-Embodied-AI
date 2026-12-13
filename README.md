# Introduction to Neuromorphic Embodied AI

An open, computational textbook on biological spatial cells, spiking models, associative learning and embodied robotics.

**Author:** Hongyu An

## Current textbook structure

1. Neurons and Synapses: neurons, spikes, membrane potential, and synapses; informed by *Principles of Neural Science*, fifth edition.
2. Computational Models of Neurons: rate/count background, LIF, Hodgkin–Huxley, Izhikevich, and model selection; adaptive exponential and other reduced models are optional comparisons.
3. Hebbian Learning and Synaptic Plasticity: association, constraints, Oja's rule, STDP, and eligibility traces.
4. Spatial Cells and Their Models: hippocampal context and place, grid, head-direction, border, speed, and time cells, with each model beside its biological explanation. Includes Gaussian place fields, grid-to-place readout, and the interactive grid/place experiment.

5. Visual Perception and Visual Cue Encoding.
6. Inertial Sensing and Vibration Encoding.
7. LiDAR and Thirty-Six-Channel Spatial Encoding.
8. Nengo, ROS 2, and Gazebo Integration (single-cell notebook plus a LiDAR-to-LIF closed-loop project with automated simulator acceptance).
9. Capstone: An Associative Learning Robot (synthetic learning experiment plus robot validation protocol).
10. [Biological Calibration and Validation](chapters/14-animal-navigation-calibration.md) compares rodent maze behavior and spatial-cell recordings with the robot labs.

Original figures, defined units, worked examples, and exercises accompany the chapters. Chapter 4 integrates spatial-cell biology and model derivations. Nine numbered labs provide executable Python; Lab 3 is a browser-only one-beam LiDAR-to-LIF experiment. Its downloadable notebook contains the guide, while Chapter 7 contains the 36-sector encoder.

The laboratory sequence comprises **Lab Part I · Computational Modeling Laboratories**, [**Lab Part II · Biological Calibration and Validation**](chapters/14-animal-navigation-calibration.md), and [**Lab Part III · Embodied AI System Integration**](chapters/embodied-ai-system-integration.md) (planned).

Labs 1–5 cover LIF, visual perception, LiDAR, vibration, and Hebbian and associative learning. Labs 6–10 cover place cells, grid-to-place mapping, head-direction cells, the circular-arena boundary-proximity model, and speed cells. The [lab table](chapters/course-reading-map.md#eight-executable-laboratories) links to each notebook and identifies its mode, preparation, and output artifacts.

## Run an executable lab

```bash
python -m pip install -r requirements.txt
jupyter lab notebooks/lif_neuron.ipynb
```

Use **Run All** from a fresh kernel, then change a documented parameter and rerun the cells that produce the result. Keep those changes in the notebook rather than only in the live kernel. Open Lab 3 on the published site instead: it has no Python code cells. The [run and submission guide](chapters/course-reading-map.md#laboratory-run-modes) explains the browser companions and the preparation required for each lab.

Use **Save experiment** in a browser lab, or the notebook's final export cell, to save a JSON experiment record tagged `neai.experiment.v1`. Submit it with the requested plots and a short interpretation. The record describes the chosen configuration, units, and current results; software versions and a source commit are recorded when available. An unavailable source commit is explicitly `null`, not a guessed revision. Existing source-data ZIP downloads and legacy CSV downloads retain their separate roles.

## Preview the book locally

Install Python 3.12 and Node.js 24 LTS, then run:

```bash
python -m pip install -r requirements.txt
python tools/fetch_spatial_figures.py
jupyter book start
```

## Published textbook

- Website: https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/
- Repository: https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI
- The left sidebar follows the curriculum; each page has a section table of contents.
- Equations, Python code, executed notebook figures, and notebook download links are included.
- Run the Place Cell notebook locally or via the Google Colab link in the chapter.

## How to cite this textbook

This evolving open textbook includes original explanatory text, mathematical models,
worked examples, visualizations, and interactive laboratories. If you reuse or build
upon these contributions in scholarly work, please cite the book; continue to cite
any underlying third-party studies, images, or datasets individually.

**Suggested IEEE citation (online edition):**

> H. An, *Introduction to Neuromorphic Embodied AI*, interactive online textbook, 2026. [Online]. Available: https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/

**BibTeX:**

```bibtex
@book{An2026NeuromorphicEmbodiedAI,
  author    = {Hongyu An},
  title     = {Introduction to Neuromorphic Embodied AI},
  year      = {2026},
  publisher = {Self-published online textbook},
  url       = {https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/}
}
```

**Reference-list style in the chapters:** References follow IEEE numeric style: `[1] A. A. Author, “Article title,” *Abbrev. Journal Title*, vol. X, no. Y, pp. XX–YY, year, doi: ...`. Books, lecture slides, documentation, and web pages use the corresponding IEEE entry pattern, with linked DOI/URLs and `[Online]. Available:` where appropriate. Number references by first citation within each chapter and keep existing citation anchors stable. Link printed DOIs to their publisher or bibliographic record pages in Markdown and notebooks so that MyST preserves the single IEEE reference list.

The repository includes a machine-readable [`CITATION.cff`](CITATION.cff)
configured to cite the **book**, not merely its source code. GitHub displays
**Cite this repository** on the repository landing page. A persistent DOI
has **not yet been assigned**; once a version is archived and registered,
replace the URL-only citation with its real DOI. Cite a specific archived
version when exact reproducibility is needed.

## Validation and deployment

```bash
python tools/fetch_spatial_figures.py
python tests/execute_notebook.py
BASE_URL=/Introduction-to-Neuromorphic-Embodied-AI jupyter book build --html --strict
python tools/publish_spatial_redirects.py
python tests/check_build.py
python tests/check_spatial_merge.py
```

The `.github/workflows/deploy.yml` workflow executes the notebooks, builds Jupyter Book,
checks generated pages and local links, and deploys to GitHub Pages on `main`.
Repository Settings → Pages must use **GitHub Actions** as the source.
Pull requests run the build and checks without deploying. The former grid-to-place URL and the retired lab guide URLs redirect to the current material.

## Future updates with ChatGPT

Ask ChatGPT to work in this repository, create a branch, update the requested material,
and open a pull request. Review the diff and green Actions checks, then merge to publish.
The GitHub connection must include this repository with contents, pull-request, and
workflow permissions appropriate to the requested changes; update the connection's
selected repositories if it cannot write to a newly created repository.
See `AGENTS.md` for scientific preservation and validation requirements.

## Scientific scope

Synthetic demonstrations illustrate mathematical assumptions; they do not establish biological validity or autonomous robot performance. Chapter 10 supplies animal-data examples and calibration activities. Validation of a complete robot and measured hardware results remain separate milestones in the public-book roadmap.

## License

Text: Creative Commons Attribution 4.0 International (CC BY 4.0). Code: MIT. See `LICENSE-TEXT.md` and `LICENSE-CODE.md`.

## Reproduce original teaching assets

```bash
python tools/build_teaching_assets.py
```

This regenerates the original neuron and synapse schematic, the synthetic spatial tuning figure, and the LIF and Hebbian-learning illustrations. Lab 1 and Lab 5 use checked-in notebooks as their teaching text.

## Course-aligned experiments

Run `python tools/build_course_assets.py` to regenerate the course-aligned assets. Its default operation is assets-only: maintained notebooks are authoritative teaching sources and are not overwritten by this command. The generator checks HH rest/gates/ablation/time-step refinement, association controls, sensory masks, and the Nengo analytical firing rate. It supplements existing generators. Python 3.12 with Nengo 4.0.0 and NumPy 1.26.4 is the tested publishing environment.

The [ROS 2 Jazzy / Gazebo Harmonic closed-loop project](chapters/ros2-lidar-closed-loop.md) supplies a Gazebo room, the `neai_lidar_loop` package, and an automated acceptance procedure. Run `bash ros2/run_closed_loop.sh <output-dir>` in the documented environment to build the package and record sensor, neural, command, and odometry evidence. Inspect the acceptance report and logs for the tested revision; numerical model checks and integrated simulator evidence are recorded separately. This project does not implement the wider camera/IMU associative robot or a physical-robot or neuromorphic-hardware deployment.

## Interactive grid-to-place laboratory

`chapters/02-spatial-cells.md` now contains the complete model material: Section 4.3 covers Gaussian place fields, spike generation, grid-to-place readout, the interactive experiment, and requirements for learned mapping; Section 4.4 specifies Liu et al.'s source conventions, lattice spacing/frequency conversion, and cosine grid fields. `chapters/grid-to-place.md` is a compatibility entry, not a separate model chapter. `assets/grid-place-interactive.html` runs the experiment without external dependencies. The maintained Lab 7 notebook implements the same teaching equations in Python. `python tools/build_grid_place_examples.py` regenerates the NumPy reference cases and review plots; it preserves the maintained Lab 7 notebook and export cells. `node tests/test_grid_place_interactive.cjs` compares the embedded JavaScript to NumPy and checks grid geometry and alias controls. This teaching readout does not claim learned place-field formation.
