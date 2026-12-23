import numpy as np

from src.metrics import dice, iou, precision_recall


def test_dice_perfect_overlap():
    m = np.zeros((10, 10), dtype=bool)
    m[2:6, 2:6] = True
    assert dice(m, m) == 1.0
    assert iou(m, m) == 1.0


def test_dice_no_overlap():
    a = np.zeros((10, 10), dtype=bool)
    a[0:4, 0:4] = True
    b = np.zeros((10, 10), dtype=bool)
    b[6:10, 6:10] = True
    assert dice(a, b) == 0.0
    assert iou(a, b) == 0.0


def test_dice_partial_overlap_known_value():
    a = np.zeros((10, 10), dtype=bool)
    a[0:4, 0:4] = True  # 16 px
    b = np.zeros((10, 10), dtype=bool)
    b[2:6, 2:6] = True  # 16 px, overlap is [2:4,2:4] = 4 px
    assert dice(a, b) == 2 * 4 / (16 + 16)
    assert iou(a, b) == 4 / (16 + 16 - 4)


def test_both_empty_is_nan():
    z = np.zeros((5, 5), dtype=bool)
    assert np.isnan(dice(z, z))
    assert np.isnan(iou(z, z))


def test_precision_recall_known_values():
    pred = np.zeros((4, 4), dtype=bool)
    pred[0:2, 0:2] = True  # 4 px predicted positive
    gt = np.zeros((4, 4), dtype=bool)
    gt[0:1, 0:4] = True  # 4 px actual positive, overlap = 2 px (row 0, cols 0-1)
    precision, recall = precision_recall(pred, gt)
    assert precision == 2 / 4
    assert recall == 2 / 4


def test_precision_recall_no_predictions_is_nan_precision():
    pred = np.zeros((4, 4), dtype=bool)
    gt = np.zeros((4, 4), dtype=bool)
    gt[0, 0] = True
    precision, recall = precision_recall(pred, gt)
    assert np.isnan(precision)
    assert recall == 0.0
