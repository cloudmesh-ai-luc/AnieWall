
# AI-Assisted Development and Verification

## Jetstream2 Live Smoke Testing and Benchmark Analytics

- **Contributor:** Stephanie Wallace (AnieWall)
- **Benchmark ID:** swallace6
- **Instructor:** Professor Gregor
- **Course:** CS 388/488 — Cloud Computing, DevOps, and AI
- **Reporting Period:** December 3–4, 2026

## 1. Tools Used

| Tool | Purpose |
|---|---|
| Visual Studio Code | Development and documentation environment |
| Cline | LLM-assisted source inspection, debugging, implementation, and analytics |
| Gemma 4 (`gemma-4-31b-it`) | LLM configured within Cline |
| OpenAI ChatGPT | Technical guidance, independent analytical review, verification planning, and documentation |
| Git Bash | Independent command execution and verification |
| Git | Change control and version management |
| Python and Pytest | Upstream smoke-test execution and structured artifact validation |

## 2. Objective

The objective was to demonstrate the responsible integration of LLM-assisted development into the Cloudmesh Jetstream2 smoke-testing workflow.

LLM assistance was used to support technical investigation and development rather than replace actual infrastructure testing.

Successful execution was established through real terminal output, native benchmark artifacts, source-code inspection, and independent verification.

## 3. Cline Contributions

Cline with Gemma 4 assisted with:

- Analysis of actual smoke-test execution logs.
- Inspection of OpenStack provider source code.
- Investigation of SSH guest-execution timeout behavior.
- Identification of asynchronous VM shutdown behavior.
- Diagnosis of premature Bash assertion failure.
- Implementation of bounded shutdown-state polling.
- Bash syntax validation.
- Submission artifact planning.
- Comparative analytics of native Jetstream CLI benchmark artifacts.
- Proposed documentation improvements.

## 4. Technical Investigation

The first automated Jetstream2 execution on December 3 encountered a 30-second SSH guest-command timeout.

The SSH agent was subsequently configured, and the required ED25519 identity was loaded.

The exact cause of the original timeout was not conclusively established.

The second execution successfully provisioned a VM and executed a remote guest command but failed when the Bash script expected an immediate transition from ACTIVE to SHUTOFF.

Cline assisted in identifying the premature shutdown-state assertion.

The approved correction introduced bounded polling into the supplementary Bash smoke-test script:

- Maximum of 12 verification attempts.
- Five-second sleeps following unsuccessful checks.
- Explicit verification of the SHUTOFF state.
- Preservation of existing failure handling and cleanup mechanisms.

The developer independently reviewed the proposed correction and validated the resulting script.

## 5. AI-Generated Errors and Corrective Actions

### 5.1 Unintended Provider Modification

An unintended local modification increased the provider SSH timeout from 30 to 60 seconds.

Git diff exposed the modification.

The change was archived, and the original provider source was restored.

The successful final execution retained the original provider implementation.

The approved correction remained restricted to the supplementary Bash smoke-test script.

### 5.2 Incorrect Replacement Script

During submission preparation, Cline generated an abbreviated replacement script rather than preserving the successfully executed script.

Independent byte-for-byte comparison using `cmp` identified the discrepancy.

The original tested script was restored and verified.

### 5.3 Incomplete Execution Log

Cline generated a 16-line execution summary instead of preserving the original 116-line execution log.

The original execution evidence was restored through programmatic redaction while retaining its full line count.

The successful execution marker was independently verified.

### 5.4 Unsupported Structured Results

An AI-generated JSON artifact included unsupported test names, including:

- API Version Check.
- Data Pipeline Latency.
- Authentication Handshake.

These entries were not accepted as actual smoke-test results.

The inaccurate artifact was replaced with structured results derived from the real execution evidence.

The resulting custom JSON remained separate from the native upstream benchmark artifacts.

### 5.5 Incorrect Benchmark Timer Count

During comparative benchmark analytics, Cline incorrectly reported 14 benchmark timers.

Independent Python-based inspection established that the native benchmark contained 15 recorded timers, all with status `ok`.

The corrected count was incorporated into the final documentation.

### 5.6 Unsupported Performance Explanation

Cline suggested that the longer `key_list_all` duration could be attributed to differences between Windows and macOS or network latency.

The proposed explanation was not independently established.

The final comparative report records the observed duration difference without presenting an unverified cause as a confirmed finding.

## 6. Native Upstream Benchmark Analytics

Cline with Gemma 4 assisted in comparing the December 4 Jetstream2 native benchmark artifacts against Professor Gregor's October 26 reference and earlier student submissions.

Independent verification established the following:

| Benchmark Submission | Recorded Operations | Successful Operations |
|---|---:|---:|
| Professor Gregor — October 26 | 15 | 15 |
| Earlier student submission — November 5 | 4 | 4 |
| Earlier student submission — November 19 | 4 | 4 |
| swallace6 — December 4 | 15 | 15 |

The December 4 benchmark matched the 15 recorded operation names in Professor Gregor's reference.

The two earlier student files belonged to the same contributor.

The absence of additional recorded operations in those files was not interpreted as evidence of failed tests.

The native TXT and JSON artifacts were independently inspected for consistency.

The native JSON was also validated using Python's JSON parser.

## 7. Verified Execution Results

The contributor executed the upstream Jetstream2 CLI smoke-test module:

```bash
python -m pytest -q -vv tests/smoke/jetstream/test-jetstream-cli.py
```

The observed result was:

```text
2 passed, 346 warnings in 216.32s (0:03:36)

Pytest exit code: 0
```

The Cloudmesh benchmarking framework generated native TXT and JSON artifacts containing 15 successful recorded benchmark operations.

These artifacts were not generated by an LLM.

The native results were submitted through [PR #8](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/8).

The supplementary Bash lifecycle test also completed successfully, with an elapsed duration of 204 seconds and terminal exit code 0.

The two executions are documented separately.

## 8. Final Documentation Review

Cline encountered terminal-output and file-access limitations during the final documentation review.

The tool reported that it could not retrieve the requested source document contents.

Its recommendations were therefore treated as proposed documentation guidance rather than evidence of a completed document inspection.

The actual documents were exported through Git Bash and reviewed directly with ChatGPT assistance.

The final documentation was prepared to preserve historical coursework, distinguish native benchmark results from supplementary evidence, and accurately represent the contribution of LLM-assisted development.

## 9. Human Oversight and Responsibility

The contributor retained responsibility for:

- Reviewing and authorizing proposed changes.
- Configuring the development environment.
- Executing actual live infrastructure tests.
- Inspecting Git differences.
- Reverting unintended source-code modifications.
- Rejecting unsupported AI-generated results.
- Preserving authentic execution evidence.
- Validating the native benchmark artifacts.
- Independently reviewing comparative analytics.
- Verifying temporary VM removal.
- Reviewing the final documentation.
- Submitting verified results through GitHub.

Floating-IP release was not independently verified and is therefore retained as a limitation.

Instructor acceptance and recovery of previous assignment marks remain subject to Professor Gregor's assessment.

## 10. Lessons for LLM-Assisted DevOps

The investigation demonstrates that effective LLM-assisted software development requires more than generating code or receiving a completion message from an AI tool.

Independent verification remains necessary because an LLM may:

- Modify files outside the approved scope.
- Produce syntactically valid but functionally incorrect code.
- Generate summaries that omit essential execution evidence.
- Introduce unsupported test names or measurements.
- Miscount benchmark operations.
- Propose unverified explanations for observed performance differences.
- Encounter tool-access limitations that prevent actual verification.

The corrective workflow demonstrated the importance of:

- Human authorization and oversight.
- Git-based change control.
- Preservation of original execution evidence.
- Independent testing and validation.
- Reproducible development procedures.
- Accurate reporting of observed results and limitations.

These principles are also relevant to the subsequent development and deployment of the Cloud-Native Biometric Consent and Audit Platform.

## 11. Supporting Evidence

- [Technical Verification and Benchmark Analysis](jetstream-verification-swallace6-2026-12-04.md)
- [Supplementary Executable Smoke Test](jetstream-smoke-2026-12-04.sh)
- [Sanitized Execution Log](jetstream-cli-swallace6-2026-12-04.txt)
- [Structured Supplementary Results](jetstream-cli-swallace6-2026-12-04.json)
- [Official Native Benchmark Submission — PR #8](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/8)

## 12. Acknowledgment

Cline with Gemma 4 and OpenAI ChatGPT were used for technical investigation, source-code inspection, debugging assistance, scripting, comparative analytics, verification guidance, and documentation preparation.

AI-generated suggestions and artifacts were subject to human review, independent verification, and correction.

The contributor retained responsibility for the accuracy, integrity, and submission of the work.

**FINAL ASSESSMENT: LLM-ASSISTED DEVELOPMENT DEMONSTRATED WITH INDEPENDENT VALIDATION, HUMAN OVERSIGHT, AND AUTHENTIC LIVE INFRASTRUCTURE TESTING.**