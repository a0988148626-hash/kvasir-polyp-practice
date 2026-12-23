"""Baseline polyp segmentation methods, deliberately not deep learning.

This mirrors the series' established style (see spine_screw_practice,
disc-herniation-practice): a from-scratch, classical-CV baseline first,
with results reported honestly against the published deep-learning
literature rather than assumed to compete with it.

v1 (abandoned, not kept here): a global Otsu threshold on the CIELAB
`a` channel alone (redder = more likely polyp). On a 10-image spot check
this consistently flagged 60-83% of every frame as "polyp" — the whole
endoscopic view is already reddish/pink mucosa, so a single global
threshold on one channel has almost no discriminating power. Discovered by
checking `pred_area_frac` against `gt_area_frac`, not by eyeballing images.

v2 (current): estimate each image's own background color from its border
pixels (the outer ~4% margin), then threshold on each pixel's Lab-space
distance from that background. This adapts both the reference color and
the cut level per image, rather than assuming one global decision works
for every frame. Still fails on some individual frames (dice=0 on 3 of the
first 15 training images spot-checked — the thresholded region usually
ends up locked onto a specular highlight or a differently-colored fold
instead of the polyp), and its mean Dice on the full dataset is reported
honestly in the README rather than cherry-picked from easy cases.
"""
from __future__ import annotations

import numpy as np
from skimage import color, filters, morphology, measure


def border_contrast_threshold(rgb: np.ndarray, border_frac: float = 0.04) -> np.ndarray:
    lab = color.rgb2lab(rgb)
    h, w = lab.shape[:2]
    m = max(2, int(border_frac * min(h, w)))

    border_mask = np.zeros((h, w), dtype=bool)
    border_mask[:m, :] = True
    border_mask[-m:, :] = True
    border_mask[:, :m] = True
    border_mask[:, -m:] = True
    bg_mean = lab[border_mask].mean(axis=0)

    dist = np.linalg.norm(lab - bg_mean, axis=-1)
    thresh = filters.threshold_otsu(dist)
    mask = dist > thresh

    mask = morphology.remove_small_objects(mask, max_size=200)
    mask = morphology.remove_small_holes(mask, max_size=200)
    mask = morphology.closing(mask, morphology.disk(3))

    labeled = measure.label(mask)
    if labeled.max() == 0:
        return mask
    regions = measure.regionprops(labeled)
    largest = max(regions, key=lambda r: r.area)
    return labeled == largest.label
