"""Download the Kvasir-SEG dataset.

The official release (datasets.simula.no/kvasir-seg) could not be reached
directly from this environment: the site's own TLS certificate chain is
misconfigured (it serves a stale intermediate that doesn't match its actual
leaf certificate issuer, confirmed with `openssl s_client -showcerts`;
`Verify return code: 21`). This is a server-side problem, not something a
different CA bundle or a retry fixes, and we do not disable TLS verification
to work around it.

Fallback: the Hugging Face mirror `MedOtter/KvasirSEG`, whose README quotes
the official Kvasir-SEG Terms of Use verbatim (research/educational use;
commercial use needs written permission; cite the dataset paper). This mirror
serves an 800/100/100 train/val/test split with masks already binarised to
ids 0/1, rather than the original un-split 1000 images + bounding-box JSON.
That split boundary was chosen by the mirror's uploader, not by us from the
official per-image list, which is recorded honestly in the README.
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

import pandas as pd
from huggingface_hub import hf_hub_download
from PIL import Image

REPO_ID = "MedOtter/KvasirSEG"
SPLITS = {
    "train": "data/train-00000-of-00001.parquet",
    "val": "data/val-00000-of-00001.parquet",
    "test": "data/test-00000-of-00001.parquet",
}


def main(out_dir: str) -> None:
    out_root = Path(out_dir)
    manifest_rows = []

    for split, repo_path in SPLITS.items():
        print(f"[{split}] downloading parquet...", flush=True)
        local_parquet = hf_hub_download(
            repo_id=REPO_ID, repo_type="dataset", filename=repo_path
        )
        df = pd.read_parquet(local_parquet)
        print(f"[{split}] {len(df)} rows, columns={list(df.columns)}", flush=True)

        img_dir = out_root / split / "images"
        mask_dir = out_root / split / "masks"
        img_dir.mkdir(parents=True, exist_ok=True)
        mask_dir.mkdir(parents=True, exist_ok=True)

        for i, row in df.iterrows():
            img_bytes = row["image"]["bytes"] if isinstance(row["image"], dict) else row["image"]
            mask_bytes = row["mask"]["bytes"] if isinstance(row["mask"], dict) else row["mask"]
            img = Image.open(io.BytesIO(img_bytes))
            mask = Image.open(io.BytesIO(mask_bytes))

            fname = f"{split}_{i:04d}.png"
            img.save(img_dir / fname)
            mask.save(mask_dir / fname)
            manifest_rows.append({"split": split, "file": fname, "width": img.width, "height": img.height})

        print(f"[{split}] wrote {len(df)} image/mask pairs", flush=True)

    manifest = pd.DataFrame(manifest_rows)
    manifest.to_csv(out_root / "manifest.csv", index=False)
    print(f"Total: {len(manifest)} image/mask pairs. Manifest: {out_root / 'manifest.csv'}")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    main(out)
