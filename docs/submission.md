# Innodata AI Hackathon: AuditBoard Bench, Release Board edition

**Track:** Visual Task Factory  
**Title:** AuditBoard Bench: Does a vision model follow a payment hold?

**Short description:** A synthetic visual task factory that tests whether a model can read a release status, bind approval and hold fields to the same request, change its answer after a meaningful edit, and preserve it after a cosmetic edit.

**What it does:** Each board has four request rows. One family asks the model to identify the request marked READY. The other asks it to identify the request that is both APPROVED and CLEAR. For each case, the factory produces a reference board, an intervention that swaps which row qualifies without changing the visible word counts, and a redraw whose answer stays the same. Cases use explicit labels, large type, and no color-only distinctions.

**How we verified it:** The evaluation set contains 108 images in 36 triplets; a separate 12-image pilot uses disjoint row layouts within each family. A rule engine and a separately implemented oracle agree before an image is exported. Layout-aware OCR then re-reads the PNGs, verifies each field and recomputes the answer. All 120 core PNGs passed this check. It is not an independent human review. Gold answers are kept out of all image-model requests and distributed separately from model inputs.

**Observed model results:** Local Qwen3-VL-2B got 108/108 held-out IDs and 36/36 whole triplets correct. The 12-image pilot and four text controls all passed. This is a capability check, not a frontier comparison.

**How to interpret results:** Use exact request-ID accuracy, correct reference/intervention pairs, and complete-triplet accuracy. A deterministic responder given only the unordered text fields cannot get both members of a decisive pair right. These tasks are an interpretable capability calibration suite, not a frontier leaderboard, a human readability study, or payment authorization software. The original multi-rule/arithmetic experiment and its confound are documented separately rather than pooled into the new score.

**Development disclosure:** ChatGPT assisted with design, implementation, testing, documentation, and the synthetic-narration demo. This submission uses no client data or real payment records. The evaluation uses a locally run open-weight model; no paid API calls were needed for the rebuilt dataset.

**Portal materials:** Use the public `auditboard-bench` branch, the technical report, and the new Release Board MP4. The older reconciliation demo is superseded. Use the judge archive if the organizer requests dataset files, and the input-only archive for anyone running independent inference.
