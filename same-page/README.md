# Same Page

A Vietnamese research note and its English translation share one identifier, two-way links and one set of measured facts. Readers can open either version offline. A journal can release both without a translation API or a content management system.

**Bản tiếng Việt** · Từ năm 2011 đến năm 2012, Capital Bikeshare ghi nhận thêm 806.473 lượt thuê xe. Khách đã đăng ký chiếm 84,4% số lượt tăng thêm. Đây là số lượt thuê, không phải số người mới đăng ký. Tải thư mục này về, mở [vi.html](vi.html) và chọn English để xem bản dịch.

**English** · Capital Bikeshare recorded 806,473 additional rentals from 2011 to 2012. Registered users accounted for 84.4% of the increase. The figures count trips and cannot establish how many new users joined. Download this directory and open [en.html](en.html). Select Tiếng Việt for the source edition.

## What a journal gets

- [Aligned copy](article.json) keeps the Vietnamese source and English translation together. Both editions have named slots for the same claims, method, limitations, disclosure and source. Editors read the paired text before release.
- [Shared evidence](counts.json) supplies the numbers and chart. The compiler formats thousands and decimals for each audience. An editor can revise the prose without retyping the numbers.
- [One work record](work.jsonld) identifies the original and connects its translation through Schema.org workTranslation and translationOfWork. Both HTML files identify the same work and link to one another. The UUID is a local work identifier, not a registered DOI.
- [Seven deliberately flawed inputs](checks.py) show what the publication step catches. It holds missing editions, missing sections, changed values, repeated variables, substituted sources, reversed findings and incomplete coverage.

## Verification

Use Python 3.10 or later in this directory. No additional packages are required.

```text
python publish.py
python checks.py
```

For a full replay, save the unaltered [UCI archive](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip) as bike.zip and run `python publish.py --archive bike.zip`. This verifies the pinned source, recalculates category sums from all 731 days, checks daily totals, and stops before publication on any difference from the saved aggregate. Use this mode for release. The offline mode trusts the supplied evidence file.

The annual totals were 1,243,103 and 2,049,576 rentals. Registered riders accounted for 680,960 of the increase. All eight reported quantities matched across both rendered editions. Both directions of navigation, the common work record and reproducible output passed the test.

The templates in this example cover one descriptive note. For another study, replace the evidence adapter, quantity names and assertions along with both sets of copy. A language editor must still check meaning, context and the treatment of uncertainty. The validation checks structure and numbers. There is no claim of independent linguistic review or a general translation accuracy rate.

**Data credit.** H. Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include aggregating daily counts into annual totals and calculating the registered share of the increase. The two-year table is available under the same license.

Quackan · [Smart Scholars Problem 14](https://smartscholars.in/open-problems.php). OpenAI Codex developed and tested the publisher, drafted the Vietnamese note and translated it into English. This entry uses the same public archive as Row Witness, which addresses deposit provenance separately.
