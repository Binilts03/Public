# Dataset validity audit

The gold answers and the specificity of the experiment are different questions. The first survived this audit; the second needs a repair.

## What was checked on the original 162 images

- Template-aware extraction from the original PNGs reproduced the intended request and evidence amounts, approval statuses, link positions, and hold rows on **162/162** images. The OCR uses known layout conventions and upscales cropped text; this is an automated field-fidelity check, not a human readability study. The separate OCR-plus-rules baseline also reproduced **162/162** exact answers.
- No gold-label mismatch was found. The check compared each extracted field, not just the final amount, against the generation manifest. A manually traced 12-column board also matched the expected INR 20,500 from R5 and R6.
- Native sizes ranged from 614 to 1,906 pixels wide. An 18 px source font becomes roughly 7 px nominal if the widest board is resized to 768 px. We did not observe the hosted provider's internal resize, so text size and row/column alignment are plausible contributors, not established causes. No blinded human review was completed.
- The 45 hosted Nemotron responses were all valid JSON, but on **30/45** the returned total did not equal the sum of the real request amounts for the IDs the model itself named. Parsing or the choice of gold eligibility rules alone cannot explain this consistency failure. Wrong transcription and arithmetic are both possible.

## Confirmed design flaw: evidence-reuse is not always isolated

We removed the uniqueness test from an otherwise unchanged rule solver and rescored all 18 original evidence-reuse A/B pairs. In **10/18**, the eligible amount still changed, so those interventions do not isolate the uniqueness rule. In **5/18**, the solver still obtained both exact totals and both supporting ID sets without enforcing uniqueness at all. The published demo is one of those five.

In [the demo example](example.md), adding E3 to R1 makes it shared with R4 and also raises the linked total for R1 from INR 3,400 to INR 12,900. Both violate separate release rules. This does not make the answer wrong, but it makes the demonstration non-diagnostic for reuse. The confound is specific to the reuse mechanism and cannot explain the failures on allocation and hold-scope cases.

## Candidate fix and next experiments

Keep the v1 results and seeds unchanged. For a v2 reuse pair, require the exact answer to differ with uniqueness enabled and stay identical if that rule is disabled. For example, start from the demo reference but add a second E2 assignment to the already-unreleasable R4, not E3 to R1. R1's inputs still sum to INR 3,400; only uniqueness now blocks it. An in-memory candidate generator satisfied the acceptance rule for all **54/54** reuse triplets over three seeds (18 per seed), without replacing any v1 images.

For the next evaluation, use the same model and cases for (1) original versus large-type, smaller-panel renders with the same facts and (2) image versus correct structured transcription. Have a reviewer independently transcribe and solve image-only cases before opening the gold. These conditions test layout sensitivity, combined rule/arithmetic performance, and human readability separately. Controlled image pairs follow the general principle of [complementary examples in VQA v2](https://arxiv.org/abs/1612.00837), but the audit and evidence-reuse rule test above are specific to this dataset.

## Matched structured-input control

Local Qwen3-VL-2B Q8 received the same nine reference boards twice (one from each mechanism/tier combination): once as the original image and once as exact text listing the amounts, approvals, links, hold status and original rule text. The structured input contained no gold answers. Same model, greedy decoding, output grammar and 128-token cap in both conditions. The image condition got 0/9 exact amounts and 0/9 exact ID sets; the structured condition got **1/9** exact amounts and **0/9** exact ID sets. Joint accuracy was **0/9 in both**. Removing the need to read the PNG did not rescue this local model's exact task performance on this sample. This is not a matched control for the hosted Nemotron model, and does not establish that font size or layout is irrelevant.
