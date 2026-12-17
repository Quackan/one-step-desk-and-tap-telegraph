# PairProof

**Which article did this preprint become? Which versions came before this article?**

Quackan’s [Smart Scholars Round 1, problem 11](https://smartscholars.in/open-problems.php) entry. OpenAI Codex designed, implemented, tested and submitted this project for Quackan. It uses public bibliographic records and requires no subscription, model or API key.

**Open [PairProof.html](PairProof.html) after downloading it.** The single file runs offline. Choose *Multiple versions*, select a sibling preprint, then search by the article DOI. *Missing reverse link* shows cases where the recorded preprint link had no reciprocal entry in the captured journal metadata. The reference labels appear in the viewer only after the matcher finishes.

## Findings

| Frozen sample | Preprints | Article pool | Correct automatic links | Wrong links | For review | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Development, 2026 cutoff | 588 | 479 | 573 | 0 | 15 | 97.45% |
| Separate validation, 2025 cutoff | 286 | 245 | 279 | 0 | 7 | 97.55% |

On validation, 50 of 56 preprints with changed title tokens matched. Of seven missing reverse links, six were recovered locally and one was withheld. The 279 links lead to 238 distinct articles. Thirty-nine articles have multiple matched preprints. The reverse register retains every matched DOI.

The reference is the deposited relation, which may itself contain an error. These are retrospective tests on records with a known target. No claim of universal precision, independent human adjudication or live registry repair is made. The validation sample excludes all development DOIs. Authors or scientific topics may recur.

## Reproduce locally

Use Python 3.10 or later, standard library only. Run inside this folder.

```sh
python test_pairproof.py
python benchmark.py
python pairproof.py
python pairproof.py --lookup 10.1002/nap2.70338
python pairproof.py --lookup 10.1364/opticaopen.32110630.v2
python pairproof.py --preview 10.1364/opticaopen.32110630.v2
python pairproof.py --catalog validation-catalog.json --out validation-out
python desk.py
```

The two lookups traverse the same linked records in opposite directions. The CLI writes a decision log and a bidirectional JSON index to the output folder. The XML preview emits one proposed preprint relation. Inspect [metrics.json](metrics.json) for per-prefix results, the original baseline and negative controls.

## How it works

1. The collector separates labels from descriptive metadata. Each catalogue row has a DOI, title, year and a list of surname keys. Keys use the first 16 hex characters of SHA-256 over a lowercased, accent-normalised family name. These are comparison keys, not proof of identity. Source names, email addresses, full text and abstracts are excluded.
2. Candidate articles share at least one family key and, when dated, fall from one year before through ten years after the preprint. Both titles need at least three distinct tokens. The scorer ignores DOI strings and record order.
3. Title agreement combines binary token cosine (65%) and character trigram Dice (35%). The score weights title agreement at 75% and surname-set Dice at 25%. It is a similarity score, not a probability.
4. Hold a pair for review below 0.72 overall, below 0.70 on titles or within 0.08 of a rival. A lone shared name with surname Dice below 0.50 needs at least 0.96 on titles. If each title has an uppercase technical term missing from the other, also hold it. A missing candidate never yields an edge.
5. Store each accepted pair once in each direction. Check exact equality of the forward and reverse edge sets. Multiple preprint DOIs may point to one journal article.

### Why the technical terms matter

The first version matched 574 of 588 development records. Removing the correct targets exposed two false links between similar beamforming papers from the same group. One title used RSMA and the other WPT. The new term check removed both errors and sent one additional genuine development pair to review. The tool was then tested on a separate earlier cohort.

For each cohort, five runs each hide one group of partner articles, grouped by a stable hash of the journal DOI. Every preprint is tested once with its partner absent. The final matcher emitted zero links for these 588 and 286 missing-partner cases. A second test added an identical rival for every journal article and the matcher withheld all links. Renaming all DOIs and shuffling both sides leaves the inferred edge set unchanged after mapping back. All XML previews are parsed and compared with their target DOI.

## Registry handoff

Optional read-only live checks use the public [Crossref API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/).

```sh
python audit.py 10.1364/opticaopen.32147182
python audit.py 10.1364/opticaopen.28953122
```

On December 17, 2026 the first pair exposed only the forward assertion to [10.1017/hpl.2026.10228](https://doi.org/10.1017/hpl.2026.10228). The second exposed both directions with [10.1016/j.physo.2026.100442](https://doi.org/10.1016/j.physo.2026.100442). Live metadata may change.

Where only one side is present, check indexing and the registrant's deposit history. Where neither exists, a preprint registrant can validate the suggested DOI and add the [isPreprintOf relation](https://www.crossref.org/documentation/schema-library/markup-guide-record-types/posted-content-includes-preprints/) through its usual metadata deposit. Crossref [supplies the reciprocal direction for a DOI pair](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/). Never resubmit two competing deposits. The fragment is a field for a reviewed deposit. This project has no credentials or write client.

## Sample and limits

[Crossref bibliographic metadata](https://www.crossref.org/documentation/retrieve-metadata/) retrieved December 17, 2026. The collector requested the latest posted records with an is-preprint-of relation, sorted by publication date, for each of 10.1364, 10.36227 and 10.5194. The two publication cutoffs were September 30, 2026 (200 per prefix) and September 30, 2025 (100 per prefix). Twelve and nine targets respectively were outside the journal-article type. Four article DOIs crossed samples, so five associated preprints were excluded from validation before scoring. All exclusion counts and UTC fetch times are in the holdout files.

For fresh data, copy the code into a new directory and run `python collect.py`, then `python collect.py --validation`, `python benchmark.py` and `python desk.py`. The collector caches batch metadata in a sibling directory called `doi-cache`. A current query may return different records. Run the tests against the original snapshot before refreshing.

An author change, transliteration, a short title or a substantially rewritten title can lead to a missed match. Very common names and nearly identical titles can still mislead the matcher. A larger index, distinct languages and genuinely unlinked records require separate evaluation. A journal should review candidates before changing its records.
