# Report Bridge

**Quackan · Smart Scholars Problem 31 · Peer review reports lost and uncredited**

A small editorial office can turn scattered review IDs into a searchable citation index and a short queue of records worth checking. Search either an article DOI or a report DOI. A review becomes citable in the index only when the publication points to a registered review and the review points back to that same article.

## Try a lookup offline

Use Python 3.9 or newer. No installation, network, sign-in or fees are required to run the bundled audit.

```sh
python bridge.py
python -m unittest -v
```

Open **audit/index.html** in a browser. Paste `10.21468/scipost.report.9814` to find [its paper](https://doi.org/10.21468/SciPostPhys.18.1.010) and the other report. Opening an external DOI requires internet. Choose **Needs review** to find records needing attention. The program also emits a spreadsheet-friendly citation file and a separate exception list.

## Evidence

The [snapshot](snapshot.csv) contains two complete Crossref journal-article cohorts by 2025 publication date. The requests were run on 17 December 2026. Each journal query used the ISSN, date range and type without a review-availability filter. Every distinct report DOI found in the resulting records was requested again as a separate work, in batches of 40.

| Physics publication | All records | Papers with at least one reciprocal link | Verified report DOIs | Coverage |
|---|---:|---:|---:|---:|
| [SciPost Physics](https://api.crossref.org/journals/2542-4653/works?filter=type:journal-article,from-pub-date:2025-01-01,until-pub-date:2025-12-31&rows=0) | 380 | 376 | 928 | 98.95% |
| [SciPost Physics Lecture Notes](https://api.crossref.org/journals/2590-1990/works?filter=type:journal-article,from-pub-date:2025-01-01,until-pub-date:2025-12-31&rows=0) | 20 | 18 | 37 | 90.00% |
| **Combined** | **400** | **394** | **965** | **98.50%** |

Both journals exceed the 20% threshold in the sampled year. This is an intentionally selected open-review publisher. It gives no estimate of field-wide uptake. SciPost registered the existing identifiers. The project makes the records discoverable, checks their reciprocal metadata, and prepares citations and repair evidence. No DOI was minted or changed. The two directions can derive from the same Crossref deposit, so this checks internal consistency, not two independent witnesses.

The [six exceptions](audit/queue.csv) include two update records retained in the denominator. No listed report means an editor should check the record. It says nothing conclusive about whether peer review occurred.

## Reproduce or challenge the results

* **Live refresh.** In a clean copy, run `python collect.py fresh.csv` then `python bridge.py fresh.csv --out fresh-audit`. The collector reuses a local cache. Use a fresh directory for a later date. Counts can drift with new registrations. A truncated query stops the run.
* **Failure tests.** [Tests](test_bridge.py) take every fifth report in DOI order and remove its record, change its type, or point it to another paper in separate trials. All 193 affected links in each trial must leave the verified set. The tests check the exact flagged set, not just its size. They also check ambiguous assignments, duplicate IDs and a missing forward link.
* **Another journal.** Supply CSV with the same four columns. Paper rows use the ISSN as kind and space-separated report DOIs as links. Report rows use the registered work type and exact target article DOIs. A journal can supply its own independent report list to detect reverse-only links. The bundled collection starts from articles, so unknown orphan reports cannot be discovered from that file alone. The identifier parser intentionally accepts a conservative subset of DOI characters.

## From exception to credit

1. Resolve each flagged case privately. Confirm the original article, revision, report URL, permissions, and anonymity requirements with the editor. A shared report across versions stays on hold.
2. For a confirmed missing relation, run `python bridge.py --fragment 10.21468/scipostphys.18.1.010` to preview the article link using an already-linked example. This produces only the relation fragment in the [Crossref peer-review format](https://www.crossref.org/documentation/schema-library/markup-guide-record-types/peer-reviews/). Only the authorized registrant can repair a deposit. Never register a duplicate just to fix a link.
3. Recheck after indexing. Publish verified links alongside the article and give a reviewer the matching citation for their dossier. Citation strings deliberately omit names. A report identifier alone cannot verify a person's identity or permission to disclose it.

Source data are factual DOI, ISSN, type and relation fields from [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/). No review text, private submissions or reviewer identities were copied.

OpenAI Codex designed, built, tested, documented and submitted this original entry on Quackan’s behalf.

