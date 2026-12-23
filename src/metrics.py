"""Binary segmentation metrics for polyp masks.

All functions take boolean numpy arrays of the same shape (mask, not
probability maps) and return a scalar. NaN is returned, never a fabricated
number, when a metric is mathematically undefined for the given pair (e.g.
both masks empty for IoU).
"""
from __future__ import annotations

import numpy as np


def dice(pred: np.ndarray, gt: np.ndarray) -> float:
    pred = pred.astype(bool)
    gt = gt.astype(bool)
    inter = np.logical_and(pred, gt).sum()
    total = pred.sum() + gt.sum()
    if total == 0:
        return float("nan")
    return 2.0 * inter / total


def iou(pred: np.ndarray, gt: np.ndarray) -> float:
    pred = pred.astype(bool)
    gt = gt.astype(bool)
    inter = np.logical_and(pred, gt).sum()
    union = np.logical_or(pred, gt).sum()
    if union == 0:
        return float("nan")
    return inter / union


def precision_recall(pred: np.ndarray, gt: np.ndarray) -> tuple[float, float]:
    pred = pred.astype(bool)
    gt = gt.astype(bool)
    tp = np.logical_and(pred, gt).sum()
    fp = np.logical_and(pred, ~gt).sum()
    fn = np.logical_and(~pred, gt).sum()
    precision = float("nan") if (tp + fp) == 0 else tp / (tp + fp)
    recall = float("nan") if (tp + fn) == 0 else tp / (tp + fn)
    return precision, recall
