# Trial Index

A recovery tool for journals whose publication exports dropped trial accessions. Give it registry associations and the PMIDs in a catalogue. It builds a searchable offline crosswalk and JSON sidecar with a link in each direction, retains any existing accessions separately, and quarantines malformed identifiers and missing papers.

## Run locally

Use Python 3.10+ in this directory. No installation, upload or API key is needed for the frozen benchmark.

    python indexer.py
    python test.py

Open browse.html. Search 41975564 and follow the button to NCT05665764. Follow the PMID back. Underlined links lead to the external records. Use index.json for import. To process a journal catalogue call index(pairs, records) with a list of [NCT, PMID] strings and a dictionary mapping local PMID strings to existing accession lists. Keep the sidecar separate for review, particularly before designating an article as reporting primary results. The trial index covers the supplied registry edges only.

## December 18, 2026 benchmark

[ClinicalTrials.gov API](https://clinicaltrials.gov/data-api/api) supplied the first 1,000 completed studies matching Insomnia, in API order. We took every DERIVED reference. [PubMed EFetch](https://www.ncbi.nlm.nih.gov/books/NBK25499/) supplied structured NCT accession fields for all 377 distinct PMIDs. records.json contains only public identifiers in two parts, registry pairs followed by the PubMed comparison table. Run python fetch.py in a fresh copy with curl to refresh. The live sample can change.

We simulated complete loss of trial fields in a journal export by handing the indexer only the keys of the comparison table, each with an empty list. The evaluator then compared restored fields to the unmasked table.

- At least one correct reciprocal ID restored for 377/377 papers.
- Exact complete accession set restored for 349/377 (92.6%).
- 403/403 emitted pairs agreed with PubMed and passed the reverse lookup test across 245 trials. PubMed contained 514 pairs overall, so pair recall was 78.4%. Another 111 links fall outside the retrieved crosswalk. Expand the registry input before attempting complete coverage.

This measures recovery from data loss. DERIVED links come from publication indexing, so agreement is not independent evidence of discovery. The cohort excludes papers without a registry association. A linked paper could be a protocol or analysis. No upstream records changed. Do not infer reporting compliance. An exploratory check of submitter-listed RESULT references found potentially unrelated older citations, so this tool excludes them and BACKGROUND references.

Quackan · OpenAI Codex wrote and tested the implementation and prepared the benchmark and documentation.
