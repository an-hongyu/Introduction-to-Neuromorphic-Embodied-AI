# Introduction to Neuromorphic Embodied AI

An open, computational textbook on biological spatial cells, spiking models, associative learning and embodied robotics.

**Author:** Hongyu An

## Current textbook structure

1. Neurons and Synapses: neurons, spikes, membrane potential, and synapses; informed by *Principles of Neural Science*, fifth edition.
2. Computational Models of Neurons: rate/count models, LIF, Hodgkin–Huxley-type models, adaptive exponential models, and model selection.
3. Hebbian Learning and Synaptic Plasticity: association, constraints, Oja's rule, STDP, and eligibility traces.
4. Spatial Cells and Their Models: hippocampal context and place, grid, head-direction, border, speed, and time cells, with each model beside its biological explanation. Includes Gaussian place fields, grid-to-place readout, and the interactive grid/place experiment.

5. Visual Perception and Visual Cue Encoding.
6. Inertial Sensing and Vibration Encoding.
7. LiDAR and Thirty-Six-Channel Spatial Encoding.
8. Nengo, ROS 2, and Gazebo Integration (single-cell notebook plus integration guide).
9. Capstone: An Associative Learning Robot (synthetic learning experiment plus robot validation protocol).

Original figures, defined units, worked examples, and exercises accompany the chapters. Chapter 4 integrates spatial-cell biology and model derivations. The computational labs provide runnable notebooks and instructions.

Labs 1–5 cover LIF, visual perception, LiDAR, vibration, and Hebbian and associative learning. Labs 6–10 cover place cells, grid-to-place mapping, head-direction cells, border cells, and speed cells. Lab 11 adds a corridor with a photographic carpet surface, noisy motion sensors, and a persistent Bayesian calibration baseline feeding speed-cell distance integration. The [lab table](chapters/course-reading-map.md#eight-executable-laboratories) links to each notebook.

## Run the notebook

```bash
python -m pip install -r requirements.txt
jupyter lab notebooks/lif_neuron.ipynb
```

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

Synthetic demonstrations illustrate mathematical assumptions; they do not establish biological validity or autonomous robot performance. Later SFN chapters are planned and should be labeled as proposals until evaluated.

## License

Text: Creative Commons Attribution 4.0 International (CC BY 4.0). Code: MIT. See `LICENSE-TEXT.md` and `LICENSE-CODE.md`.

## Reproduce original teaching assets

```bash
python tools/build_teaching_assets.py
```

This regenerates the original neuron and synapse schematic, the synthetic spatial tuning figure, and the LIF and Hebbian-learning illustrations. Lab 1 and Lab 5 use checked-in notebooks as their teaching text.

## Course-aligned experiments

Run `python tools/build_course_assets.py` to regenerate the course-aligned examples and eight original figures. The generator checks HH rest/gates/ablation/time-step refinement, association controls, sensory masks, and the Nengo analytical firing rate. It supplements existing generators. Python 3.12 with Nengo 4.0.0 and NumPy 1.26.4 is the tested publishing environment.

The ROS 2 Jazzy / Gazebo Harmonic integration chapter is a guide. A complete Gazebo world, controller package, physical robot, or neuromorphic hardware experiment is not supplied or validated by these notebooks.

## Interactive grid-to-place laboratory

`chapters/02-spatial-cells.md` now contains the complete model material: Section 4.3 covers Gaussian place fields, spike generation, grid-to-place readout, the interactive experiment, and learned mapping; Section 4.4 specifies Liu et al.'s source conventions, lattice spacing/frequency conversion, and cosine grid fields. `chapters/grid-to-place.md` is a compatibility entry, not a separate model chapter. `assets/grid-place-interactive.html` runs the experiment without external dependencies. Lab 7 reproduces it in Python. Generate its notebook/reference fixtures with `python tools/build_grid_place_examples.py`; `node tests/test_grid_place_interactive.cjs` compares the embedded JavaScript to NumPy and checks grid geometry and alias controls. This teaching readout does not claim learned place-field formation.

## Lab 11: surface memory and distance calibration

`notebooks/surface_calibration.ipynb` and `assets/surface-calibration-interactive.html`
introduce a 12 m rectangular corridor with a 3 m carpet region. A real photographic
surface texture supplies RGB samples to a fixed appearance detector. The detector
does not receive the simulator's surface label. The simulated wheels continue to
turn while the chassis slows on the carpet; noisy wheel odometry therefore differs
from ground displacement. A noisy forward range to the known end wall supplies an
independent calibration reference during the learning traversal.

The baseline is an augmented Gaussian Bayesian filter with persistent floor and
carpet gain estimates and their covariance. The recall traversal normally removes
the LiDAR reference and compares retained memory with an otherwise identical reset
baseline on the same sensor stream. A deterministic speed-cell-like rate population
encodes the predictive corrected speed and integrates its decoded rate. Its distance
does not receive the filter's position-correction jumps. Sensor noise levels are
assumed known; the baseline learns gains, not noise variances. Associative neural
learning is deliberately left for a later method using the same observation interface.

The standalone browser lab requires no external scripts. Its photographic asset is
CC0; provenance is recorded in `assets/lab11-asset-attribution.md`. The notebook
contains the complete NumPy companion and an embedded photographic RGB sample, so
**Run All** works without fetching external data. Regenerate it with
`python tools/build_surface_calibration_lab.py`, and check the numerical models with
`node tests/test_surface_calibration.cjs` and
`python tests/test_surface_calibration_python.py`.
