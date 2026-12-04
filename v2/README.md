# Release Board v2

An intentionally simpler replacement benchmark, not a relabeling of the original audit workboards. A fixed 760×492 image uses four rows, large text, no color-only semantics, and one question per task. Responses are exactly one of A, B, D, F.

| Task family | Skill being tested | Answer-changing edit |
|---|---|---|
| Read status | Bind a visible status to a request | Move READY to a different row |
| Clear hold | Apply an AND rule over two columns | Swap CLEAR and HOLD between two approved rows |
| Unique evidence | Check a cross-row duplicate, including pending rows | Swap evidence IDs across the two approved rows, leaving the pending rows unchanged |

Each triplet contains reference A, decisive edit B, and an A redraw C that changes palette only. The flattened, position-free transcription is identical across the triplet; a deterministic responder seeing only that transcription cannot answer both A and B correctly. In the reuse family, removing uniqueness makes the predicted eligibility set identical for A and B. Candidate IDs are counterbalanced in the holdout. The solver and a separate per-row oracle must agree before export. Data are synthetic and should not be used to authorize payments.

## Reproduce

From the repository root on Linux with Python 3.12, Pillow 13 and DejaVu Sans fonts:

```sh
python -m unittest discover -s v2 -v
python v2/factory.py --out run-release-pilot --seed 2026120401 --groups-per-family 4
python v2/factory.py --out run-release-holdout --seed 2026120402 --groups-per-family 12 --exclude-layouts-from run-release-pilot
python v2/audit_raster.py run-release-pilot
python v2/audit_raster.py run-release-holdout
```

The audit uses a fixed row crop and Tesseract (English language data required). It compares all raster-recognized fields and rescored answers with the manifests. This is layout-aware automated verification, not human blinded review. Use a private fresh seed for independent evaluation after release and keep each triplet together in one split.

## Calibration gate

Before reading the model output, freeze the palette/layout, pilot and holdout. The pilot evaluates 18 images (two triplets per family) and six matched structured controls (A/B of the first triplet per family). Require 100% field and label agreement on both splits; no cross-split row-order overlap within any family; at least 4/6 exact status-reading images; and at least 5/6 matched structured controls. Report exact item and complete-triplet accuracies even if low, and do not select examples by their model result. If the calibration gate fails, this is a development candidate, not a submission-ready dataset.

The optional harness in `eval_local.py` uses a loopback llama.cpp server aliased as `Qwen3-VL-2B-Instruct-Q8_0` on port 17807. Use the pinned GGUF revision `ea6a11058182570be6436b9a2e4ee7f7b49f908d`, server b12977, and image minimum 512 tokens. For image-only calls, no gold, structured facts, or grouping data are placed in prompts. JSON grammar restricts outputs to a valid request ID. A tiny local model is a calibration baseline, not a frontier claim.

## Submission candidate: focused core

The three-family development gate did not qualify: the first local model answered 4/6 structured controls correctly and missed both reuse controls. That establishes a rule/response limitation for the local model, not a PNG problem. Reuse is retained as a separately documented optional diagnostic, not mixed into the core score.

Freeze a new, two-family pilot and a held-out score set. Their row orders are disjoint from the first pilot and each other within each family. The core gates, fixed before its model run, require all raster checks, at least 4/6 status-reading images, at least one correct hold A/B pair, and all four matched structured controls (`core_gate.py`). Run the 108-image holdout only after the pilot passes. Report images and triplets separately, including all invalid or missing cases. The core deliberately measures release-status reading and hold-rule reasoning, not duplicate detection or arithmetic.

```sh
python v2/factory.py --out run-release-core-pilot --seed 2026120403 --groups-per-family 2 \
  --family read_status --family clear_hold --exclude-layouts-from run-release-pilot
python v2/factory.py --out run-release-core-holdout --seed 2026120404 --groups-per-family 18 \
  --family read_status --family clear_hold --exclude-layouts-from run-release-pilot \
  --exclude-layouts-from run-release-core-pilot
python v2/audit_raster.py run-release-core-pilot >run-release-core-pilot/raster-audit.json
python v2/audit_raster.py run-release-core-holdout >run-release-core-holdout/raster-audit.json
python v2/eval_local.py --dataset run-release-core-pilot --out run-release-core-pilot-results \
  --groups-per-family 2 --controls
python v2/core_gate.py run-release-core-pilot run-release-core-holdout run-release-core-pilot-results
python v2/eval_local.py --dataset run-release-core-holdout --out run-release-core-holdout-results \
  --groups-per-family 18
```
