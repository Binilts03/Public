# Innodata AI Hackathon: Review-State Reasoning Factory

**Track:** Visual Task Factory  
**Title:** Review-State Reasoning Factory

**Short description:** A synthetic visual benchmark that asks a model to identify the request that satisfies the checklist, scope, or evidence rules shown on a board. A rule-relevant edit changes the answer; a presentation-only edit preserves it. This tests whether a model follows the visible conditions rather than choosing a request that merely looks plausible.

## Dataset and verification

- 189 synthetic images in 63 matched triplets: 27 pilot images and 162 evaluation images.
- Each triplet contains a reference board, an edit that changes the correct request ID, and a redraw that preserves it. The generator requires a plausible alternative that each tested condition rules out.
- A separately implemented verifier reconstructed and solved all 189 rendered images. The condition audit passed and all 18 regression tests passed. A clean regeneration reproduced the frozen dataset files byte-for-byte.
- No client data or real approvals are used. For an independent model run, provide only the individual image and its question; keep reference answers, seeds, and triplet membership out of the prompt.

## Model evidence and limits

| Run | Exact request IDs | Complete triplets |
| --- | ---: | ---: |
| Exploratory GPT-6.2 assessment in the development chat, evaluation split | 161/162 | 53/54 |
| Separate local Qwen3-VL-2B Q8 smoke test, nine pilot images | 6/9 | 1/3 |

The GPT-6.2 result was recomputed from saved contact-sheet responses. It was not a blinded, isolated per-image run. The Qwen test used individual images and all nine responses were valid; it is too small to rank models or draw conclusions by task family. The archived assessment's only reported error was on an evidence case where both alternative checks failed. There is no full independent model run on the 162 evaluation images or blinded human review. Do not pool the two runs or reuse the earlier Release Board scores.

## Portal materials

- **Public repository:** [Review-State frozen release and reproduction instructions](https://github.com/Binilts03/Public/tree/da20dff846b3ff9c57b8e0d70a6e1157dec29dde/review-state-release).
- **Technical documentation:** `EVALUATION_REPORT.md` and `RUN_WITHOUT_CODEX.md` inside the verified release archive. The release instructions also cover generation checks and scoring.
- **Demo:** Upload `innodata-review-state-demonstration-final.mp4`, not the earlier Release Board demo.
- **AI-use disclosure:** ChatGPT assisted with design, implementation, testing, documentation, and the demo. The separate Qwen pilot ran locally without paid API calls.
