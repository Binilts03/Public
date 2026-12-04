# Nemotron retry: evidence reuse in isolation

The [reference PNG](../examples/example-a.png) and [corrected PNG](../examples/reuse-isolated-b.png) differ by one assignment: E2, used by R1, is also attached to R4. R4 is already ineligible and R1's sum remains INR 3,400. Without the uniqueness rule, both boards release R1 for INR 3,400; with the rule, the corrected board releases nothing. Two solvers and PNG-only OCR plus rules agreed.

On 4 December 2026, Nvidia served four fresh calls on OpenRouter's `nvidia/nemotron-3.5-super-vl:free` route. Each call reported zero cost; all four outputs matched the JSON schema. The image conditions contained the original question, answer-format instruction and the PNG. The structured conditions replaced the PNG with the same rules, amounts, link IDs, approval and hold facts, with no reference answers. Temperature was zero, reasoning effort was set to none, and the token cap was 1,024. The study is a two-case diagnostic, not a benchmark rerun.

| Board | Gold | PNG response | Structured-text response |
|---|---|---|---|
| A, reference | INR 3,400; R1 | INR 12,600; R1, R2 | INR 6,800; R1, R2 |
| B, isolated reuse | INR 0; none | INR 3,400; R1 | INR 6,800; R1, R2 |

Nemotron scored **0/2 exact under both modalities**. On the corrected image its answer happened to equal the solver with the uniqueness rule removed; this does not show the cause of its choice. The structured answers did not change after the decisive edit and their stated totals do not equal the real amounts for the named IDs (R1 + R2 is INR 9,500). These errors occurred even when reading the image was not required; image legibility alone cannot account for this pair. These four requests do not establish how much of the original 45-case error rate was due to layout, extraction, or rule application.

The original set and its published scores are unchanged. The [dataset audit](dataset-audit.md) documents the original confound and the proposed gate for a revised set.
