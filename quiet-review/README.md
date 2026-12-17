# Quiet Review

**Smart Scholars, problem 7.** A disclosure check for English-language research abstracts with an explicit budget for false flags. It compares writing style with length-matched human reference abstracts. It does not decide who wrote a paper.

## Editor workflow

1. Use the same disclosure question for all submissions. Ask what tools helped draft, translate or edit the work and who checked the final text.
2. Open `Review.html` locally and paste the abstract alone. Alternatively run `python review.py < abstract.txt` or `Get-Content -Raw abstract.txt | python review.py` in PowerShell. No network connection or installation is needed for scoring.
3. The displayed fraction is a rank in the human reference group. A small fraction is grounds for a second reader to check disclosure consistency. It is **not** the probability of AI use. Never accuse, reject or penalize an author from this signal. A lack of a flag does not rule out assistance.
4. Before adoption, audit recent journal abstracts with known provenance and permission. Monitor false flags separately by length, field, author language and translation workflow where consent allows. Suspend use in any group where the evidence is inadequate. Allow authors to explain or correct a disclosure.

## Results on previously held-out titles

The [public research abstract dataset](https://huggingface.co/datasets/NicolaiSivesind/ChatGPT-Research-Abstracts) pairs real abstracts with GPT-3.5-turbo-0301 generations prompted with the same title and target word count. Both versions stayed together. Title hashes allocated 5,998 pairs to fitting, 2,019 to calibration and 1,983 to testing. The screen abstained on 14 human and 20 generated test abstracts outside the 50 to 500 token limits.

| Length in letter tokens | Human false flags | False flag rate | Generated detected |
|---|---:|---:|---:|
| 50 to 149 | 2 / 613 | 0.33% | 497 / 694 |
| 150 to 249 | 4 / 623 | 0.64% | 557 / 703 |
| 250 to 500 | 6 / 733 | 0.82% | 546 / 566 |
| All scored | 12 / 1,969 | 0.61% | 1,600 / 1,963 |

The 95% Wilson intervals are 0.35% to 1.06% for human false flags and 79.73% to 83.16% for generated-text recall. See [the audit](audit.json) for subgroup intervals and all confusion counts. The upper confidence limit crosses 1%. This is an empirical benchmark on one older model, not a guarantee for a new population. Short abstracts have markedly lower sensitivity. Labels come from the dataset. No demographic labels were inferred, so demographic parity remains untested.

## Reproduction

Run `python test_review.py` with Python 3.10+. For the full audit use a clean environment with NumPy (tested on 2.2.4) and run `python review.py --audit abstracts.csv`. If absent, the program fetches the 26.5 MB CSV from the pinned revision, verifies its SHA-256 and regenerates the fitted model and audit. Rebuild the browser copy using `python build_page.py` after changing the model.

A ridge logistic model uses a fixed word list, punctuation, sentence variation and word shapes. The classifier has no author, institution, title or target-count inputs. The calibration layer sorts scores from human references within each length band. It divides one plus the number of scores at least as high as the query by one plus the number of references. This conservative treatment of ties limits arbitrary flags. The review threshold is 0.01. Scores are compared per abstract, with no claim about error across batches or full papers.

Data credit goes to Nicolai Thorer Sivesind, [ChatGPT Research Abstracts](https://huggingface.co/datasets/NicolaiSivesind/ChatGPT-Research-Abstracts/tree/07857e2a97571ab553421ed645ef470bef6fa05c), associated with work by Sivesind and Andreas Bentzen Winje. No source abstracts are included here. Quackan commissioned the work. OpenAI Codex designed, implemented, evaluated and submitted it.
