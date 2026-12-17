# Sift Words

**Smart Scholars, problem 6.** An offline screen for English paragraphs rewritten by SpinBot. The editor gets the matched phrases behind a flag, a short list of counterevidence and a reason to compare the text with the original. The tool cannot establish plagiarism or authorship.

## A quick check

Use Python 3.10 or newer. No installation or account is required. From this folder run `python sift.py < paragraph.txt` or, in PowerShell, `Get-Content -Raw paragraph.txt | python sift.py`. Use a single English paragraph with at least 60 letter tokens. The command reads standard input and prints JSON. No text is uploaded or logged. For the point-and-click version, open `Sift.html` locally.

A positive result means check the cited source. Inspect the flagged phrases in context. Ask whether an editing or accessibility aid explains the change. A clean result cannot clear a source check. Avoid applying this screen to translated passages, other languages, names, formulas or short fragments.

## What happened on new data

I froze the word weights and decision cutoff before scoring four further ranges in the public arXiv portion of the [Wahle et al. dataset](https://huggingface.co/datasets/jpwahle/machine-paraphrase-dataset). These are paragraph records, not unique papers. Exact normalized repeats were removed across splits.

| Rewriter | Rewrites detected | Originals flagged | False positive | False negative |
|---|---:|---:|---:|---:|
| SpinBot | 2,928 / 2,944 | 19 / 1,643 | 1.16% | 0.54% |
| SpinnerChief | 61 / 2,781 | 24 / 1,685 | 1.42% | 97.81% |

**Do not deploy for SpinnerChief.** This negative control shows that most of the signal is specific to a rewriting tool. No performance is claimed for modern LLMs. Training on Wikipedia made the first cutoff too permissive. It flagged roughly a quarter of original scientific paragraphs in the development comparison. Recalibration used 2,031 distinct arXiv originals before the fresh evaluation. See [all counts](report.json), including the failed initial calibration.

## Reproduce

1. Run `python test_sift.py` for parsing, tie, score, abstention and count tests.
2. Run `python fetch.py samples` for ten fixed byte ranges, 56 MB total. No API key or remote code execution is needed. Headerless fragments at each end are discarded.
3. Run `python sift.py --benchmark samples` to verify SHA-256 hashes and regenerate the model and report. Rebuild the HTML with `python build_page.py` if the weights change.

The scorer sees only lowercased letter tokens. It counts each unigram and bigram once per paragraph and estimates smoothed document log odds on 16,436 Wikipedia examples. The feature filters require support of 28, absolute log odds above 0.45 and a four-standard-error separation. Each weight is clipped to ±3. The score divides the sum by the square root of word count. A score must strictly exceed the 99th percentile of the target calibration originals. A fifth of development records is reserved by SHA-256 of normalized words. The final four byte ranges were not used for calibration.

Byte ranges are reproducible samples of convenience. Source-paper overlap and corpus artifacts remain possible. The test corpus can include encoding damage. Test on your journal before using these signals, quantify false flags and provide a correction route.

[Identifying Machine-Paraphrased Plagiarism](https://arxiv.org/abs/2103.11909), Wahle et al. The [public data](https://huggingface.co/datasets/jpwahle/machine-paraphrase-dataset/tree/aaa5233659d544a4ebb1af4767d15b1b4f370c23) are marked CC BY 4.0. The derived weights, sampling design and evaluation are supplied here. Source paragraphs are excluded.

Quackan commissioned this work. OpenAI Codex designed, implemented, evaluated and submitted it.
