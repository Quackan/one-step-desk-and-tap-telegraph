# Board Window

An editorial roster is published only when every appointment links to a current plain-language statement on a page controlled by that member. Readers can open the evidence themselves. Editors can withdraw by removing the text, without asking a publisher to remove a badge.

## Try it

Use Python 3.10+ and curl. Run python test.py and open sample.html. The two example identities, terms and .example hosts are fictional. No live statements are posted. Twelve negative tests cover changed appointments, expiration, withdrawal, missing or reused evidence, wrong identities, a mixed board and outages.

Run python audit.py for a separate live check. On December 18, 2026 the [JOSS directory](https://joss.theoj.org/about#editorial_board) supplied 106 roster handles before the emeritus section. With no independently trusted member sources configured, none passed automatically. Two deliberately selected profile links led to first-person editor descriptions on [Ana Trišović’s site](https://anatrisovic.com/bio.html) and [Marcel Stimberg’s site](https://marcel.stimberg.info/research.html). These demonstrate the two-source pattern. They lack explicit term dates and are held for review. No claim about either person's consent, or the other 104 members, follows from this check. The audit depends on current HTML and may require updates.

## Use for a journal

1. A library or independent directory maintains pins.json, mapping each unique public member identity to a dedicated public HTTPS text URL. Verify control via the university directory and a separate channel. Use stable disambiguated names. Do not import this file from the publisher or accept arbitrary online input. Inspect URLs manually and limit network access to approved public hosts.
2. The journal prepares rows.json, a list with one object per member. The keys are member, journal, issn, site, role, from and until. Use ISO dates for terms of up to one year. See test.py. Each willing member uses the exact wording returned by window.statement(row) on their own page, after checking the appointment details.
3. Run python window.py rows.json pins.json in a dedicated directory. Publish appointments.html as the entire roster. On failure, serve the unavailable notice and alert the editor. Never retain the last successful page after failure. Recheck daily and on changes. Disable stale caching and suspend display if the daily check stops.
4. Readers follow each member link, verify its ownership independently and compare the wording and dates. Anyone can rerun the check using their own trusted URLs.

Trust rests on independent identity verification and continued control of those pages. Compromised hosts, malicious trust lists and changes between polls remain risks. One unavailable source suspends the whole board. This is a prototype, with no production adoption or real appointments made.

Quackan · OpenAI Codex designed, implemented and tested the tool and prepared the public evidence check.
