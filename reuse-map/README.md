# Reuse Map

Build an auditable local citation index from the ICPSR Bibliography and a separately maintained study catalogue. Run this in an empty work directory containing the scripts, with Python 3.10+ and curl. The first command downloads about 43 MB of public metadata. No accounts or services are needed.

    python mapdata.py
    python audit.py
    python mapdata.py 07709

The last command lists publication IDs, normalized study numbers and catalogue DOIs. Try 7709 for the same results. The SQLite tables support searches in both directions. links.ndjson is the portable export. Each line names the source publication by ICPSR reference number, the dataset by study number and the catalogue DOI, with the repository revision and one-based CSV data row numbers for inspection. Use those rows to recover any source details. The optional paper_metadata string is only a hint. Use the reference number as the source key.

## Measured coverage

Input is the [ICPSR MICA replication snapshot](https://github.com/ICPSR/mica-data-descriptor/tree/22a84173eb3c694af0347d438939e63a924f52b9/data_transform) described in [Scientific Data](https://doi.org/10.1038/s41597-024-03303-2). Both Git blob identifiers are checked before indexing. All 55,989 JOUR rows are included, including publications without DOIs. Repeated links collapse to a single edge while evidence rows remain available.

| Unit | Covered | Total | Coverage |
|---|---:|---:|---:|
| Distinct publication–study links | 124,746 | 127,278 | 98.01% |
| Publications with all listed studies mapped | 53,930 | 55,952 | 96.39% |

Study numbers may be zero padded in a multi-study field. Treating them as numeric keys rescued 24,667 mapped links whose only source spelling was padded. The catalogue DOI must independently encode the same study number. No DOI is guessed. The remaining 2,532 pairs stay in SQLite with a null catalogue DOI for review.

The audit reads the two raw files separately, extracts the reference pairs a second way and checks every emitted link against both sources. It also checks duplicates, invalid keys and the full unresolved set. The reference set contains no links outside the input by design. Coverage is the relevant metric here.

## What the comparison establishes

The [ICPSR collection criteria](https://www.icpsr.umich.edu/sites/icpsr/find-data/citations/bibliography-faqs) include analysis, critique and methodological discussion. This is a repository-curated sample of data-related literature, broader than confirmed secondary analysis alone. The test measures conversion of these known relationships into queryable DOI links. It does not measure discovery of uncatalogued reuse. A catalogue version may differ from the version used by a researcher. The export therefore keeps the stable study number as target. No upstream database was changed.

Quackan · OpenAI Codex designed and implemented the index, ran the audit and wrote the documentation. Source data remain with ICPSR.
