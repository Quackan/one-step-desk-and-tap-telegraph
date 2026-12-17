# Review Receipt

Problem 20, Smart Scholars. A disclosure and evidence check for each peer review. Use the [editor card](EDITOR.md) for the three questions, the private follow-up and the second reading. The software routes a declaration. It cannot prove who wrote a text.

## Run locally

Python 3.10 or later. From this folder, use `python receipt.py none < review.txt` in a shell with input redirection, or `Get-Content -Raw review.txt | python receipt.py none` in PowerShell. Substitute editing, drafting or missing according to the disclosure. Use UTF-8. No model download, telemetry or external service. Run `python test_receipt.py` for the five workflow tests.

## Held-out evaluation

The public [Sem-Detect ML Conferences reviews](https://huggingface.co/datasets/Sem-Detect/ML_Conferences-Peer-Reviews) supply labels for human, rewritten and generated reviews across ICLR and NeurIPS 2021–22. Dataset labels stand in for provenance. There are no real reviewer declarations, so the audit asks what would happen if each report arrived with a declaration of no assistance. It measures requests for clarification. It cannot measure misconduct, accuracy of reviewer replies or a journal's final decisions.

The audit reserves the supplied test split. Fitting and calibration exclude any test submission and normalized text duplicates of test reviews. Training papers are assigned to fitting or calibration by a stable hash. A regularized linear classifier learns word-length patterns, punctuation, sentence structure and other style signals. It excludes identities, ratings, dataset flags and paper IDs. A threshold at the human calibration set's 98.5th percentile is locked before scoring the test reviews. Predictions are made without test labels, which are joined afterward. This is a retrospective label-blind evaluation on a public split, not a prospective independent trial.

| Held-out reference class | Ask for evidence | Continue | Too short |
|---|---:|---:|---:|
| Human | 11 | 599 | 0 |
| Fully generated | 1,326 | 46 | 0 |
| Rewritten | 2,144 | 327 | 1 |

Across 4,454 reports for 159 submissions, human false queries were **11/610 (1.80%)**. Generated coverage was **1,326/1,372 (96.65%)** and rewritten coverage was **2,144/2,472 (86.73%)**, counting the abstention as a miss. The screen makes no accusations. Its conservative proxy for unwarranted suspicion counts every human query as an error. Reviews from the same paper are correlated. Language, reviewer templates and new tools could change these rates. Validate locally before deployment.

For the complete audit install numpy==2.2.4 and pyarrow==19.0.1 in Python 3.13. Run `python audit.py` to retrieve four checksum-verified partitions, fit on 13,356 reviews and calibrate on 605 human reports. Results are in [report.json](report.json), including conference-year and generator breakdowns. All review text stays out of this repo.

Quackan commissioned the entry. OpenAI Codex designed the workflow, implemented the software, ran the tests and prepared the submission.
