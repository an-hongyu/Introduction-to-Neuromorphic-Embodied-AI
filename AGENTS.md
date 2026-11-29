# Textbook maintenance

This repository belongs to the SFN research project.

- Preserve the title **Introduction to Neuromorphic Embodied AI**, author, scientific content, and distinction between established evidence, teaching assumptions, and proposed research.
- Keep the directory structure, including `.github/workflows/deploy.yml`.
- Use a feature branch and pull request for future updates unless the owner explicitly requests a direct commit.
- Add new chapters to `myst.yml`; keep unfinished chapters labeled as planned.
- Validate with `python tools/fetch_spatial_figures.py`, `python tests/execute_notebook.py`, `BASE_URL=/Introduction-to-Neuromorphic-Embodied-AI jupyter book build --html --strict`, `python tools/publish_spatial_redirects.py`, `python tests/check_build.py`, and `python tests/check_spatial_merge.py`.
- Pull requests build and test the book. Merging to `main` automatically deploys GitHub Pages.
- Do not change other repositories.

- Use **IEEE reference formatting throughout the textbook**: numbered `[n]` entries, given-name initials before surnames (preserve middle/hyphenated initials), article/page titles in quotation marks, italicized book/journal names, standard journal abbreviations, `vol.`, `no.`, `pp.`/`Art. no.`, year, and direct linked `doi:` values when known. Websites use `[Online]. Available:` and verified access dates only when supplied. Preserve existing chapter-local numbering, `(chapter-ref-n)=` anchors, provenance/attribution notes, and relevant original source URLs; do not fabricate missing bibliographic fields.
- Foundation order: Chapter 1 Neurons and Synapses; Chapter 2 Computational Models of Neurons; Chapter 3 Hebbian Learning and Synaptic Plasticity; Chapter 4 Spatial Cells and Their Models. Source filenames are stable for existing links.
- Chapter 4 retains the biological observations, literature figures, and explanations for place, grid, head-direction, border, speed, and time cells. Keep the non-border mathematical models next to their explanations as before, but **place the border-cell-like LiDAR distance equations, LIF implementation, and interactive square/circular robot labs in Chapter 7**, with only a short research/engineering pointer in Chapter 4. Preserve the historical `(interactive-border-maze)=` anchor as a pointer to Chapter 7, not a duplicate iframe. The former separate Spatial Cell Models navigation group is intentionally removed; preserve the grid-to-place legacy route and its fragment redirects. Standalone interactive assets remain accessible.

- Number the five sensing and embodied learning chapters consecutively from Chapter 5 to Chapter 9, beginning with Visual Perception and Encoding. Preserve existing source paths, URLs, and published heading anchors when updating numbering. The author removed Neural Encoding and the ANN-SNN Bridge from the book.
- Chapter 5 follows the supplied Visual Perception Part I (79 slides) and Part II (66 slides). Preserve source attribution, explicit notes on inconsistent slide examples, and the distinction between lecture material and the textbook's RGB-to-LIF experiment.
- Use the numbered lab sequence in the course-to-book reading map. Lab 1 covers LIF, Labs 2–4 cover visual perception, LiDAR, and vibration, and Lab 5 covers Hebbian and associative learning. Labs 6–10 cover place cells, grid-to-place mapping, head-direction cells, border cells, and speed cells. Keep existing notebook paths and section anchors when updating the lab names or order.
- Keep the lab guides and exercises in their numbered notebooks. Place the Hodgkin–Huxley and Nengo notebooks under their related chapters. Preserve retired lab routes and bookmarks using the book's redirect publisher.
