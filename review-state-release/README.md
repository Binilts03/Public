# Review-State Reasoning Factory — frozen release (2.0.0)

This is a separate dataset release alongside the existing AuditBoard Bench and its v2 diagnostic. Neither the existing benchmark nor its evaluation results have been replaced.

The frozen package contains 189 synthetic images (27 pilot, 162 evaluation), 63 counterfactual groups, questions, reference answers, generator, verifier, scoring and evaluation runners, 18 regression tests, technical documentation, and recorded exploratory assessment evidence.

## Reassemble the exact release

The archive is stored in 18 binary segments because a single-file transfer exceeded the available connector's practical payload limit. Run the following from this directory with Python 3:

```sh
python assemble_release.py
python -m zipfile -e innodata-review-state-release-with-evaluation-workflow.zip extracted
cd extracted
python -m pip install -r requirements.txt
python -m unittest -v
python verify.py dataset
python audit.py dataset
```

The assembler checks the full archive SHA-256 before writing it. The source ZIP contains 230 files and is byte-identical to the previously delivered release archive when reconstructed from these verified segments. The workflow inside the archive is not enabled on this branch.

## Evaluation limitations

The recorded 161/162 GPT-6.2 result is an exploratory assessment within the authoring conversation, not an isolated API run or independent frontier-model comparison. External inference and blinded human validation remain outstanding. Do not combine these results with the original AuditBoard or the separate v2 experiment. Read the included EVALUATION_REPORT.md and SUBMISSION_STATUS.md. All data is synthetic; event IP terms and licence selection remain to be reviewed. AI-assisted development is disclosed in the package.
