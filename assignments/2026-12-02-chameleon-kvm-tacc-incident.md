# Incident Report – Chameleon KVM@TACC Smoke Test (2026-12-02)

**Prepared for:** December 3, 2026 DevOps evidence submission

**Scope:** Investigation of the VM `swallace6-cmx-smoke-20261202` that was reported ACTIVE by `cmx vm start` but later disappeared from Cloudmesh queries.

---

## 1. Chronology (UTC and Central Standard Time, UTC-6)

| UTC | CST (December 2, 2026) | Event / evidence |
|---|---|---|
| Approximately `2026-12-03T00:41Z` | Approximately 18:41 | A one-hour Chameleon lease was activated for the smoke test. The precise start/end timestamps should be confirmed from the lease record. |
| `2026-12-03T00:42:16Z` | 18:42:16 | Nova **CREATE action started** for server `8c62b502-c055-4b79-8da2-ed8b14cbc25d` (request `req-0ead1643-d1ab-4149-beb1-47ce2b846108`). This is an action start time, not proof that the instance was already ACTIVE. |
| `2026-12-03T00:42:22Z` | 18:42:22 | Nova CREATE event completed successfully, according to the action-detail evidence. The Cloudmesh launch output separately reported the instance as **ACTIVE** and printed a successful-start message; the exact time of those console messages is not independently established. |
| `2026-12-03T00:43:15Z` | 18:43:15 | Nova **DELETE action started** for the same server, request `req-ae622ed5-b12d-441d-8518-ecf9af6c1973`. |
| `2026-12-03T00:43:17Z` | 18:43:17 | Nova `compute_terminate_instance` event **completed successfully**. |
| `2026-12-03T00:44:34Z` | 18:44:34 | `cmx vm info` received HTTP 404 (*Instance None could not be found*), request `req-9e2af582-f286-4af4-8259-fb014d834ceb`. |
| Approximately `2026-12-03T01:41Z` | Approximately 19:41 | Expected expiration of the original one-hour lease, based on the earlier launch/reservation evidence. **Exact lease end time and eventual termination status are unverified in the attached report.** |
| `2026-12-03T01:58:58Z` | 19:58:58 | A **later** `cmx vm status` log listed `smoke-user-42ca44` as SHUTOFF; the original smoke-test server was absent. This was **not** recorded in the same minute as the initial 404. |

The VM's deletion completed approximately **55 seconds after** Nova's CREATE event completed, and roughly **58 minutes before** the expected lease end. The times associated with Nova actions are distinct from the timing of Cloudmesh console messages.

---

## 2. Verified Facts

| Item | Value | Source |
|---|---|---|
| **Nova server UUID** | `8c62b502-c055-4b79-8da2-ed8b14cbc25d` | `chameleon-launch-2026-12-02.txt` line 21 |
| **Lease UUID** | `86147abd-17f0-4394-a19e-0983e8ae95f1` | `chameleon-launch-2026-12-02.txt` line 16 |
| **Create request-ID** | `req-0ead1643-d1ab-4149-beb1-47ce2b846108` | `chameleon-nova-action-details-2026-12-02.txt` line 11 |
| **Delete request-ID** | `req-ae622ed5-b12d-441d-8518-ecf9af6c1973` | `chameleon-nova-action-details-2026-12-02.txt` line 22 |
| **Create Keystone user-ID** | `dbeba2618d1babfc12e12a593f3670ffda8a3b1352a71beff6c29035e9a0c557` | `chameleon-nova-action-details-2026-12-02.txt` line 9 |
| **Delete Keystone user-ID** | `fd792efd40bd04f52a12856e254ede5a5bd14e2ed7b73f2ac66daf0660e1cdb4` | `chameleon-nova-action-details-2026-12-02.txt` line 20 |
| **Project ID (both actions)** | `b98273ba767b4c438ff5dab9a60c8896` | `chameleon-nova-action-details-2026-12-02.txt` lines 2, 10, 21 |
| **Lease duration** | 1 hour (as indicated in launch log) | `chameleon-launch-2026-12-02.txt` line 10 |
| **Lease scheduled end** | Approximately 19:41 CST | Based on the original lease/launch evidence; exact recorded expiration has not been independently reproduced here. |
| **VM launched with reservation flavor** | `reservation:0ca41cb3-8122-42c3-a3d1-b98a610ea4af` | `chameleon-launch-2026-12-02.txt` line 24 |
| **`cmx vm info` 404 request-ID** | `req-9e2af582-f286-4af4-8259-fb014d834ceb` | `chameleon-info-2026-12-02.txt` lines 2–4 |
| **`cmx vm status` execution timestamp** | `2026-12-02T19:58:58-06:00` (CST) | `chameleon-status-2026-12-02.txt` line 1 |
| **Issue #123 regression test (nonexistent-VM safety)** | Test exists in repository and validates that a delete request for a missing VM does **not** cause deletion of an unrelated single server. | Issue #123 and `tests/unit/test_chameleon_manager.py` |
| **PR #132** | Merged pull request that removed the unsafe single-server fallback and added strict validation in `ChameleonManager.delete`. | Pull-request metadata |
| **Legacy-VM deletion test** | Confirms that a VM exactly identified by name can be deleted even when the server lacks `cloudmesh_lease_id` metadata. | `tests/unit/test_chameleon_manager.py` |

---

## 3. Hypotheses (Plausible Explanations)

| # | Hypothesis | Rationale |
|---|---|---|
| 1 | **Automated platform cleanup** (e.g., an orphan-VM cleanup service) removed the instance shortly after it became ACTIVE. | The DELETE request occurred approximately one minute after CREATE and was attributed to a different Keystone user. This is consistent with a background service, but the evidence does not identify the initiating process. **Classification: UNCONFIRMED.** |
| 2 | **Manual deletion by another authorized client** using the OpenStack dashboard or CLI. | The DELETE user ID differs from the CREATE user ID, indicating a different authenticated identity. No corresponding Cloudmesh delete command appears in the captured logs. |
| 3 | **Metadata propagation delay** – the lease metadata (`cloudmesh_lease_id`) may not have been visible to a cleanup component when it examined the VM. | Cloudmesh writes metadata after the VM becomes ACTIVE. A visibility delay is possible, but no evidence establishes that a cleanup service checked the metadata or used it to decide whether to delete the server. |
| 4 | **Platform-side reservation-flavor handling issue** that caused the instance to be treated as an incorrectly associated resource. | The VM was launched using a `reservation:` flavor. No direct evidence establishes that Chameleon mishandled the reservation or that this triggered deletion. |

All explanations above remain hypotheses. None has been established as the root cause.

---

## 4. Limitations and Unavailable Information

| Missing information | Why it cannot be derived from current evidence |
|---|---|
| **Exact origin of the DELETE request** | Nova records the request ID and user ID, but does not identify the calling application or process in the evidence available. A Keystone identity lookup returned `Forbidden`. |
| **Post-delete lease state** | The available evidence does not include a confirmed lease-status record after deletion. |
| **Metadata visibility timing** | The logs do not establish the exact time when `cloudmesh_lease_id` became visible to other services. |
| **Automated cleanup policies** | Any applicable internal cleanup policies have not been established from the available evidence. |
| **Service account versus human operator** | The deleting Keystone user ID has not been resolved to a named identity. |

---

## 5. Questions for Chameleon Administrators

1. **Which component issued the DELETE request `req-ae622ed5-b12d-441d-8518-ecf9af6c1973`?**
   - Was it an automated service, a project-level process, or an authenticated human operator?

2. **Was an automated cleanup policy responsible?**
   - If so, what conditions triggered the deletion?

3. **What happened to lease `86147abd-17f0-4394-a19e-0983e8ae95f1`?**
   - Did the lease remain active after the VM was removed, or was it also terminated?

4. **Can the deleting Keystone identity be identified?**
   - Does the associated user ID belong to a service account or another authorized user?

5. **Were reservation association or metadata conditions involved?**
   - Is there evidence that the VM was classified as unreserved, or that metadata was unavailable when a cleanup decision was made?

These questions require infrastructure-side evidence beyond the current project user's permissions.

---

## 6. Comparison with Issue #123 and PR #132

| Aspect | Issue #123 | PR #132 | Current `dev3` |
|---|---|---|---|
| **Original problem** | When a requested VM could not be found and exactly one unrelated server existed, the provider could select that server for deletion. | Removed the unsafe fallback and strengthened VM identifier validation. | `ChameleonManager.delete()` uses `_resolve_delete_target()` to require a unique, valid target. |
| **Regression coverage** | A nonexistent-VM scenario could previously result in unintended deletion. | Added regression tests that verify the unrelated server and its floating IP remain untouched. | The regression tests remain present. They were not rerun during preparation of this report. |
| **Relevance to December 2** | The issue concerned incorrect server selection during a Cloudmesh delete operation. | The fix was merged into `dev3` on November 19, 2026. | The available evidence does not demonstrate that the issue #123 deletion path was exercised or that its fix regressed. |

**Assessment:** The December 2 incident does not establish a recurrence of issue #123.

The original unsafe single-server fallback is absent from the current `dev3` implementation. However, the available logs do not conclusively identify the software or process that initiated the observed deletion.

---

## 7. Existing Test Coverage

**Issue #123 regression test**

The existing `test_delete_nonexistent_with_single_server_is_safe()` verifies that:

- A deletion request for a nonexistent VM returns `False`.
- An unrelated server is not deleted.
- Floating-IP cleanup is not invoked for the unrelated server.
- The previous unsafe fallback does not execute.

**Legacy-VM deletion test**

The existing `test_delete_vm_without_lease_metadata()` confirms that a correctly identified legacy VM can be deleted even when `cloudmesh_lease_id` metadata is absent.

This is existing, intentional behavior. A new restriction on deleting servers without lease metadata would require a separate design decision and regression review.

**Testing limitation:** These tests were previously included in the repository and associated PR verification. They were not rerun while preparing this incident report.

No new test is claimed as completed in this report.

---

## 8. Recommendations

1. **Request an infrastructure audit investigation.** Provide Chameleon administrators with the server UUID, project ID, timestamps, and Nova DELETE request ID. Ask them to identify the authenticated initiating component and reason for deletion.

2. **Confirm the reservation lifecycle.** Determine whether the lease remained active after the VM was deleted and whether any resource-cleanup policy was involved.

3. **Consider a separate defense-in-depth enhancement.** Before a Cloudmesh-initiated deletion, retrieve the raw Nova server by its validated UUID and compare the server `user_id` with the authenticated session's user ID. The design must define how shared-project authorization, missing ownership information, and administrative overrides are handled.

4. **Keep future ownership checks separate from issue #123.** An ownership guard would apply only to deletion operations routed through Cloudmesh. It would not intercept direct Nova requests from external clients or infrastructure services, and it is not presented as a fix for this incident.

5. **Avoid destructive live reproductions.** Any future deletion-safety changes should first be evaluated through fully mocked unit tests, including assertions that no server deletion, floating-IP release, or lease cleanup occurs when validation fails.

---

## 9. Final Conclusion

Nova recorded a CREATE action beginning at `2026-12-03T00:42:16Z` with successful event completion at `00:42:22Z`, followed by a DELETE action beginning at `00:43:15Z` and successfully completing at `00:43:17Z`.

Both actions concerned instance `8c62b502-c055-4b79-8da2-ed8b14cbc25d`, but they were attributed to **different Keystone user IDs within the same OpenStack project**.

Cloudmesh subsequently returned HTTP 404 when looking up the instance. A later provider-status query did not list the original VM.

The deletion occurred well before the expected end of the one-hour reservation.

**The root cause remains unresolved.** Available evidence does not establish whether the deletion originated from platform automation, another authorized client, or another process.

The unsafe VM-selection fallback reported in issue #123 was already removed through merged PR #132. No evidence currently demonstrates a regression of that fix.

Further investigation by Chameleon administrators is required to identify the initiator and explain the premature deletion.

---

**Investigation status:** Completed evidence analysis; root cause pending external investigation.

**Code changes:** None.

**New pull requests:** None.

**Live destructive reproduction:** Not performed.

**Evidence location:** Local directory `~/work/cmx-dec03-evidence/`.

**Related GitHub references:**
- Issue #123: https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/123
- Merged PR #132: https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/132
