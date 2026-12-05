
# Jetstream2 Live Smoke-Test Verification

## Contributor and Environment

| Item | Details |
|---|---|
| Contributor | Stephanie Wallace (AnieWall) |
| Benchmark ID | swallace6 |
| Instructor | Professor Gregor |
| Course | CS 388/488 — Cloud Computing, DevOps, and AI |
| Date | December 4, 2026 |
| Provider | Jetstream2 |
| Branch | dev4 |
| Commit | 93efff4f9b57eb1ed0aba91d25a92ad464299b61 |
| Operating System | Windows 10 |
| Hardware | Dell Latitude 7480, 16 GB RAM |
| Python | 3.15.2 |
| Pytest | 9.2.0 |
| Terminal | Git Bash |
| Development Environment | Visual Studio Code |
| LLM Assistance | Cline with Gemma 4 and OpenAI ChatGPT |

## 1. Objective and Assignment Scope

Following Professor Gregor's revised instruction, Jetstream2 was selected as the single provider for the remaining weekly smoke-test requirement, allowing development efforts to prioritize the individual course project.

The verification followed the smoke-testing workflow outlined in Piazza #247, including the execution of upstream smoke tests, inspection of successful results, submission of native benchmark artifacts, and comparison against previous submissions.

Two distinct live testing activities were completed:

1. Supplementary custom automated Bash lifecycle smoke testing.
2. Native upstream Jetstream2 CLI smoke testing.

Both activities involved actual cloud infrastructure rather than mocked resources.

The native benchmark artifacts constitute the primary submission through [PR #8](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/8).

## 2. Investigation and Corrective Actions

Initial Multipass testing on dev3 encountered a configuration-loading blocker.

Testing on dev4 progressed to VM provisioning but encountered a native Multipass launch timeout and unavailable IPv4 address.

Jetstream2 was subsequently selected following successful provider connectivity and manual lifecycle verification.

### 2.1 Initial SSH Execution Failure

The first automated Jetstream2 run on December 3 encountered a 30-second SSH guest-command execution timeout.

The SSH agent was subsequently configured, and the required ED25519 identity was loaded.

The exact cause of the original timeout was not conclusively established.

### 2.2 Asynchronous VM Shutdown

The second automated execution successfully provisioned a VM and executed a remote guest command but failed during shutdown-state verification.

The script expected an immediate transition from ACTIVE to SHUTOFF following the stop command.

Cline with Gemma 4 assisted in reviewing the execution logs and inspecting the OpenStack provider implementation.

The investigation identified a premature state assertion in the Bash script.

The approved correction implemented bounded polling:

- Maximum of 12 verification attempts.
- Five-second sleeps following unsuccessful checks.
- Explicit verification of the SHUTOFF state.
- Failure reporting if the expected state was not reached.
- Preservation of existing deletion polling and cleanup mechanisms.

An unintended local modification to the provider's SSH timeout was detected through Git diff and reverted.

The successful final execution therefore retained the original provider implementation.

## 3. Native Upstream CLI Smoke-Test Execution

The contributor executed the upstream Jetstream2 CLI smoke-test module using the restored dev4 implementation.

### Execution Command

```bash
python -m pytest -q -vv tests/smoke/jetstream/test-jetstream-cli.py
```

### Observed Output

```text
2 passed, 346 warnings in 216.32s (0:03:36)

Pytest exit code: 0
```

### Verification Summary

| Verification | Result |
|---|---|
| Jetstream CLI lifecycle test | PASSED |
| Jetstream CLI start-with-name test | PASSED |
| Total pytest tests passed | 2 |
| Failed tests | 0 |
| Skipped tests | 0 |
| Warnings | 346 |
| Execution duration | 216.32 seconds |
| Terminal exit code | 0 |
| Native benchmark timers | 15 |
| Successful benchmark timers | 15 |
| Overall result | PASS |

The warning output included OpenStack SDK deprecation warnings. These warnings did not prevent successful execution.

The native TXT and JSON artifacts were generated automatically by the Cloudmesh benchmarking framework.

## 4. Native Benchmark Results

All 15 recorded benchmark operations returned status `ok`.

| Operation | Status | Duration (seconds) |
|---|---|---:|
| provider_list | ok | 0.0429 |
| provider_set | ok | 0.0292 |
| start | ok | 85.2886 |
| list | ok | 0.9259 |
| run | ok | 2.4260 |
| stop | ok | 2.7874 |
| security-group | ok | 1.0665 |
| ssh-config | ok | 0.0251 |
| delete | ok | 4.5349 |
| image | ok | 2.5895 |
| flavor | ok | 1.0845 |
| key_list | ok | 1.0795 |
| key_list_all | ok | 26.9471 |
| key_upload | ok | 0.8353 |
| key_delete | ok | 0.5424 |

The native JSON artifact was independently validated using Python's JSON parser.

Its experiment, system, and timers sections were inspected, and recorded timer values were compared with the native TXT output.

The 15 benchmark timers represent recorded operations within the upstream smoke-test execution, not 15 separate pytest tests.

## 5. Comparative Benchmark Analytics

Cline with Gemma 4 assisted in comparing the December 4 native benchmark artifacts against Professor Gregor's October 26 reference and earlier student benchmark submissions.

### 5.1 Operation Coverage

| Benchmark Submission | Recorded Operations | Successful Operations |
|---|---:|---:|
| Professor Gregor — October 26 | 15 | 15 |
| Earlier student submission — November 5 | 4 | 4 |
| Earlier student submission — November 19 | 4 | 4 |
| swallace6 — December 4 | 15 | 15 |

Independent verification established that the December 4 benchmark records the same 15 operation names as Professor Gregor's reference.

Every recorded operation returned status `ok`.

The two earlier student benchmark files each contained four successful operations. Both files belonged to the same contributor.

The absence of additional operations does not independently establish that those operations failed.

### 5.2 Comparison Against Professor Gregor's Reference

| Operation | Professor Gregor (s) | swallace6 (s) |
|---|---:|---:|
| provider_list | 0.004 | 0.0429 |
| provider_set | 0.003 | 0.0292 |
| start | 80.392 | 85.2886 |
| list | 1.419 | 0.9259 |
| run | 3.720 | 2.4260 |
| stop | 5.042 | 2.7874 |
| security-group | 1.140 | 1.0665 |
| ssh-config | 0.001 | 0.0251 |
| delete | 6.867 | 4.5349 |
| image | 2.188 | 2.5895 |
| flavor | 1.527 | 1.0845 |
| key_list | 1.543 | 1.0795 |
| key_list_all | 2.609 | 26.9471 |
| key_upload | 1.642 | 0.8353 |
| key_delete | 1.383 | 0.5424 |

VM startup duration was comparable to Professor Gregor's reference.

Remote command execution, VM stopping, and deletion recorded shorter durations in the December 4 run.

The `key_list_all` operation recorded a substantially longer duration but completed successfully.

The cause of this performance difference was not established through controlled experimentation.

Differences in hardware, operating systems, software revisions, network performance, and cloud-provider conditions limit direct performance comparisons.

The primary verification outcome is matching functional operation coverage and successful execution rather than demonstrating superior performance.

## 6. Supplementary Automated Bash Lifecycle Smoke Test

A separate automated Bash smoke test was executed to investigate and verify the live VM lifecycle.

| Lifecycle Operation | Result |
|---|---|
| Provider inventory | PASS |
| Live VM provisioning | PASS |
| ACTIVE state verification | PASS |
| Floating-IP allocation | PASS |
| SSH connectivity | PASS |
| VM inventory verification | PASS |
| Remote hostname execution | PASS |
| VM shutdown | PASS |
| SHUTOFF state verification | PASS |
| VM deletion | PASS |
| Post-deletion inventory verification | PASS |

### Execution Details

- Started: December 4, 2026, 14:24:10 CST.
- Completed: December 4, 2026, 14:27:34 CST.
- Elapsed duration: 204 seconds.
- Terminal exit code: 0.
- Final result: PASS.

The temporary test VM was removed from the provider inventory.

The pre-existing project VM was preserved.

The supplementary Bash script is identical to the successfully executed script, as verified through byte-for-byte comparison using `cmp`.

The sanitized execution log preserves all 116 lines of the original successful run.

The supplementary results are maintained separately from the native upstream benchmark submission.

## 7. Official Results Submission

The native benchmark artifacts were committed and submitted to the official results repository.

- Repository: [cloudmesh-ai/cloudmesh-ai-vm-results](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results)
- Pull request: [PR #8 — Successful Jetstream2 Upstream CLI Smoke-Test Results](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/8)
- Results commit: `d7b4985`
- Submission date: December 4, 2026.

### Submitted Native Artifacts

- `swallace6/smoke/jetstream-cli-swallace6-dev4-2026-12-04--16-52.txt`
- `swallace6/smoke/json/jetstream-cli-swallace6-dev4-2026-12-04--16-52.json`

These artifacts were generated by the upstream Cloudmesh benchmarking framework rather than manually constructed by an LLM.

Instructor acceptance, merging, and recovery of previous assignment marks remain subject to Professor Gregor's assessment.

## 8. LLM-Assisted Development and Human Oversight

Cline using Gemma 4 (`gemma-4-31b-it`) and OpenAI ChatGPT supported the investigation, debugging, script development, comparative analytics, verification guidance, and documentation.

Cline assisted with:

- Analysis of actual smoke-test execution logs.
- OpenStack source-code inspection.
- Identification of asynchronous shutdown behavior.
- Diagnosis of premature Bash assertion failure.
- Implementation of bounded state polling.
- Submission artifact preparation.
- Comparative benchmark analytics.

Independent verification identified several AI-generated discrepancies:

- An unintended provider SSH timeout modification.
- An abbreviated replacement script that differed from the tested script.
- A generated execution summary that did not preserve the original log.
- Unsupported test names in a generated JSON artifact.
- An incorrect benchmark count of 14 instead of 15.
- An unsupported explanation for the `key_list_all` performance difference.

These discrepancies were rejected or corrected using actual execution logs, Git differences, Python validation, and direct artifact comparison.

Cline subsequently encountered a file-access and terminal-output limitation during the final documentation review.

The actual documents were exported through Git Bash and reviewed directly with ChatGPT assistance.

The contributor retained responsibility for authorizing changes, executing live tests, reviewing AI-generated recommendations, validating evidence, and submitting verified results.

Further details are available in the [AI Usage Report](ai-usage.md).

## 9. Reproducibility

The official smoke tests can be reproduced from the tested Cloudmesh revision using:

- The appropriate Python virtual environment.
- Authorized Jetstream2 access.
- Sufficient cloud allocation.
- Valid SSH configuration.
- A configured SSH agent.
- The appropriate Cloudmesh results repository setup.

The upstream test command is:

```bash
python -m pytest -q -vv tests/smoke/jetstream/test-jetstream-cli.py
```

The supplementary Bash script should be executed from the configured cloudmesh-ai-vm development workspace.

Successful reproduction depends on the availability and configuration of the required infrastructure and credentials.

No universal cross-environment compatibility is claimed.

## 10. Supporting Evidence

### Official Native Benchmark Evidence

- [Jetstream2 Results Submission — PR #8](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/8)

### Supplementary Evidence

- [Executable Bash Smoke Test](jetstream-smoke-2026-12-04.sh)
- [Sanitized Execution Log](jetstream-cli-swallace6-2026-12-04.txt)
- [Structured Supplementary Results](jetstream-cli-swallace6-2026-12-04.json)
- [AI-Assisted Development and Verification](ai-usage.md)

## 11. Limitations

- Verification is limited to the selected Jetstream2 provider and the tested development environment.
- The upstream CLI smoke tests and supplementary Bash smoke test are separate executions.
- Only the specified upstream CLI smoke-test module is claimed as executed.
- The results do not establish exhaustive provider or production-system verification.
- Floating-IP release was not independently verified.
- Supplementary operation-level durations were not separately instrumented.
- Comparative benchmark measurements were not obtained under controlled identical conditions.
- Unit-test results are not represented as live infrastructure smoke-test results.
- Instructor acceptance of PR #8 remains unconfirmed.

## 12. Relevance to the Biometric Contracts Project

The verified Jetstream2 infrastructure capabilities provide a technical foundation for deploying the Cloud-Native Biometric Consent and Audit Platform.

The investigation demonstrates the importance of:

- Automated infrastructure provisioning.
- SSH-based remote execution.
- Explicit infrastructure-state verification.
- Bounded polling for asynchronous operations.
- Failure handling and resource cleanup.
- Reproducible deployment workflows.
- Evidence-based validation of LLM-generated recommendations.

These principles will inform the deployment and testing of the biometric consent application on non-local cloud infrastructure.

Application-level consent enforcement, revocation, authorization, and distributed auditability remain separate implementation and testing objectives.

## 13. Final Assessment

The selected upstream Jetstream2 CLI smoke-test module completed successfully with two passing pytest tests, an exit code of zero, and 15 successful native benchmark operations matching the recorded operation coverage of Professor Gregor's reference.

The separate supplementary automated lifecycle smoke test also completed successfully.

The native results were submitted through PR #8, with supporting investigation and AI usage documentation maintained in the coursework repository.

**FINAL TECHNICAL RESULT: PASS — LIVE JETSTREAM2 SMOKE TESTS SUCCESSFULLY EXECUTED, BENCHMARK RESULTS VERIFIED, AND OFFICIAL RESULTS SUBMITTED FOR REVIEW.**