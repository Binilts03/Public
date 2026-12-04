# Verification and model results

The reproduction suite contains 162 synthetic PNGs in 54 triplets. The generator verified independent solver agreement and recovered visual links and holds from rendered pixels. These are dataset checks, not model inference. No authenticated frontier-model run or blinded human review is claimed.

The published examples illustrate the protocol and must not be included in a blind held-out trial.

## Observed: template-aware Tesseract and rules

| Metric | Observed |
|---|---:|
| Amount and evidence both correct | 162/162 |
| Valid responses | 162/162 |
| Reference and decisive edit both correct | 54/54 |
| Reference and redraw both correct | 54/54 |
| All three versions correct | 54/54 |

The baseline used image pixels to recover markers and hold scope, Tesseract to transcribe requests and evidence, and fixed rules to compute eligibility. It read no reference answers before scoring. It shows that these generated tasks are solvable by a layout-aware system under the benchmark's own conventions; it is not evidence that general OCR, humans, or frontier models perform the same way.

## Observed: local SmolVLM2 format smoke test

We ran [SmolVLM2‑500M](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct) at revision `4cde9d208e19519c36917aa170fffc7e381aa0ad` on CPU, with greedy decoding and the runner's 80-new-token limit. The pilot used 27 images: one complete triplet per mechanism/tier combination from the 162-image reproduction set (seed `20261204`; zero-based group index `% 6 == 2`).

| Metric | Observed |
|---|---:|
| Transport/inference responses | 27/27 |
| Parseable JSON responses | 0/27 |
| Exact amount and supporting IDs | 0/27 |
| Complete triplets | 0/9 |

This is an output-format failure under this model and decoding configuration. It does **not** establish that the model could not read the image or reason about the rules. We stopped the small-model pilot rather than extrapolate to all 162 images. A follow-up should verify structured output under a separate pilot protocol before measuring frontier-model accuracy.
