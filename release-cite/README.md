# Release Cite

An editor can turn a paper’s software archive link into a versioned citation or see precisely why the link needs attention. The tool accepts one publisher-deposited software DOI per paper. It checks the release, version, resource type and resolver before writing CSL-JSON. It never silently upgrades a concept DOI to today's latest version.

## Sample and limits

The cohort is the 1,000 newest Journal of Open Source Software records returned by [Crossref](https://api.crossref.org/journals/2475-9066/works?rows=1000&select=DOI,relation,published&sort=published&order=desc) on December 18, 2026 Vietnam time. Publication dates range from January 16, 2025 through December 17, 2026. All 1,000 papers stayed in the denominator. Each has one references DOI in the deposit. [JOSS editorial guidance](https://joss.readthedocs.io/en/latest/editing.html) calls for an archive of the specific reviewed release.

This is a specialist sample of the primary software described in each paper. It does not measure every dependency or software mention in the text. The publisher supplied the links. This tool validates them and generates importable citations. It has not edited published papers. Generalization beyond software journals requires a separate test.

## Results

800 of 1,000 papers (80%) produced distinct versioned software citations with an exact match between the DOI Handle URL and DataCite. All 800 candidates passed the live resolver lookup. Of the 200 left for editorial review, 135 linked a collection, 49 lacked sufficient release evidence and 16 required resource type review. These are existing records that could be converted into citations. The percentage measures coverage of the primary software, not a change in author behaviour.

## Reproduce

Use Python 3.11+ in this directory. Run without optimization flags. No third-party packages are needed.

    python test_cite.py
    python evidence.py --check

These commands check the logic and the consistency of the frozen evidence offline. Each evidence.ndjson line is an array of paper DOI, software DOI, verdict, registered version, UTC lookup time and Handle URL. Nulls mean no value or no lookup. The offline check cannot establish current network availability.

For a live rebuild in a fresh copy with curl and internet access, keep cohort.json to reproduce the selection.

    python fetch.py
    python resolve.py
    python cite.py
    python evidence.py
    python credits.py

The last two commands replace the evidence with a newly checked run and optionally add the registered software creators to a local copy of the citations. Preserve the original summary and evidence separately for comparison. Delete the local working copy of cohort.json only if you intend to select a new cohort. Start a new directory for a fresh resolution audit. The resolver resumes from handles.ndjson and stops on service throttling. A complete check takes roughly 20 minutes. No credentials are required.

## Decision rule

The [DataCite public API](https://support.datacite.org/docs/doi-states) must return a findable Software record, title, year, HTTPS target and version with a digit. Require IsVersionOf and reject HasVersion to exclude collection identifiers. Every candidate is independently checked through the [DOI resolver](https://www.doi.org/the-identifier/resources/factsheets/doi-resolution-documentation). The Handle URL must match DataCite exactly. This verifies identifier resolution, not archive file integrity, perpetual hosting, or whether the author actually ran the release. Missing evidence causes review, never an accusation.

software.csl.json holds the deduplicated citations. audit.json preserves each paper’s link and verdict. credited.csl.json adds author fields when the version still agrees. Verify author names and version labels against the repository before publication.

Quackan · OpenAI Codex implemented, tested and documented the tool using public bibliographic metadata.
