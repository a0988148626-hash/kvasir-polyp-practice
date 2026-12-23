"""Run the classical-CV baseline over the whole downloaded Kvasir-SEG mirror
split and write per-image Dice/IoU/precision/recall to a CSV.

Usage: .venv/bin/python batch_run.py [data_root] [out_csv]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from src.metrics import dice, iou, precision_recall
from src.segment import border_contrast_threshold


def load_mask(path: Path) -> np.ndarray:
    # The downloaded masks are stored with pixel values 0/1 (not 0/255);
    # verified directly with np.unique() before writing this loader, since
    # a naive `> 127` threshold would silently treat every mask as empty.
    m = np.array(Image.open(path).convert("L"))
    return m > 0


def main(data_root: str, out_csv: str) -> None:
    root = Path(data_root)
    rows = []

    for split in ("train", "val", "test"):
        img_dir = root / split / "images"
        mask_dir = root / split / "masks"
        if not img_dir.exists():
            continue
        files = sorted(img_dir.glob("*.png"))
        print(f"[{split}] {len(files)} images", flush=True)

        for f in files:
            rgb = np.array(Image.open(f).convert("RGB"))
            gt = load_mask(mask_dir / f.name)
            pred = border_contrast_threshold(rgb)

            d = dice(pred, gt)
            j = iou(pred, gt)
            p, r = precision_recall(pred, gt)
            rows.append(
                {
                    "split": split,
                    "file": f.name,
                    "width": rgb.shape[1],
                    "height": rgb.shape[0],
                    "gt_area_frac": gt.mean(),
                    "pred_area_frac": pred.mean(),
                    "dice": d,
                    "iou": j,
                    "precision": p,
                    "recall": r,
                }
            )

    df = pd.DataFrame(rows)
    out_path = Path(out_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} rows to {out_path}")


if __name__ == "__main__":
    data_root = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    out_csv = sys.argv[2] if len(sys.argv) > 2 else "outputs/batch_results.csv"
    main(data_root, out_csv)
