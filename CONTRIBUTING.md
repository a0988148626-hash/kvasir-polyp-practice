# Contributing

This started as a solo learning project (see `README.md` for the full,
honest development history, including the abandoned first segmentation
attempt and the mask-encoding and TLS-certificate issues found along the
way) and is maintained by a single author, but issues and pull requests
from anyone are welcome.

## Reporting a bug or requesting a feature

Please open a GitHub issue. Useful things to include:

- what you ran (the exact `scripts/download_kvasir_seg.py` or
  `batch_run.py` command) and what dataset split or image you used
- what you expected vs. what happened
- your Python version

If you hit a very low dice score on a specific image, that may well be a
real, already-documented limitation (8.1% of images score dice=0 with the
current method) rather than a new bug — see the README's "驗證結果"
section first.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Install dependencies: `pip install -r requirements.txt`.
3. Run `pytest tests/ -v` and make sure everything passes before and after
   your change.
4. If you change behaviour in `src/`, add or update a test under `tests/`
   covering it. If you change a documented result or limitation, update
   the relevant section of `README.md` rather than deleting the
   surrounding discussion — this project's documentation style is to keep
   a running, honest record of what changed and why (including negative
   results), not just the current numbers.
5. If you add a new segmentation method, please also run it over the full
   1000-image dataset with `batch_run.py` and report the honest mean/median
   dice, IoU, precision, and recall — not just a few cherry-picked
   examples, which is exactly the trap this project's own first attempt
   (a global Otsu threshold) would have fallen into if it hadn't been
   checked that way.
6. Open a pull request describing what changed and, if relevant, why.

## Code style

Plain, readable Python; no particular style tool is enforced yet. Comments
are mostly in Traditional Chinese, explaining *why* a design choice was
made (not restating what the code already says); feel free to write new
comments in English or Chinese.

## License

By contributing, you agree that your contribution will be licensed under
this project's MIT license (see `LICENSE`). Note this covers the project's
own code only — the Kvasir-SEG dataset itself has its own research/
educational terms of use (see README.md), which this license does not
change.
