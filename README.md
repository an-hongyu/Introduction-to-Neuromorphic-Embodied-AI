# Introduction to Neuromorphic Embodied AI

An open, computational textbook on biological spatial cells, spiking models, associative learning and embodied robotics.

**Author:** Hongyu An

## Current textbook structure

1. Neurons and Synapses: neurons, spikes, membrane potential, and synapses; informed by *Principles of Neural Science*, fifth edition.
2. Computational Models of Neurons: rate/count models, LIF, Hodgkin–Huxley-type models, adaptive exponential models, and model selection.
3. Hebbian Learning and Synaptic Plasticity: association, constraints, Oja's rule, STDP, and eligibility traces.
4. Spatial Cells and Their Models: hippocampal context and place, grid, head-direction, border, speed, and time cells, with each model beside its biological explanation. Includes Gaussian place fields, grid-to-place readout, and the interactive grid/place experiment.

6. Visual Perception and Visual Cue Encoding.
7. Inertial Sensing and Vibration Encoding.
8. LiDAR and Thirty-Six-Channel Spatial Encoding.
9. Nengo, ROS 2, and Gazebo Integration (single-cell notebook plus integration guide).
10. Capstone: An Associative Learning Robot (synthetic learning experiment plus robot validation protocol).

Original figures, defined units, worked examples, and exercises accompany the chapters. Spatial-cell biology and model derivations share Chapter 4; runnable notebooks and execution guides remain under computational laboratories.

The computational laboratories begin with a **Computational Models of Neurons** guide and follow this sequence: Laboratory 1, LIF neuron (`lif_neuron.ipynb`); Laboratory 2, Place Cells (`place_cells.ipynb`); Laboratory 3, Hebbian learning (`hebbian_learning.ipynb`); Laboratory 4, Hodgkin–Huxley; Laboratory 5, Conditioning; Laboratory 6, Sensory Encoding; Laboratory 7, One Neuron in Nengo; Laboratory 8, Grid Cells to Place-Like Fields. See `chapters/course-reading-map.md`.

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

The `.github/workflows/deploy.yml` workflow executes all eight notebooks, builds Jupyter Book,
checks generated pages and local links, and deploys to GitHub Pages on `main`.
Repository Settings → Pages must use **GitHub Actions** as the source.
Pull requests run the build and checks without deploying. The former grid-to-place chapter URL redirects to the corresponding model or experiment within Chapter 4.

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

This regenerates the original neuron/synapse schematic, synthetic spatial tuning figure, LIF figure, Hebbian-learning figure, and the two new laboratory source notebooks. It does not copy images or pages from the neuroscience reference textbook. The reference PDF is not distributed with this repository.

## Course-aligned experiments

Run `python tools/build_course_assets.py` to regenerate the four course notebooks and eight original figures. The generator checks HH rest/gates/ablation/time-step refinement, association controls, sensory masks, and the Nengo analytical firing rate. It supplements existing generators. Python 3.12 with Nengo 4.0.0 and NumPy 1.26.4 is the tested publishing environment.

The ROS 2 Jazzy / Gazebo Harmonic integration chapter is a guide. A complete Gazebo world, controller package, physical robot, or neuromorphic hardware experiment is not supplied or validated by these notebooks.

## Interactive grid-to-place laboratory

`chapters/02-spatial-cells.md` now contains the complete model material: Section 4.3 covers Gaussian place fields, spike generation, grid-to-place readout, the interactive experiment, and learned mapping; Section 4.4 specifies Liu et al.'s source conventions, lattice spacing/frequency conversion, and cosine grid fields. `chapters/grid-to-place.md` is a compatibility entry, not a separate model chapter. `assets/grid-place-interactive.html` runs the experiment without external dependencies. Laboratory 8 reproduces it in Python. Generate its notebook/reference fixtures with `python tools/build_grid_place_examples.py`; `node tests/test_grid_place_interactive.cjs` compares the embedded JavaScript to NumPy and checks grid geometry and alias controls. This teaching readout does not claim learned place-field formation.
