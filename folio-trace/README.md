# Folio Trace

A librarian who downloads the same article twice can tell that the file changed. Did the publisher issue a correction for **this exact replacement**? A notice for last year's edit should never clear a later, unexplained change.

Folio Trace keeps the original bytes, issues a change record and links a reviewed notice only when the work identifier and both edition hashes agree in chronological order. An editor can resolve the same alert later without changing its ID. A second tool shows where to look in the PDF.

![Comparison of 57 page pairs across PLOS, eLife and ACL. The nine pages with targeted captions are highlighted.](page-map.svg)

## Evidence from three publishers

The demonstration uses six public PDFs from three real corrections or revisions. The two editions of each work came from the publisher's own links. All three comparisons first raised a review alert with the notice withheld, then linked the reviewed notice when supplied. All three articles have public explanations. This is a controlled omission test, with no allegation that the publishers concealed changes.

| Publisher and source | Public explanation | Pages with the specified caption in both editions and a visual change | All pages with a visual change | Pages with a text difference |
|---|---|---|---:|---:|
| [PLOS](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0119352), supporting files S1 and S2 | [Correction to Table 3](https://doi.org/10.1371/journal.pone.0119352) | 9 | 1 of 12 | 1 |
| [eLife](https://api.elifesciences.org/articles/82410/versions), two versions of record | [Axis ticks in six figures](https://doi.org/10.7554/eLife.91492) | 7, 9, 10, 11, 24, 25 | 30 of 30 | 11 |
| [Association for Computational Linguistics](https://aclanthology.org/2026.findings-aacl.217/), proceedings v1 and v2 | [Revision request for Figure 1 and Table 1](https://github.com/acl-org/acl-anthology/issues/10799) | 5, 6 | 15 of 15 | 8 |

The 9 targeted pages are a subset of the 46 visually different page pairs. The text check found differences on 20 of the 57 pairs. A revision can change fonts, page furniture or subsequent page breaks. Comparing every rendered pixel is deliberately sensitive. The caption check helps prioritize review. It cannot establish whether the figure itself changed, whether every change was disclosed or whether an edit was justified.

The [manifest](editions.json) contains six direct source links, their SHA-256 hashes and the reviewed notice mappings. Crossref's publisher records for [PLOS](https://api.crossref.org/works/10.1371/journal.pone.0119352) and [eLife](https://api.crossref.org/works/10.7554/eLife.91492) both identify the article corrected. ACL's [revision policy](https://aclanthology.org/info/corrections/) and its versioned article record support a different workflow. The ACL link is a public revision request, not a separate correction DOI. The edition pairings were curated for this demonstration. [Machine-readable evidence](evidence.json) contains the change IDs, links and tile masks. No PDFs or article text are bundled.

## Reproduce the result

Download this folder and run the following in it with Python 3.10 or later. The byte check uses only the standard library. It downloads about 25 MB once, retains a local cache and refuses to compare bytes that differ from the published pins. The offline tests use synthetic inputs and the included manifest.

```sh
python -m unittest -v
python folio.py replay --bytes-only --out byte-check.json
```

For the page checks, install the optional renderer in an isolated environment. The recorded run used Python 3.13 and PyMuPDF 2.2 with MuPDF 1.28.6. Without the renderer, three tests skip. With it, all ten tests run.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python folio.py replay --out replay.json
python -c "import json; print(json.load(open('evidence.json')) == json.load(open('replay.json')))"
```

A live download failure, changed source, failed control or missing targeted caption makes the replay exit unsuccessfully. Different rendering environments may produce different masks even when the underlying file hashes agree. Run `python map.py` to regenerate the graphic from the frozen evidence.

## A small journal's procedure

1. Save each publicly served PDF on a schedule. Use one archive per monitoring organization. Keep it private and respect redistribution rules. Point the watcher at the latest download each time.

```sh
python folio.py watch 10.5555/example first.pdf --archive shelf
python folio.py watch 10.5555/example updated.pdf --archive shelf
```

2. Keep the returned head digest in an independently controlled location. Identical bytes leave the head unchanged. New bytes produce an immutable-by-convention numbered JSON record and a content-addressed PDF copy. Reverting to the first file also creates a new event. The program rechecks prior PDF hashes and parent links on each capture. Use one writer and back up the archive. Local timestamps and hash chains alone cannot prove publication time, prevent complete rewriting or detect loss of the tail without an external checkpoint.
3. For a changed file, compare both versions. Supply `--pages` for optional page analysis. Review the public notice, confirm it covers this edition pair, and record an array of mappings with the fields in the example below. A wrong work, reversed pair or third edition remains unresolved.

```json
[{
  "doi": "10.5555/example",
  "before": "replace with previous SHA-256",
  "after": "replace with current SHA-256",
  "notice": "https://example.org/correction"
}]
```

```sh
python folio.py compare 10.5555/example first.pdf updated.pdf --reviews reviews.json --pages
```

4. Share the resulting JSON notice and the independently held head as appropriate. The same change ID ties the original alert to a later review. Only trust mappings your editor verified. The tool cannot authenticate a notice, determine causality, or recover an unobserved intermediate version.

The file digest covers every byte, including metadata. Page comparison collapses whitespace for extracted text and compares 96 dpi RGB renderings in a 12 by 16 grid. A tile is marked when any pixel differs. A page-size change marks the whole grid. Page matching is positional. The demo accepts PDFs up to 32 MB and bounds optional rendering to 250 pages. Run PDF analysis in an isolated environment on trusted sources. HTML, linked media, supplements and changes between captures are outside the monitored object.

## Authorship

Quoc Anh Ha (Quackan) commissioned this entry for [Smart Scholars Round 1, Problem 19](https://smartscholars.in/open-problems.php). OpenAI Codex found the public edition pairs, checked the notices, designed and wrote the software, ran the comparisons and tests, and prepared the submission. No deployment by any publisher or personal review by the entrant is claimed.

