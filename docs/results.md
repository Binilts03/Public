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

## Observed: Nemotron Super VL on OpenRouter's free route

On 4 December 2026, OpenRouter routed all 45 image requests to Nvidia's `nvidia/nemotron-3.5-super-vl:free` endpoint. The model and endpoint catalog both showed zero pricing, fallback was disabled, and each response reported zero cost. The free-account run was capped at 45 images across 15 complete triplets. These came from reproduction seed `20261204`; selected zero-based group IDs were `0, 2, 6, 8, 12, 14, 18, 20, 24, 26, 30, 32, 38, 44, 50`. The subset is not evenly stratified: six allocation triplets, six hold-scope triplets and three evidence-reuse triplets.

The runner sent only the PNG and question plus the answer-format instruction. JSON schema was required, temperature was zero, reasoning effort was set to none, and the maximum output was 1,024 tokens.

| Metric | Observed |
|---|---:|
| Valid responses | 45/45 |
| Exact amount | 1/45 |
| Exact supporting IDs | 2/45 |
| Exact amount and IDs together | 0/45 |
| Complete correct triplets | 0/15 |
| Reported API cost | $0 |

This shows failure on this image-only protocol, not a general claim about the model. The result cannot distinguish misreading figures or links from applying the rules incorrectly. Structured-input controls and blinded human review are still needed to separate these explanations.

See the [dataset validity audit](dataset-audit.md) for the independent field checks, the evidence-reuse confound and the nine-case structured-input Qwen control. Do not interpret the published demo as isolating evidence reuse.
