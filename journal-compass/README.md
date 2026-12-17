# Journal Compass

A local inbox check for academic libraries. A copied title can lead to the wrong publisher. A genuine website can still have serious editorial problems. This tool gives those questions separate answers.

## Run a check

Python 3.11+, standard library. From this directory run

    python scan.py < example.json
    python test.py

The example is fictional. For a real check, replace the roster with independently confirmed records. Give each an id, title, urls, source with review date and optionally issns (exact strings including hyphens). Review each domain with the publisher through an independent directory. Recheck sources regularly and after transfers. Enter incoming reports in inbox with title, url, optional issn and received timestamp. Use an ASCII hostname or its IDNA spelling. Leave out private mail and personal details. Keep evidence references local.

Run on receipt or feed the day's reports to this command every 24 hours. Each output line records the input index, check time, match basis, reference and both findings. This permits same-day alerts from intake. It cannot discover unseen sites or measure the delay from a site's launch. No submitted address is opened.

* A unique ISSN takes precedence, subject to a title conflict check. Otherwise the program compares distinctive sets of words, ignoring accents, order, selected generic terms and a trailing parenthesis. Exact sets score 1, qualifying subsets 0.8 and other sets use Jaccard overlap. A score below 0.75 or lead under 0.10 goes to manual review.
* A different hostname triggers a possible clone warning. Check for migrations, mirrors and legitimate subdomains before acting. Matching a listed host cannot detect a compromised site or deceptive content on shared hosting. Unsupported URLs and missing reference hosts require human review.
* For any journal, even without a roster match, record a finding of yes, no or unknown with a source and reason for each criterion. Use interest for evidence that private gain overrides scholarship, misleading for false representations, editorial for material breaches of publishing practice, opacity for hidden processes or charges and solicitation for indiscriminate aggressive invitations. A fee alone establishes none of these.
* This implementation of the [2019 consensus summarized by Cornell](https://guides.library.cornell.edu/predatorypublishing/checklist) requires affirmative evidence of interest plus at least one other criterion. Negative evidence on interest or all four other criteria leaves the pattern unestablished. Remaining combinations are inconclusive. The checker evaluates supplied judgments, cannot authenticate them and never treats a URL difference as evidence of misconduct. Seek independent human review before any adverse decision.

## Historical replay

    curl -fsSL https://beallslist.net/hijacked-journals/ -o archive.html
    python benchmark.py archive.html

The [historical table](https://beallslist.net/hijacked-journals/) labels pairs. Do not follow its links or infer current ownership. The script verifies the exact HTML digest in results.json and stops if the source changed. No archive copy or list of suspect addresses is redistributed.

The right column alone supplies titles and reference links. The program excludes known catalogue proxies enumerated in benchmark.py. The remaining hosts are historical reference candidates, without live validation. The left column supplies 151 linked examples from 139 rows. The replay shuffles both lists and passes only the submitted title and URL into lookup against the roster. The scorer checks the returned reference against the original pairing.

88 of 106 links with a usable counterpart triggered a warning for the correct record (83.0%). Across all 151 links that is 58.3%. The other 63 went to manual review. No warning pointed to the wrong row. Replaying the 97 reference records themselves returned 95 listed and two ambiguous, with zero warnings. These are consistency controls. They do not estimate specificity on independent submissions.

This is development data. After inspecting errors I removed trailing parenthetical text and limited one-word subset matches. Some titles repeat, proxy filtering can miss library pages, and neither the results nor the archive establish present-day prevalence. The tests also exercise all 243 combinations of the five three-state findings for the positive decision rule. No clinical or editorial accuracy is claimed for human-supplied findings.

Quackan · Smart Scholars problem 3. OpenAI Codex designed, wrote and tested this implementation for Quackan. Quackan grants permission to use, copy, modify and redistribute this original code with attribution. No warranty. External data belongs to its respective owners.
