# Biometric Contracts — Live Demonstration Evidence

- **Student:** Stephanie Wallace
- **Course:** CS 388/488 — Cloud Computing, DevOps, and AI
- **Instructor:** Professor Gregor von Laszewski
- **Date:** December 10, 2026
- **Environment:** Jetstream2, FastAPI, PostgreSQL, Docker Compose; browser accessed through SSH forwarding
**Subject:** `synthetic-cloud-demo-001`

## Scope and results

This supplementary record documents the manual browser rehearsal conducted before the final examination. It complements, but does not replace, the December 9 automated and live cloud verification evidence. All identifiers are synthetic. The screenshots are the supplied originals, renamed for clarity; no response values have been altered. No bearer credentials are visible in the selected screenshots.

Seven functional evidence categories are represented: successful grant, permitted verification, prohibited purpose, duplicate prevention, revocation, post-revocation denial, and authorized audit retrieval. The screenshots span multiple consent records, not one uninterrupted transaction or a new automated test suite.

| Consent record | Identifier | Evidence |
| --- | --- | --- |
| A | `136f251c-f2ce-4475-8a8c-0988c12db452` | Grant, ALLOW, revocation |
| B | `156de571-825b-4238-9f5f-0d05265f8cbb` | ALLOW, revocation in audit history, DENY |

The subsequent audit snapshot confirms the following chronological events for record B (December 10, UTC):

| Time (UTC) | Actor | Action | Outcome | Reason |
| --- | --- | --- | --- | --- |
| 16:00:58.033295 | demo-client | verify | ALLOW | `active-purpose-matched` |
| 16:08:36.955042 | demo-subject | read-consent | ALLOW | `subject-access` |
| 16:08:47.492446 | demo-subject | revoke | ALLOW | `consent-revoked` |
| 16:09:44.375325 | demo-client | verify | DENY | `revoked` |

The audit snapshot contains 92 total events, with 76 matching the selected subject. These are accumulated operational records, not test counts. HTTP 200 on verification means the API evaluated the request successfully, not that processing was necessarily authorized. The ALLOW recorded for the revoke action means the withdrawal was permitted, not that biometric processing remained authorized.

## Visual evidence

Figures are ordered for explanation rather than strict capture chronology.

### Figure 1. Consent creation

HTTP 201 — Consent active. Record A created at 15:12:52.085607 UTC.

![Consent creation](images/01-consent-grant.png)

### Figure 2. Authorized processing

HTTP 200 — ALLOW, active-purpose-matched. Same record A; response at 15:17:03.008 UTC.

![Authorized processing](images/02-authorized-processing.png)

### Figure 3. Unauthorized advertising

HTTP 200 — DENY, client-purpose-not-permitted. No consent ID returned. Earlier rehearsal request at 14:42:52.133 UTC.

![Unauthorized advertising](images/03-unauthorized-purpose.png)

### Figure 4. Duplicate active consent

HTTP 409 — Duplicate active consent rejected. Earlier rehearsal request at 14:44:41.933 UTC.

![Duplicate active consent](images/04-duplicate-consent.png)

### Figure 5. Consent revocation

HTTP 200 — Consent revoked. Record A retains its grant timestamp and records withdrawal at 15:18:37.406726 UTC.

![Consent revocation](images/05-consent-revoked.png)

### Figure 6. Fresh consent — authorization

HTTP 200 — ALLOW, active-purpose-matched. A separate consent record B is now active; response at 16:00:58.103 UTC.

![Fresh consent — authorization](images/06-fresh-consent-allow.png)

### Figure 7. Post-revocation denial

HTTP 200 — DENY, revoked. Same record B as the preceding ALLOW; its audit event is timestamped 16:09:44.375325 UTC.

![Post-revocation denial](images/07-post-revocation-denial.png)

### Figure 8. Authorized audit retrieval

HTTP 200 — Audit snapshot retrieved at 16:58:48.035 UTC. 76 of 92 events match the subject filter. The visible audit rows establish record B’s ALLOW → read → revoke → DENY sequence.

![Authorized audit retrieval](images/08-audit-history.png)

## Interpretation and boundaries

The demonstrated application enforces the relying client's allowed purposes and evaluates current consent state. Withdrawal changes subsequent decisions while preserving prior records. A fresh grant can establish a new record after withdrawal. The final observed decision for record B was DENY. The evidence does not establish enforcement by independent downstream biometric processors, production security, or multicloud failover.

The previously verified December 9 results remain separate: 101 automated regression/integration tests, 16 live database security checks, and 21 live application smoke checks. See the [project report](https://github.com/cloudmesh-ai-luc/AnieWall/blob/main/project/project.md), [published documentation](https://cloudmesh-ai-luc.github.io/AnieWall/), and [final deployment evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final).

## Evidence integrity

`SHA256SUMS` records hashes of the renamed original screenshots and this report. The manifest supports later integrity checks, not independent proof of how the screenshots were captured. All times are UTC unless otherwise stated.
