---
title: 'kvasir-polyp-practice: A Transparent Classical-Computer-Vision Baseline and Dataset-Provenance Audit for Colonoscopy Polyp Segmentation'
tags:
  - Python
  - medical imaging
  - colonoscopy
  - image segmentation
  - computer vision
  - reproducibility
authors:
  - name: 'Ryan Pan'
    affiliation: 1
affiliations:
  - index: 1
    name: Independent Researcher
date: 24 December 2026
bibliography: paper.bib
---

# Summary

`kvasir-polyp-practice` is a small, dependency-light Python pipeline that
segments colon polyps in colonoscopy images from the public Kvasir-SEG
dataset [@Jha2020] using classical computer vision rather than a trained
model. `src/segment.py` estimates each image's own mucosa background color
from its border pixels, thresholds every pixel's CIELAB-space distance from
that per-image reference with Otsu's method [@Otsu1979], and cleans the
result with morphological operations before selecting the largest connected
component as the predicted polyp mask. `batch_run.py` runs this over the
full 1000-image dataset and writes per-image Dice, IoU, precision, and
recall to a CSV, using scikit-image [@vanderWalt2014] for the underlying
image operations. A companion download script
(`scripts/download_kvasir_seg.py`) reconstructs the dataset's images and
masks from a third-party mirror after the official distribution site was
found, by direct TLS inspection, to be serving a broken certificate chain.

# Statement of need

Two practical problems motivated this software directly, and both are
common enough in small-lab or self-taught medical-imaging work that they
are worth documenting rather than quietly working around. First, almost all
published work on Kvasir-SEG reports deep-learning results; a transparent,
fully inspectable classical baseline, run honestly over the entire dataset
rather than a cherry-picked subset, is useful as a documented floor for
anyone deciding whether a learned model is worth the added complexity for
their own project, and as a teaching example of where simple heuristics
succeed and fail on real endoscopic images. This software's first attempt
at such a baseline — a single global Otsu threshold on the CIELAB `a`
channel — flagged 60-84% of every spot-checked frame as "polyp," because
the entire endoscopic field of view is already reddish mucosa; this failure
mode, and the per-image adaptive method that replaced it, are preserved in
the code history and documentation rather than silently fixed before anyone
saw the first attempt. Second, this project's official data source
(`datasets.simula.no`) could not be reached from the development
environment, and diagnosing why mattered: a TLS failure can mean a broken
network policy, a misconfigured local trust store, or a real problem on the
remote server, and treating all three the same way (by disabling
certificate verification) would have papered over a genuine difference.
Direct inspection with `openssl s_client -showcerts` showed the server's
own certificate chain does not match its leaf certificate's actual issuer
(`Verify return code: 21`) — a server-side misconfiguration, not a local or
network problem — and the project switched to a verified third-party
mirror instead of bypassing the check. Few small research-software projects
document this kind of provenance diagnosis explicitly; this one does, so
that the reasoning is reusable rather than rediscovered.

# State of the field

Kvasir-SEG [@Jha2020] is a widely used public benchmark for polyp
segmentation, and the dominant published approaches are deep convolutional
or transformer-based segmentation networks (for example PraNet
[@Fan2020]), commonly reporting Dice scores in the roughly 0.8-0.95 range
depending on the model and training protocol, figures this software does
not attempt to reproduce or independently verify paper-by-paper. What is
less commonly published alongside these results is a from-scratch,
dependency-light classical baseline run over the complete dataset with its
failure modes documented, rather than only its successes; this project
exists to provide exactly that reference point, together with the dataset
provenance verification (official terms of use quoted and checked directly
against the licensing source, and the TLS certificate issue diagnosed
rather than bypassed) that a learner building on Kvasir-SEG would otherwise
have to redo independently.

# Software design

`src/metrics.py` implements dice, intersection-over-union, and
precision/recall on boolean mask pairs, returning `NaN` rather than a
fabricated value when a metric is undefined (for example, both the
prediction and ground truth are empty). `src/segment.py` implements the
segmentation method described above
(`border_contrast_threshold`), with its abandoned first attempt described
in a module docstring rather than deleted without a trace.
`scripts/download_kvasir_seg.py` downloads the `MedOtter/KvasirSEG`
Hugging Face mirror's three parquet splits, decodes the embedded PNG bytes,
and writes a manifest of per-image resolutions; a documented
investigation step found the mirror's masks are encoded as pixel values
`{0, 1}` rather than the more common `{0, 255}`, which silently made every
loaded ground-truth mask read as empty until caught with `np.unique()` and
fixed before any batch numbers were computed. `batch_run.py` is the
evaluation entry point, iterating over all three splits and writing one
row per image to a CSV. `tests/` covers the metrics functions against
synthetic masks with known analytic values, and the segmentation function
against a synthetic frame with a clearly separable foreground disc, plus a
degenerate all-background case. A GitHub Actions workflow runs the test
suite on every push.

# Research impact statement

This software has not yet been cited in, or used by, external published
work; it is a newly released, solo-developed project and this statement
makes no claim to the contrary. Unlike this author's earlier projects in
the same practice series, it does not claim a novel statistical-validation
contribution; its honest scope is a complete, reproducible, from-scratch
baseline and a documented dataset-provenance audit. Concretely: the full
pipeline, from a verified-license data source through a batch evaluation of
all 1000 images, is reproducible end to end with two documented commands;
the method's own failure modes (an abandoned first segmentation attempt
that over-segmented the majority of every frame, an 8.1% complete-miss
rate in the final method, and a mean Dice of 0.382 that is honestly far
below the deep-learning literature's typical range) are reported in full
rather than only the favorable statistics; and the TLS certificate-chain
diagnosis on the official data source is preserved as a concrete, checkable
example of distinguishing a local network problem from a genuine
server-side fault before deciding how to proceed. Each tagged release is
automatically archived by Zenodo with its own DOI (e.g.
[10.5281/zenodo.25588734](https://doi.org/10.5281/zenodo.25588734)), giving
the software a stable, citable record independent of this paper's own
review outcome.

# AI usage disclosure

This software's implementation, its documentation, and this paper were
developed with substantial assistance from Claude (Anthropic), used through
the Claude Code agent. All AI-assisted code was executed against the real
downloaded Kvasir-SEG mirror data rather than accepted on inspection alone;
the headline numerical claims in this paper (the mean Dice/IoU/precision/
recall over all 1000 images, and the over-segmentation statistics for the
abandoned first method) were produced by rerunning the pipeline end to end
during the preparation of this submission, not copied from an earlier,
unverified run. The TLS certificate-chain problem on the official data
source, and the mask-encoding issue in the mirror data, were each caught by
direct inspection (`openssl s_client -showcerts`, and `np.unique()` on a
decoded mask) rather than assumed from the dataset's documentation. The
author takes full responsibility for the correctness of the released code
and of the results reported here.

# Acknowledgements

We thank the creators and maintainers of Kvasir-SEG for releasing it under
clear research and educational terms of use, and the maintainers of the
`MedOtter/KvasirSEG` Hugging Face mirror for a faithful, clearly licensed
redistribution of the dataset.

# References
