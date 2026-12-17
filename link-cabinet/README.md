# Link Cabinet

A link to a monthly earthquake query can still load years later and show different records. This publication step bundles the response a reader would have seen at release, a printable offline copy and evidence that every reference has a capture.

**Replay on real public data.** The sample reference list contains one [USGS catalog query](https://earthquake.usgs.gov/fdsnws/event/1/) for each month in 2025, magnitude 7 or above. All 12 links were captured. With network access disabled in the test, the reader was rebuilt byte for byte with all 16 returned event records. Eight negative cases were caught. These are replay tests, not a longitudinal study.

## Try the released edition

Download this folder, open **read.html** in a browser and choose a month. Expand the original response to see the preserved data and checksum. This works offline. The live link is optional.

Using Python 3.10 or newer from the folder, verify the release against the receipt stored separately in the submission email.

```text
python cabinet.py check . --pin 66b663eb32721edd2a81269bc62d9fd36cfcdf6452478f217927824756da1f74
python challenge.py 66b663eb32721edd2a81269bc62d9fd36cfcdf6452478f217927824756da1f74
python cabinet.py restore . --pin 66b663eb32721edd2a81269bc62d9fd36cfcdf6452478f217927824756da1f74
```

Restore writes a new restored.html, even if read.html has disappeared. It refuses to overwrite an existing copy. The digest here is for convenience. Keep the independent copy in the editorial record.

## Connect it to a publication workflow

1. Supply references.xml in a fresh release directory. It follows the illustrated JATS subset with a reference ID and tagged external links. Only the reference list is in scope. The demonstration accepts exactly the listed form of public USGS queries. Other links block release pending a rights check and source adapter.
2. As the pre-release job run `python cabinet.py publish RELEASE_DIRECTORY`. Gate publication on exit code zero. Each unique URL is fetched once, without following redirects. The program rejects incomplete or mismatched data, binds the bytes to the reference key and generates a static reading copy. The same reference can have several links.
3. Deposit references.xml, archive.json, read.html and the verifier with the article. Record the printed digest in a separate log. Preserve at least one independent copy of the bundle. Repeat the offline check during repository migrations and fixity audits. Never overwrite a released edition when the live data change.
4. The checker normalizes CRLF to LF in package text files. Original UTF-8 responses are kept as JSON strings with their own SHA-256. Verify those bytes before conversion. A problem in any one source stops the release.

The [negative tests](challenge.py) cover an offline source during capture, unknown host, bare link, wrong receipt, changed references, corrupt content, a missing item and a response copied from another month. Quoting a different month fails even when its content digest is valid.

## Scope and source

This is a source-specific reference archive for data articles. It cannot preserve paywalled pages, arbitrary scripts or material without redistribution rights. Renderers, permissions and allowlists for additional sources should be reviewed separately. The catalog uses inclusive date bounds. Use the preserved event IDs when checking duplicates across month boundaries. This article counts returned records, without making claims about earthquake risk.

Data courtesy of the U.S. Geological Survey, USGS Earthquake Catalog, retrieved December 17, 2026 UTC, restricted to the US network. [USGS credit and use guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits). No third-party maps or imagery are bundled. This project has no USGS affiliation or endorsement.

Quackan · [Smart Scholars Problem 10](https://smartscholars.in/open-problems.php). OpenAI Codex designed, implemented and tested this work for Quackan.
