# Demo transcript

## 1. Will the model follow the evidence?

A payment workboard can show the same amounts and the same labels but lead to a different decision. AuditBoard Bench generates controlled visual tasks that test whether a model follows the evidence instead of guessing from the text.

## 2. Read the workboard.

Each row is a payment request. Each column is an evidence record. A dot connects the two. A request can be released only if its evidence is approved, its amounts match, the evidence is not shared, and the request is not on hold.

## 3. Change one fact.

In the reference image, request one is eligible for three thousand four hundred rupees. This image adds a second assignment to its evidence. That is enough to invalidate the release. The correct answer is now zero, even though the printed figures are unchanged.

## 4. Now change nothing that matters.

In the third image the spacing and grid color change. The evidence assignments and amounts do not. Request one is eligible again. Getting the first picture right is not enough. A model has to react to the right change and ignore the other one.

## 5. 162 images. 54 controlled triplets.

The generator makes fifty four triplets across three mechanisms and three difficulty tiers. A row oriented solver and a column oriented solver must agree. A separate validator recovers the grid, links, and hold markers directly from the image.

## 6. Score the decision and its evidence.

Each model request contains one image and one question. The model returns an amount and the request identifiers. We keep missing and invalid responses in the denominator, and report accuracy on the reference, decisive edit, redraw, and full group.

## 7. A baseline, not a frontier claim.

A template aware OCR and rules baseline solved all one hundred sixty two generated images. It knows the workboard layout and release rules, so this is a narrow baseline, not a frontier model result. Blinded human review is not claimed.

## 8. Run it on a fresh seed.

The repository contains the generator, tests, three worked images, and a resumable model runner. Generate a new seed, isolate the answer files from the model, and score every attempted image. Use the triplets to inspect where a model loses track of the evidence.
