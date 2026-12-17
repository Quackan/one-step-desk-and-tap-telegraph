# Null Shelf

A searchable registry of public records that report negative or null findings. It links a published result to its source, including when the underlying evidence is a dataset or a code deposit. A null finding on one outcome does not imply that the entire study was negative. A non-detection is not proof of absence.

**Open index.html locally** in any modern browser. Search by subject, title or DOI, or choose a field. The index and search work offline. Following a DOI opens the external record. The machine-readable edition is registry.jsonl. No hosted account or analytics are involved in search.

## Register a finding

1. State the question, population, tested outcome, model, effect estimate, uncertainty, sample size and limitations. Link the underlying paper or preregistration where available. Remove private information and check sharing rights. Use a precise title that names the tested outcome. The current English intake vocabulary is in harvest.py. Never strengthen a conclusion just to pass a filter.
2. For a new result, [publish the reviewed report and supporting files through Zenodo](https://help.zenodo.org/docs/get-started/quickstart/). [Zenodo registers a DOI on publication](https://help.zenodo.org/docs/deposit/about-records/). For an existing record, reuse its version DOI. No duplicate deposits are needed.
3. From this folder use Python 3.11+ and curl. Replace the example fields in the following command with the published DOI, category and a short descriptive label.

       python -X utf8 registry.py add 10.5281/zenodo.NUMBER E "Subject of comparison"

   Choose A for astronomy, E for ecology, G for Earth and environment, H for human behavior. The importer checks the DOI Handle target, reads DataCite metadata, rejects duplicate titles and version families, and presents a review prompt. Examine the source for a genuine finding and overlapping deposits before confirming. The result is indexed immediately in local.jsonl and the regenerated HTML. Share those files to distribute an updated collection. Curators can merge reviewed rows by DOI. The release here is a frozen public edition. Local additions do not update GitHub automatically. The software never publishes a paper or sends credentials.

## What changed in the archived record?

This retrospective pilot counts distinct public **result records** with a finding stated in the title. Each DOI was registered in the stated publication year. Four-year intervals were used. The field assignments are editorial, made with Codex after reviewing titles. This is a curated sample, not an exhaustive census or a preregistered test.

| Subject | 2018–2021 | 2022–2025 | Change |
|---|---:|---:|---:|
| Astronomy | 0 | 6 | +6 |
| Ecology | 6 | 22 | +16 |
| Earth and environment | 1 | 4 | +3 |
| Human behavior | 6 | 3 | −3 |
| Total | 13 | 35 | +22 |

All 48 version DOIs returned a Zenodo target with the matching numeric ID through the DOI Handle service. Resolution checks verify routing only. These deposits span 20 datasets, 11 software records, seven journal article records, four texts, four other objects, one preprint and one notebook. Excluding software still gives increases in the first three fields (0 to 6, 4 to 14 and 1 to 3). Restricting this small sample to article, text, preprint and report types gives only two increases. Human behavior declined in the full sample. No claim is made that this newly assembled index caused historical growth, that these proportions generalize to science, or that all deposits are peer reviewed.

## Independent journal check

To distinguish the repository pattern from changes in journal publishing, journals.py queries [OpenAlex](https://help.openalex.org/api/filtering/) for DOI-bearing articles whose primary source is a journal, in the same intervals. journals.json gives title-query counts and all-article denominators in each of 26 fields. Nine fields recorded more hits. audit.py takes **all nine** of those groups and rechecks actual titles for a literal phrase with word boundaries, counting each DOI once. checklist.jsonl contains the 998 surviving DOI, period-start and field triples. Eight of nine still increased. Examples include environmental science (188 to 199), physics and astronomy (56 to 62) and social sciences (85 to 102).

These are exploratory title signals, not independent adjudications of the studies or proof of an increase in rates. Publication volume, indexing coverage and language change. For example environmental science rose in raw count but fell per 100,000 indexed articles. OpenAlex categories differ from the four manually assigned registry fields.

## Reproduce

    python -X utf8 test.py
    python -X utf8 registry.py

The tests rebuild the gallery, check every link, recompute both periods, test sensitivity to software exclusion and reject bad fields, unsafe hosts, duplicate families and invalid identifiers.

For optional network replication run each of the following in order in a clean copy. Respect public API quotas and pause if rate limited.

    python harvest.py
    python cohort.py
    python resolve.py
    python assemble.py
    python journals.py
    python audit.py

The [DataCite search](https://api.datacite.org/dois) used prefix 10.5281 and 22 English title phrases on December 18, 2026 Vietnam time. Of 1,068 search hits, 534 distinct records remained after removing version containers and applying the registration cutoff. Requiring matched publication and registration years in 2018–2025, a literal phrase, and deduplication by family and normalized title left 111 candidates. screen.csv lists every candidate and its inclusion status. choices.txt fixes the selected identifiers and human-readable topic labels. The curation focuses on animal and plant ecology, environmental processes, astronomical observations and human behavior. It omits unrelated topics, medical and molecular reports, questions, broad methodological discussions and overlapping material such as code for an already selected article. Inspect exclusions by DOI when adapting the registry. The source records can change. Work from a fresh directory to avoid stale API caches.

Data sources are Zenodo, DataCite, the DOI Handle service and OpenAlex. Record titles are bibliographic metadata. No study files are redistributed. Quackan · Smart Scholars problem 30. OpenAI Codex implemented and tested the registry, reviewed and classified titles, and prepared the comparisons.
