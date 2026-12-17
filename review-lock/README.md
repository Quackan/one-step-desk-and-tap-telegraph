# Review Lock

A journal can check a nominated reviewer in a three-minute window without trusting the nominator’s contact details. The reviewer must control the independently verified mailbox and complete a fresh ORCID login for the same person. Their ORCID must also match an authenticated contributor on a publication selected by the editor.

## Reproduce the test

Run python check.py in this folder with Python 3.11+ and SQLite 3.35+. Use normal mode with assertions enabled. No downloads, credentials or email are needed.

The December 18, 2026 snapshot uses the first 150 articles returned by publication date descending from each of two Crossref journal endpoints (ISSNs 1932-6203 and 2045-2322). pairs.json contains only public DOI, ORCID and the depositor authentication flag. Run python sample.py in a separate copy with curl to refresh. Ordering and deposits change.

| Test | Result |
|---|---:|
| Matched mock callbacks on authenticated publication links | 257/257 passed |
| Changed address or nominated identity, wrong login, wrong case, wrong token, expired challenge, replay or stale contact | 2,056/2,056 blocked |
| Contributor links without authentication assertion | 146/146 withheld |

[Crossref explains the depositor assertion](https://www.crossref.org/documentation/retrieve-metadata/rest-api/rest-api-filters/). An absent assertion is not evidence of fraud. Only the bibliographic inputs are real. Contacts, cases, time and successful authentication callbacks are simulated. No researcher was contacted or identified as a reviewer. These are integration contract tests, not a measured impersonation detection rate. The timed path excludes delivery and login. Any check unfinished at 180 seconds goes to manual review.

## Connect it to an existing editorial system

1. An editor identifies the intended person independently. Use the journal’s own trusted records to bind that person’s ORCID to a current, individual institutional address, verified within 30 days. Never populate Record from the author’s suggestion. Use a fresh case ID per attempt. Fetch the authenticated DOI and ORCID pairs independently from the publisher.
2. Call Gate.start with that record, the nominated address, case, ORCID, authenticated pairs and a private delivery callback. Only a match triggers delivery. The callback receives the trusted address, ticket and one-use secret. Use the journal’s existing mail service. Keep manuscript details out of messages. The application must limit requests, avoid logging tokens and return the same public response for every nomination.
3. After the recipient opens the challenge, use the journal’s [ORCID integration](https://info.orcid.org/documentation/integration-guide/getting-started-with-your-orcid-integration/). Bind the login state to that browser session and ticket. Complete authorization on the server. Pass only the resulting provider-authenticated identifier to Gate.finish. Never accept a typed ID, a browser claim or an email link alone as authentication. The callback consumes the ticket atomically. Never consume it on a mail scanner’s GET.
4. On any missing evidence, exception or mismatch, withhold automatic clearance. A successful check establishes joint control of the two channels under the trusted record assumptions. It cannot establish expertise or independence, or catch collusion, shared accounts, compromised channels or incorrect enrollment. New reviewers without trusted records need separate verification.

The code provides the local decision and challenge engine. SMTP, provider login, rate limiting and enrollment belong to the host journal. No service is deployed.

Quackan · OpenAI Codex implemented the engine, collected public metadata, ran the tests and wrote the documentation.
