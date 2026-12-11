# Reference audit — 11 December 2026

## Outcome and scope

The audit found **two papers whose correctly printed DOI linked to an unrelated PubMed record**, a **draft-versus-published equation-number mismatch**, stale textbook links, an overly broad use of “remapping,” and incomplete dataset citations. The accompanying changes correct the supported findings while preserving chapter-local reference numbers and anchors.

The source inventory covers **188 numbered reference occurrences**: **184 in the currently published book across 29 reference-bearing chapters and notebooks**, plus **4 in two legacy notebooks**. The two standalone interactive reference lists add **3 occurrences**, giving **191 individual audit records** in the [complete audit table](reference-audit-2026-12-11.csv). Repeated citations of the same work count as separate occurrences because a link or locator can be wrong in one chapter and correct in another.

The original inventory contained **74 distinct printed DOI strings**. Crossref or DataCite records were retrieved for all 74, with publisher/original-text checks used to resolve discrepancies. Three additional dataset identifiers were verified before being added: CRCNS hc-5 and the two pinned DANDI versions. All **23 distinct original PubMed destinations** were compared with their actual NLM title/DOI records; the four erroneous occurrences involved the two papers identified below. All **5 distinct PMCID destinations** matched their printed DOI through NCBI's identifier-conversion records.

| Scope | Occurrences | Verified | Corrected | Partly verified | Unverified |
|---|---:|---:|---:|---:|---:|
| published book | 184 | 151 | 23 | 10 | 0 |
| legacy notebook | 4 | 4 | 0 | 0 | 0 |
| standalone interactive lab | 3 | 3 | 0 | 0 | 0 |
| **Total** | **191** | **158** | **23** | **10** | **0** |

**Status definitions.** “Verified” means the identifying metadata and the stated use were checked to the extent recorded in the evidence notes. “Corrected” identifies an occurrence for which a bibliographic detail, link, locator, or nearby source-based assertion was amended; it also includes explicitly labeled metadata completions and byline normalization. “Partly verified” distinguishes confirmed identity/provenance from a specific inaccessible edition, private deck, or uninspected pinpoint. The table's notes remain material to every status. The audit does not report an inaccessible full text as a nonexistent publication.

**22 numbered reference entries changed**, with associated explanatory-text corrections documented in the table. BibTeX synchronization and the figure-credit sentence below are supplementary changes outside that count.

## Confirmed corrections

### 1. Barnes-maze references: four wrong PubMed destinations

- **Barnes (1979)**, DOI `10.1037/h0077579`: change PMID **221552 → 221551** in the animal-calibration overview and Barnes-maze chapter. The old destination is an unrelated paper about adenylate cyclase in human blood platelets. The correct paper is *Memory deficits associated with senescence: A neurophysiological and behavioral study in the rat*. [Correct NLM record](https://pubmed.ncbi.nlm.nih.gov/221551/) · [Old destination](https://pubmed.ncbi.nlm.nih.gov/221552/).
- **Harrison et al. (2006)**, DOI `10.1101/lm.334306`: change PMID **17101863 → 17101874** in the same two files. The old destination is a cardiology letter; the correct paper is *Spatial and nonspatial escape strategies in the Barnes maze*. [Correct NLM record](https://pubmed.ncbi.nlm.nih.gov/17101874/) · [Old destination](https://pubmed.ncbi.nlm.nih.gov/17101863/).

These cases show why checking a DOI's existence alone was insufficient: the displayed identifier and the clickable destination required separate verification.

### 2. Visual-perception lab: published equation (3.28)

Lab 2 cited the 2001 Dayan–Abbott book but linked to a December 2000 draft. The draft labels the population Gaussian tuning expression **(3.27)**; the published text labels it **(3.28)**. In the published text, equation (3.27) is a Bayesian estimate. Both the teaching paragraph and reference-link label now use **(3.28)**, and the reading link points to the [published book copy hosted by Yale](https://boulderschool.yale.edu/sites/default/files/files/DayanAbbott.pdf), printed p. 104. Equation (1.14) and Figure 3.8 remain correct. The lab's hue-distance and saturation adaptation remains explicitly identified as a teaching construction.

### 3. Textbook links and chapter locator

- Repair **four Kandel fifth-edition links** that returned HTTP 200 but redirected to a generic search page. The replacement is the [publisher's actual fifth-edition page](https://neurology.mhmedical.com/book.aspx?bookID=1049).
- Replace the **Kandel fourth-edition Chapter 2 PDF link** that returned HTTP 404 with the [University of Waterloo-hosted original book](https://compneuro.uwaterloo.ca/files/Kandel-Principles.of.Neural.Science.pdf#page=36), retaining the Fig. 2-10 locator.
- Extend the *Neuronal Dynamics* reference's chapter range from 5–6 to **5–7**, and supply **§§7.2–7.3** for the Poisson/spike-count explanation. [Section 7.2](https://neuronaldynamics.epfl.ch/online/Ch7.S2.html) · [Section 7.3](https://neuronaldynamics.epfl.ch/online/Ch7.S3.html).

### 4. Dataset citations: eight metadata completions

- **CRCNS hc-5, two occurrences:** replace the collection-page heading with the archive's recommended dataset title; add **2015** and **10.6080/K0KS6PHF**. Follow the archive's explicit recommended author order, which differs from DataCite's creator ordering. [CRCNS citation instructions](https://crcns.org/data-sets/hc/hc-5/about-hc-5/).
- **DANDI 000582, four occurrences:** retain pinned version `0.251111.2151`; add **2025** and DOI **10.48324/dandi.000582/0.251111.2151**. [Version record](https://dandiarchive.org/dandiset/000582/0.251111.2151).
- **DANDI 000056, two occurrences:** retain pinned version `0.261106.1949`; add **2026** and DOI **10.48324/dandi.000056/0.261106.1949**, matching the registered dataset title. [Version record](https://dandiarchive.org/dandiset/000056/0.261106.1949).

The dataset-version years remain separate from the original journal-publication years (2006 and 2015).

### 5. Source-supported wording and smaller corrections

- In the place-cell discussion, distinguish **coherent field rotation following a rotated cue** from **reorganization when enclosure shape changes**. Muller and Kubie's experiment supports that distinction. [Original record](https://pubmed.ncbi.nlm.nih.gov/3612226/).
- Normalize the O'Keefe–Dostrovsky 1971 byline to **J. Dostrovsky** in two chapters and the local BibTeX entry. This matches the [original paper](https://cenl.ucsd.edu/psych506A/papers/O%27Keefe.Dostrovsky1971.pdf); it is a publication-byline normalization, not a change of author identity.
- Complete the ISQED 2023 citation with its verified **pp. 1–7**.
- Update a stale sentence in `assets/REFERENCE-FIGURE-CREDITS.md` to name the EPSP/IPSP lecture illustration currently displayed in Chapter 1. The older CCN assets remain attributed in the record.

## Findings retained after verification

Several differences between records are legitimate and were not converted into errors:

- **Kandel fifth edition:** 2012 release versus **2013 copyright**; the cited year 2013 is supported by the publisher.
- **Oja 1982:** the original paper and author's publication list include the opening **“A”** in the title, even though some publisher/registry metadata omit it.
- **Scholarpedia STDP:** **J. Sjöström** matches that article's actual byline.
- **Skaggs et al.:** the meeting occurred in 1994, while the cited proceedings volume was published in **1995**.
- **Gardner dataset:** the pinned Figshare version and DataCite support 2022 even though another generated citation string uses 2021.
- **Ye speed-cell dataset:** its title contains “2017,” its archive publication is **2018**, and the archive explicitly associates it with the 2018 PNAS paper.
- **Frontiers 2025:** the paper identity and original MathML for equations (1), (3), and (7) match the textbook's attribution. The chapter distinguishes its own normalization and parameter choices.
- **JETCAS 2026:** Crossref and the [MTU institutional record](https://digitalcommons.mtu.edu/michigantech-p2/3029/) confirm the paper's title, authors, journal, year and DOI. An author-supplied IEEE proof was inspected: **§III-D, equation (8)**, on PDF page 6 / printed page 5, confirms the attributed cosine form and its spatial-frequency, gain, baseline and projection parameters. This resolves all three equation-provenance occurrences in the chapter, notebook and standalone lab. These are verification conclusions; the source proof is not redistributed. The checked version is an author proof, so no final volume, issue or pagination is inferred.
- **Solstad et al. (2008):** The [public author-uploaded original](https://www.researchgate.net/publication/23676906_Representation_of_Geometric_Borders_in_the_Entorhinal_Cortex) confirms cell 205 of rat 12018 and the Figure 2 apparatus details: the stretched enclosure (A), inserted internal wall (B), retained edge fields with a 60-cm drop after wall removal (C), and recordings in a different room (D). The original text also confirms the additional field on the same allocentric side of the inserted wall relative to distal cues. This resolves the exact figure-level limitation for the border-cell chapter.

## Remaining verification limits

1. **Seven private lecture-deck occurrences.** Repository extraction records document source filenames, figures and slide positions. A bounded search of the available saved materials did not locate the exact full original decks; three Chapter 1 lecture-year assertions remain independently unconfirmed. The other deck entries already use an unspecified date.
2. **Two CCN first-edition PDF-snapshot occurrences.** The first-edition work is identifiable, but the specifically described August 25, 2016 generated snapshot was unavailable. The separately cited fifth-edition 2024 metadata and pinned source files were checked.
3. **Foley et al. second-edition pinpoint.** Publisher metadata verifies the authors, title, C-language second edition and copyright 1996. The particular §13.3.4/Fig. 13.33 locator was not independently inspected in an original-book copy; the HSV method itself is supported by the separately cited original Smith 1978 paper.
4. **Lecture-derived figure provenance.** Some visual-perception and LiDAR illustrations have only deck-level attribution or incomplete original-source details. The manifests preserve those limits; no guessed author, edition or source has been inserted. The four archived CCN Chapter 2 assets were checked against their recorded hashes and pinned source bytes. The seven spatial-figure source records were reviewed alongside the cited publications, with the unavailable full-source details recorded where relevant.

Raw-data checking in this pass included the source/publication relationships and archive metadata, plus targeted recomputation of the small Barnes-maze source summaries. Full large-recording replay reconstruction is outside the evidence claimed by this reference audit; the per-occurrence notes identify the checks actually performed.

## Validation and traceability

- Audit base: repository commit `6a0530a5542efd5968090e7dbb7e7cbd275fcc3d`.
- `python tests/check_ieee_references.py` passes with **188 entries across 31 chapter/notebook files** after the changes.
- `git diff --check` passes.
- Comparison with the base confirms that the two edited notebooks change **Markdown cells only**; code cells, outputs and notebook metadata retain their original values.
- The source-correction pull-request workflow, [run 405](https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/actions/runs/48852857833), completed successfully for commit `4db295c37f08b420d5736c70061b2359dcff33d2`. Notebook execution, the strict Jupyter Book build, generated-page/reference checks, and the existing numerical/browser checks passed. The deployment job was skipped in this pull-request run; publishing remains a separate merge/deployment action.
- A post-fix NCBI check covered all **34 current PubMed citation occurrences** and found **zero DOI/PMID mismatches**.
- A supplementary GET sweep covered **137 original and replacement reference URLs**, confirming the old Kandel PDF's HTTP 404 and the fifth-edition product page's generic-search redirect. Restricted or challenge responses were checked through the available publisher, registry, or archive evidence recorded in the table.
- Source hyperlinks are retained in each CSV row. Registry discrepancies were resolved using the original publication or the archive's explicit recommended citation where available. HTTP 403/429, verification challenges and transport failures were not treated as proof of an invalid reference.

The [CSV audit table](reference-audit-2026-12-11.csv) contains every occurrence, its before/after entry, evidence URLs, correction, source-to-claim notes, and verification limits.
