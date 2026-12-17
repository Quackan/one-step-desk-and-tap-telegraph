# Name Weave

A small library for finding bibliographic records that may belong to the same author. Smart Scholars problem 28. Compare authors within initial-and-surname blocks. Every link joining two groups has a human-readable reason. Use these as reversible cataloguing suggestions, never automatic edits to a public profile.

## Run the resolver

Run `python test_weave.py` to exercise the standalone, standard-library implementation. Pipe a JSON object to `python weave.py` and inspect the group map and list of joining edges. Each key is a local record identifier. This tiny example uses invented data.

~~~json
{
  "a":{"block":"k park","first":"kora","middle":"","last":"park","org":["Studio A"],"venue":"j1","year":2020,"title":["fixtures"],"co":["examplea"]},
  "b":{"block":"k park","first":"kora","middle":"","last":"park","org":["Studio B"],"venue":"j2","year":2024,"title":["lighting"],"co":["examplea"]}
}
~~~

For a batch, normalize given names and family names to lowercase letters, supply normalized coauthors excluding the focal author, and supply content words for each title. The method joins matching given names with evidence such as a collaborator, an affiliation, or topic overlap. A separate rule handles sparse records and initials. Labels, author identifiers, email addresses and nationality play no role. Transitive links can propagate an incorrect merge. Review sparse and conflicting links first.

## Evaluation

The [S2AND](https://github.com/allenai/S2AND) release of KISTI supplies signatures, papers and reference clusters. Only bibliographic name strings define the cohorts. They are examples of common family names in the target regions, without any inference of individual ethnicity or residence. Sample 1 has 11 surnames including Chen, Lee and Kumar. After inspecting that initial result, we evaluated the unchanged rules on a second disjoint group including Wu, Choi and Agarwal. Fourteen of the fifteen additional requested surnames were represented. Mehta had no rows. The follow-up is exploratory. Both results and the pooled result are reported.

| Sample | Records | Blocks | Normalized name F1 | Graph F1 |
| --- | ---: | ---: | ---: | ---: |
| Initial | 12,353 | 152 | 0.89176 | 0.91766 |
| Additional | 4,322 | 103 | 0.96533 | 0.97625 |
| Pooled | 16,675 | 255 | 0.91719 | 0.93828 |

Only the second sample meets 0.95. The name baseline also clears it there. The graph reduced wrong links on those records from 2,765 to 1,319, with missed links rising from 1,019 to 1,234. Across both sets it reduced wrong links by 8,867 at a cost of 1,561 more missed links. Precision and recall concern same-author pairs, including indirect links. The denominator includes true links split across different blocks. The pooled graph has 143,254 true links, 12,711 false links and 6,134 missed links.

## Reproduce

Use Python 3.13 with ijson==3.6.0. From this folder create a fresh directory named cache. Run `python data.py cache` then `python groups.py cache`. Files are downloaded from the Allen Institute for AI public S2AND bucket and verified against SHA-256 digests. Reading only the records we need keeps the 286 MB paper file out of memory. See [both audits by surname](groups.json). The inputs contain author information. Keep them local.

For comparison, `python score.py cache` recreates the first cohort. The optional experiment `python paired.py cache` additionally needs numpy==2.2.4 and opencv-python-headless==4.11.0.86. Its random forest holds out whole surname groups, predicts pairs independently without closing transitive links, and obtained 0.921141 on the initial group. [Pair results](pair-results.json). It is separate from the main method.

Quackan commissioned the work. OpenAI Codex implemented and evaluated the methods, wrote the documentation and prepared the submission. No original records or contact details are bundled.
