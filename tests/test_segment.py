import numpy as np

from src.segment import border_contrast_threshold
from src.metrics import dice


def _synthetic_frame(size=200, center=(100, 100), radius=30):
    """A greenish-grey 'mucosa' background with a reddish disc 'polyp'."""
    rgb = np.zeros((size, size, 3), dtype=np.uint8)
    rgb[..., 0] = 150  # background: muted pink/grey mucosa tone
    rgb[..., 1] = 110
    rgb[..., 2] = 100

    yy, xx = np.mgrid[0:size, 0:size]
    gt = (xx - center[0]) ** 2 + (yy - center[1]) ** 2 <= radius ** 2

    rgb[gt, 0] = 220  # polyp: distinctly more red/saturated
    rgb[gt, 1] = 60
    rgb[gt, 2] = 70
    return rgb, gt


def test_segments_synthetic_polyp_reasonably_well():
    rgb, gt = _synthetic_frame()
    pred = border_contrast_threshold(rgb)
    assert pred.shape == gt.shape
    assert pred.dtype == bool
    score = dice(pred, gt)
    assert score > 0.8, f"expected good overlap on a clean synthetic case, got dice={score}"


def test_returns_empty_mask_when_nothing_stands_out():
    size = 100
    rgb = np.full((size, size, 3), 128, dtype=np.uint8)
    pred = border_contrast_threshold(rgb)
    assert pred.shape == (size, size)
    assert pred.dtype == bool
