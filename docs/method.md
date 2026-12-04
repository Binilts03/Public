# Method and limitations

## Inputs, interventions and exact answers

Every PNG includes a grid of evidence-to-request links, candidate payment amounts, evidence amounts and approvals, and the printed release rules. A held request, unapproved evidence, evidence assigned more than once, empty evidence set, or amount mismatch disqualifies the request.

- **Allocation:** exchange two rows' linked evidence.
- **Hold scope:** move the hold bracket to a different contiguous set of rows.
- **Evidence reuse:** add or remove a link that makes an evidence item shared by two requests.
- **Presentation control:** redraw the reference with alternate grid color and spacing without changing rules, text, or relationships.

Each triplet contains a reference, a meaningful edit, and a presentation edit. The 54 triplets are balanced across the three mechanisms and three difficulty tiers; half the meaningful edits increase the eligible amount and half decrease it. The generator intentionally includes zero-total cases. Both solvers must agree before export. Separately, a pixel pass locates the rendered grid and recovers links and bracket occupancy without using the renderer's coordinates. This does not verify text legibility or replace independent review.

## Evaluation

A response is correct only when both the integer amount and the set of request IDs match exactly. The report separates amount, evidence, and joint accuracy. Pair accuracy requires both members to be correct; complete-group accuracy requires all three. Invalid and missing outputs stay in the denominator. The API runner stores raw responses individually, checks input hashes, does not attach the manifest, gold, triplet ordering or prior messages to prompts, and rejects changes to the configuration on resume.

Use fresh seeds when measuring models after publication, keep evaluation assets out of prompts and training material, disclose model ID, route, and access date, and do not treat a small synthetic benchmark as assurance for real payment decisions. The template-aware OCR baseline has the layout conventions and release rules in code. It is a raster extraction check, not a generic vision model or independent judge.

## Reviewer protocol

Give each reviewer a PNG plus the question only. Shuffle tasks and conceal grouping, generated labels and prior answers. Record the integer total, request IDs, whether any symbol or text is ambiguous, and reviewer notes before unblinding. Compare against gold, investigate all disagreement and separate rendering defects from interpretation disagreements. Blinded human review is not implied by automated validation.

## Model adapters

- [OpenRouter image understanding](https://openrouter.ai/docs/guides/overview/multimodal/image-understanding)
- [Ollama chat API](https://docs.ollama.com/api/chat)
- [SmolVLM2 model card](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct)

Hosted routes must be validated with a genuine image request before a paid batch. Use an account-side spending cap and verify image support, quota, and routing. For the local optional baseline install CPU PyTorch and torchvision, then `transformers==4.57.6`, Pillow and `num2words`. The runner pins the checkpoint revision. It makes no outbound calls with task images in local mode.
