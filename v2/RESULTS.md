# Release Board: verified results

Use this edition for the Innodata entry. The original arithmetic and evidence-reuse experiment remains documented separately; its results are not pooled with this one.

## Dataset checks

12 pilot images and 108 held-out images (36 triplets) were generated from frozen seeds. Pilot and holdout row orders do not overlap within either task family. A fresh regeneration reproduced every image and manifest byte-for-byte. Layout-aware Tesseract read-back verified all fields and rescored all 120 core images exactly. Deliberately changing the correct row's hold status was rejected by the verifier. For every hold board, dropping either approval or clear status leaves two eligible rows; applying both leaves exactly one.

Because the A/B word multiset is identical in every pair, a deterministic answer based on unordered words alone cannot answer both correctly. The majority-ID baseline below uses the holdout class frequencies as a retrospective upper bound for a constant answer.

## Free local model evaluation

Qwen3-VL-2B-Instruct Q8_0, GGUF revision `ea6a11058182570be6436b9a2e4ee7f7b49f908d`, llama.cpp b12977, CPU, minimum 512 image tokens, 48 output tokens, greedy decoding, and one request-ID JSON output. Input was only the PNG, question, and output instruction. The core pilot passed: 12/12 images, including both decisive hold pairs, and 4/4 matched structured controls.

| Held-out family | Exact IDs | Exact reference/edit pairs | Complete correct triplets | Constant-ID baseline |
|---|---:|---:|---:|---:|
| Read the status | 54/54 | 18/18 | 18/18 | 16/54 |
| Approval and hold rule | 54/54 | 18/18 | 18/18 | 16/54 |
| Combined | 108/108 | 36/36 | 36/36 | 32/108 (family-specific) |

All 108 calls returned a valid request ID, with zero missing or invalid outputs. The holdout was evaluated locally, without paid inference. The archived judge package contains the full responses and model configuration. The run resumed from saved records; the dataset and inference settings were unchanged.

## Uses and limits

The core is a reproducible capability check on legible boards. It does not measure arithmetic, benchmark frontier reasoning, or establish human accuracy. There was no blinded human review. A high score on these tasks is evidence that the tested model can handle these specific layouts and rules; it should not be used as a ranking among stronger models without a separate, harder and independently calibrated tier.

## Optional harder diagnostic: duplicated evidence

The identical local model also attempted two development triplets (six images) from the rebuilt, isolated uniqueness family, and the two matched structured controls for the first triplet. It answered **3/6 images** exactly, **0/2 complete triplets**, and **0/2 structured controls**. All eight outputs were valid. This small diagnostic was kept outside the core: it shows the model did not merely have difficulty reading the image, and provides a direction for harder future cases. It is not a held-out model accuracy estimate.
