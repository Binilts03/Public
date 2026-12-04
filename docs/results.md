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
