# Register Lens

Look up a journal by local spelling, unaccented name, ISSN or OpenAlex ID. Inspect four years of publication counts alongside the number of journals that could not be linked in each national collection. Keep the gaps visible before comparing research output.

## Offline replay

Python 3.11 or later with the standard library. No keys or installation.

    python test.py
    python -X utf8 lens.py
    python -X utf8 lens.py "Abanico" MX
    python -X utf8 lens.py "0034-8910"

The first lookup returns Abanico veterinario, source S4210171868, with 43, 30, 19 and 16 indexed works in 2022 through 2025. All searches regenerate ledger.csv with one line per national register identifier, including unresolved cases. Inspect annual counts as source-level metadata. A missing year in an OpenAlex rollup is stored as zero indexed works. A blank in the ledger means the source failed linkage.

## What is measured

The benchmark covers journals listed in the [SciELO national collections](https://www.scielo.org/en/about-scielo/program-publication-model-and-scielo-network/). Their national bodies apply admission and retention criteria. The [publisher directory](https://www.scielo.org/en/list-by-publishers/) supplies an aggregate export. We separate collection domains and use every distinct country and serial PID from the 18 national hosts in collect.py. Thematic and multi-country directories are excluded. These rosters describe a selected national journal network. They cannot establish coverage of all publications in a country or author nationality.

A register row alone scores nothing. Each valid ISSN must match one independent [OpenAlex source](https://help.openalex.org/data/sources/attributes/) of type journal with a positive lifetime work count. Multiple hits, checksum failures, unlinked titles and repeated use of the same OpenAlex ID across register rows remain gaps. No fuzzy name matching or substitution of unrelated publications to make totals agree. Coverage equals unique linked rows divided by all register rows, per country. This measures coverage of the queried population only. It does not estimate precision across all OpenAlex publications.

On December 18, 2026 (Vietnam), 1,819 of 1,932 linked. **14 of 18** national collections reached 90% coverage. Even excluding both rosters with fewer than ten journals, 12 reached the threshold.

| Collection | Linked / listed | Coverage |
|---|---:|---:|
| Argentina | 155 / 166 | 93.4% |
| Bolivia | 29 / 38 | 76.3% |
| Brazil | 392 / 405 | 96.8% |
| Chile | 152 / 158 | 96.2% |
| Colombia | 251 / 251 | 100% |
| Costa Rica | 51 / 58 | 87.9% |
| Cuba | 85 / 91 | 93.4% |
| Dominican Republic | 7 / 7 | 100% |
| Ecuador | 34 / 35 | 97.1% |
| Spain | 71 / 74 | 95.9% |
| Mexico | 250 / 268 | 93.3% |
| Panama | 2 / 2 | 100% |
| Peru | 48 / 48 | 100% |
| Portugal | 77 / 97 | 79.4% |
| Paraguay | 21 / 21 | 100% |
| Uruguay | 31 / 33 | 93.9% |
| Venezuela | 51 / 68 | 75.0% |
| South Africa | 112 / 112 | 100% |

Of 113 gaps, 72 had no returned source, 29 shared a source, six failed the journal or activity test and six failed ISSN validation. Check labels before using matches for decisions. An optional title screen found 240 of the 1,819 ISSN matches below 0.8 normalized string similarity. Short names, subtitles, translations and genuine metadata discrepancies can all produce these flags. These matches have not been manually adjudicated. The percentages measure identifier coverage, never title verification or research quality.

## Refresh independently

The frozen roster.txt contains only collection codes and serial identifiers. Each sources.json row holds the OpenAlex source ID, name, ISSNs, type, lifetime works and four annual counts. Only the queried subset is present. For a new snapshot run collect.py in a new empty directory with Python and curl. It downloads the [register](https://www.scielo.org/download-csv-journals-page-scielo-org/) and sequentially queries public OpenAlex metadata in groups of 45, caching parts for restart. Respect the API's free quota. Never mix cached parts between snapshots. Run lens.py with those files for updated results. The optional diagnostic.py also needs the original collections.csv and checks its SHA-256. Upstream corrections can change the outcome.

Quackan · Smart Scholars problem 29. OpenAI Codex designed, implemented and tested this project for Quackan. Metadata credited to SciELO and OpenAlex. No affiliation or endorsement.
