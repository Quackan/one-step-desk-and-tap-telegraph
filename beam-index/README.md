# Beam Index

Which physical beamline did a paper use? Search results for similar names can include an upgraded instrument, a parent beamline or a different facility. Beam Index gives an editor a DOI only when the facility, exact beamline name and registry route agree.

[Open the paper-by-paper crosswalk](links.csv) · [Problem 34](https://smartscholars.in/open-problems.php) · Quackan

**18 of 20 papers linked (90%) across 13 distinct instrument DOIs.** Two observations, ID17 and historical ID18, are held for review. A paper referring to a move from ID18 to ID14 is a useful test. Replacing the former with the latter would change the historical claim.

## Reproduce in Python 3.10 or later

Run in this folder. No packages, account or dataset download are required for the frozen replay.

```text
python audit.py
python audit.py --lookup BM05
python audit.py --articles --live
```

The first command checks the saved registry and routes, exercises six failure cases and regenerates links.csv. The second returns one instrument DOI or a reason to check. The third retrieves the source sentences, queries DataCite and the DOI Handle service again and writes live.csv. It stops on a source or transport error. If a live record changes, compare the two files before accepting it.

## Sample and audit trail

The field is synchrotron instrumentation research at the European Synchrotron Radiation Facility. The discovery query at [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=JOURNAL%3A%22J%20Synchrotron%20Radiat%22%20AND%20(PUB_YEAR%3A2024%20OR%20PUB_YEAR%3A2025)%20AND%20OPEN_ACCESS%3AY%20AND%20BODY%3A%22ESRF%22%20AND%20BODY%3A%22beamline%22&format=json&pageSize=500) returned 68 records on December 17, 2026 UTC. Mention alone includes reviews and descriptions of other facilities.

This is a **purposive sample** of 20 papers with evidence of use, commissioning, setup or measurement at an identifiable ESRF beamline. One observed code per paper is tested. It measures whether at least one instrument in each selected paper can be linked. The sample was selected after looking at the registry and text, so the result cannot be extrapolated to all 68 records, all instruments, or all synchrotron papers. The analysis supplies links retrospectively. It does not imply that authors originally cited a DOI.

1. Each [observation](observations.json) records the paper DOI, PMC accession, zero-based paragraph, selected beamline code and SHA-256 of the evidence sentence. The article checker uses the [PMC open access collection](https://pmc.ncbi.nlm.nih.gov/tools/cloud/), version 1 XML. It considers body paragraphs followed by acknowledgements, joins their text, removes soft hyphens, normalizes whitespace and splits sentences as specified in the code. The hashes let readers reproduce the exact locations without republishing the articles.
2. The [registry snapshot](registry.json) contains the leading canonical code from each title, DOI, registered target, resource type and state for 55 [DataCite instrument records](https://api.datacite.org/dois?query=types.resourceTypeGeneral%3AInstrument%20AND%20prefix%3A10.15151&page%5Bsize%5D=200). The primary code avoids quietly equating a substation with a parent alias. Duplicate codes, missing names and unsupported facilities go to review.
3. Each [resolved route](routes.json) was checked against the direct DataCite record and [DOI Handle service](https://doi.org/api/handles/10.15151/esrf-instr-89y5). A resolution here means the registered identifier returns the matching authoritative URL. The final facility web server had a TLS verification error in our environment. Availability of that web page is a separate question. For example, [BM05’s registry entry](https://api.datacite.org/dois/10.15151/esrf-instr-8h6r) is independently readable.
4. An editor can add a verified observation and rerun the live check. The output CSV is a sidecar linking each article to the instrument identifier. Check the paragraph and experimental context before publishing a link. No central records are modified.

Source metadata from the ESRF via DataCite, DOI Foundation, Europe PMC and the individual papers listed in the crosswalk. OpenAI Codex selected the sample, implemented the checks and tested them for Quackan. No laboratory or patient data are used in the crosswalk.
