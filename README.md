# AuditBoard Bench

**Current Innodata entry: Review-State Reasoning Factory**

Review-State tests whether a vision model can find the request that satisfies visible checklist, scope, and evidence rules. The frozen release contains **189 synthetic images in 63 triplets**: 27 pilot images and 162 evaluation images.

- [Frozen release and reproduction instructions](review-state-release/README.md)
- [Submission write-up and evaluation limitations](docs/submission.md)

[Release Board (v2)](v2/README.md) and its [results](v2/RESULTS.md) are retained as a separate earlier experiment. Its scores and demo do not belong to Review-State.

## Original payment-reconciliation benchmark

**Can a vision model follow the evidence, or is it just reading the amounts?**

AuditBoard Bench generates synthetic payment reconciliation workboards. A model sees a PNG and must return the exact total eligible for release and the IDs that support it. No live records, personal data, or transactions are used.

![Synthetic reconciliation workboard](examples/example-a.png)

A workboard places amounts, approvals, evidence links, and hold brackets in one image. A one-dot edit can change which payments are eligible without changing the visible text. Changing the presentation alone should leave the answer unchanged.

## Reproduce

Use Linux/WSL, Python 3.12, and DejaVu Sans fonts (`fonts-dejavu-core` on Debian/Ubuntu). Set `AUDITBOARD_FONT_DIR` if the fonts are installed elsewhere.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -v
python benchmark.py --seed 20261204 --out run-main
```

The generator writes 162 PNGs in 54 triplets: six for each combination of three mechanisms and three difficulty tiers. A fresh output path is required. The evaluator receives only the task question and individual PNG. Keep `run-main/private/`, seeds for future held-out trials, and evaluation logs out of model prompts. The published seed is a reproduction seed, not a secure benchmark split.

```sh
# Set OPENROUTER_API_KEY securely in your environment. Start with one real image.
python evaluate.py --provider openrouter --model YOUR_IMAGE_MODEL \
  --public run-main/public --out run-openrouter --limit 1
# Resume the same configuration without --limit for the full set.
python score.py run-main/private/answers.json run-openrouter/responses.json
# Optional OCR/rule baseline, using a local Tesseract binary with English data:
python ocr_baseline.py run-main/public run-main/ocr-responses.json
python score.py run-main/private/answers.json run-main/ocr-responses.json
```

The runner also supports Ollama Cloud (`--provider ollama`, `OLLAMA_API_KEY`) and a pinned local SmolVLM2 checkpoint. See [method and limitations](docs/method.md), [results](docs/results.md), and [the annotated example](docs/example.md).

This is an Innodata Visual Task Factory prototype, not payment approval software. ChatGPT assisted with implementation, tests, docs, and demo production. Results are reported only for runs actually performed.
