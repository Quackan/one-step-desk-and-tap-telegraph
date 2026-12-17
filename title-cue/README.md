# Title Cue

A private pre-review check for editors. Smart Scholars problem 1. This is a limited experiment in topic and phrasing shifts. A flag invites a second reading of scope and methods. It is never evidence that a manuscript came from a paper mill.

## Use it

Download this directory. Python 3.10+ is sufficient. No package install, network service, applicant identity or model key is needed for inference.

- From the folder, run `python local.py 1687-7268`, paste an English title, then enter EOF (Ctrl-Z then Enter on Windows, Ctrl-D on Unix). Alternatively pipe a title using `echo Example title about sensor placement | python local.py 1687-7268`.
- Select the correct journal profile from [the ISSN list](get_data.py). There is no automatic substitution. Run `python test_cue.py` for six checks.
- Read the phrases on both sides of the threshold. If a second reading is suggested, ask another editor to check manuscript scope and methods in the same way as a random quality audit. Do not use this signal to reject a paper, allege fraud or rank people. Check a sample below the cutoff as well. Monitor false flags by subject and language before deployment.

## What the data support

The data are public 2022 journal article metadata from [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) and [the Retraction Watch database distributed by Crossref](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/), retrieved December 18, 2026. We used the earliest up to 1,000 records per journal, restricted to DOI prefix 10.1155/2022/. The seven journals were selected for large numbers of labeled cases. This enriched sample cannot estimate an incoming submission's probability of misconduct.

Positive examples require a Retraction Watch retraction with the Paper Mill reason. Controls are presumed genuine articles from the same journal and year with no DOI in either Watch column, no update relationship in the fetched metadata, and no correction or withdrawal marker in the title. Absence of a notice does not prove authenticity. Some positive titles already carried a retraction label. We stripped those prefixes, excluded notices, removed duplicated normalized titles and discarded titles under four words. Neither the journal name nor a reason code is a scoring feature. The ISSN selects the appropriate word and phrase table.

| Retrospective screen | Flagged cases | Missed cases | Flagged controls | Unflagged controls |
|---|---:|---:|---:|---:|
| Entire journal held out | 222 | 1,008 | 301 | 3,378 |
| Journal-specific, five folds | 491 | 739 | 207 | 3,472 |

The first screen tested transfer to unfamiliar journals. It detected 18.05% of labeled cases and flagged 8.18% of controls. After seeing that failure we developed a second, exploratory evaluation within each journal. The local screen detected 39.92% of labeled cases and flagged 5.63% of controls. It missed 60.08% of labeled cases. Individual differences are large. In Journal of Sensors it detected only 50 of 332 cases, compared with 83 of 95 in International Transactions on Electrical Energy Systems. Subject mix, editorial scope or unusual language can explain a signal. No prospective validation or adoption is claimed.

## Reproduce the audit

1. Run `python get_data.py cache` to fetch the official source files. Only the retrieval script uses the network. Crossref and Retraction Watch evolve, so compare the source digests and normalized cohort digest in [validation.json](validation.json). This repository contains aggregate artifacts only.
2. Run `python measure.py cache` to reproduce the first screen. Every journal is scored with a model from the other six. Its cutoff is the training control 95th percentile.
3. Run `python local.py fit cache` to reproduce the [second audit](local-scores.json). SHA-256 of the normalized title assigns five folds within each journal. Each rotation reserves one for testing, one for control calibration, and three for fitting. The score combines smoothed class frequency ratios of common individual words and adjacent words, clipping extreme values. A score strictly above the calibration control 95th percentile triggers review.
4. The deployment profiles reserve fold zero for calibration and fit on the remaining four. Reported error rates use only out-of-fold predictions. The local model is specific to these historical cohorts. Refit and audit on a contemporary sample before relying on it.

Quackan commissioned the project. OpenAI Codex wrote and executed the software, checked the public evidence and prepared the entry. No author profiles, individual scores or full papers are published.
