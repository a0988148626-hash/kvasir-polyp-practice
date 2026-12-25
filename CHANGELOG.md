# Changelog

This file summarizes the project's milestones. The detailed, honest narrative
for each step — including negative results and known limitations — lives in
`README.md`; this file is a navigational index into that history, not a
replacement for it.

## v1 — Initial build: classical polyp segmentation on Kvasir-SEG

- Scaffolded the project (venv, `requirements.txt`, `.gitignore`, MIT `LICENSE`).
- Verified Kvasir-SEG's official research/educational terms of use directly
  against `datasets.simula.no`'s own page text.
- Discovered the official download site's own TLS certificate chain is
  misconfigured (confirmed with `openssl s_client -showcerts`:
  `Verify return code: 21`) and switched to the `MedOtter/KvasirSEG`
  Hugging Face mirror instead, which quotes the official terms verbatim.
  Documented this honestly in the README rather than disabling TLS
  verification to work around it.
- `scripts/download_kvasir_seg.py`: downloads the mirror's 800/100/100
  parquet split and reconstructs 1000 image/mask PNG pairs plus a manifest.
- `src/metrics.py`: dice, IoU, precision/recall, with unit tests on
  synthetic masks with known analytic values.
- `src/segment.py`: a from-scratch classical-CV baseline. The first attempt
  (a global Otsu threshold on the CIELAB `a` channel) flagged 61-84% of every
  spot-checked frame as "polyp" and was abandoned once `pred_area_frac` vs.
  `gt_area_frac` exposed it. The working v2 (`border_contrast_threshold`)
  estimates each image's own background color from its border pixels and
  thresholds on CIELAB distance from that per-image reference, with
  morphological cleanup and largest-connected-component selection.
- Along the way, found that the mirror's masks are stored as pixel values
  `{0, 1}`, not `{0, 255}` — an early `mask > 127` threshold silently treated
  every ground-truth mask as empty until caught with `np.unique()`.
- `batch_run.py`: ran the v2 method over all 1000 images. Mean dice 0.382,
  mean IoU 0.273, mean precision 0.304, mean recall 0.800 — consistent
  across the train/val/test splits, and honestly far below the ~0.78-0.95
  Dice range reported in the deep-learning literature for this benchmark.
  8.1% of images scored dice=0 (complete miss).
- Added `tests/` (metrics on synthetic data with known values; segmentation
  on a synthetic frame) and a GitHub Actions CI workflow.
- Created GitHub release v0.1.0 and enabled Zenodo archival
  ([10.5281/zenodo.25588734](https://doi.org/10.5281/zenodo.25588734)).
- Added a JOSS submission draft (`paper/paper.md`, `paper/paper.bib`),
  scoped honestly to this project's actual contribution: a documented
  classical-CV baseline and a dataset-provenance audit, not a novel
  statistical-validation methodology like the sister projects' papers.
  Same six-months-of-public-history blocker applies before actual
  submission is possible.
- Added `CONTRIBUTING.md`, matching the structure already used in
  spine_screw_practice / disc-herniation-practice / hip-joint-practice.
- Added `reports/results_explainer.html`, a learning-oriented write-up
  with interactive charts of the real batch results (Dice distribution
  against the literature deep-learning range, the four-metric summary,
  split-consistency check, and the polyp-area-vs-Dice correlation), in
  the same style as the other three sister projects' explainer articles.
  Data is embedded directly as a JS variable in the page rather than
  fetched from a separate JSON file, having just found and fixed exactly
  that mistake (a missing fetched file silently breaking every chart) in
  `hip-joint-practice`'s own explainer article.
