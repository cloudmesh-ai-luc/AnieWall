# Cloud-Native Biometric Consent and Audit Platform

## Biometric Contracts

**Student:** Stephanie Wallace  
**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Instructor:** Professor Gregor von Laszewski  
**Institution:** Loyola University Chicago  
**Date:** December 9, 2026  
**Status:** Implemented, deployed, and technically verified

[GitHub Repository](https://github.com/cloudmesh-ai-luc/AnieWall)

---

## 1. Executive Summary

The Cloud-Native Biometric Consent and Audit Platform investigates how biometric consent can be transformed from a documented administrative requirement into an enforceable and auditable technical authorization control.

The project addresses the challenge of ensuring that biometric-processing requests respect the purpose, validity, and withdrawal of an individual's consent while maintaining accountability throughout the consent lifecycle.

The implemented platform integrates an authenticated FastAPI application, a deterministic Python consent engine,  a role-based browser interface, and transactional PostgreSQL storage. The application operates within a containerized environment deployed on a Jetstream2 OpenStack virtual machine provisioned using Cloudmesh.

The implementation applies Cloud Computing through remote infrastructure provisioning, DevOps through reproducible deployment and independent technical verification, and
Artificial Intelligence through assisted software engineering. Security principles are incorporated through role-based access control, least-privilege database permissions, restricted network exposure, and protected audit records.

The completed prototype demonstrates authenticated consent creation, purpose-specific authorization, revocation, administrator access restrictions, and persistent auditability within a functioning cloud environment.

All demonstration data is synthetic, and the authorization mechanism remains independent of LLM inference.

The project establishes a technical foundation for continued Biometric Contracts research into secure, enforceable, auditable, and distributed biometric consent governance.

Detailed verification results and supporting technical evidence are provided in [Appendix A](#appendix-a-verified-results-and-evidence).

---

## 2. Problem Statement and Research Motivation

The project builds upon the ongoing Biometric Contracts research, which investigates the relationship between consent governance, privacy requirements, and technical enforcement in biometric systems.

The central research question is:

> How can we design biometric systems in which consent is not merely documented, but translated into enforceable technical controls that remain auditable throughout the data lifecycle?

The prototype demonstrates how an application can evaluate whether a synthetic subject has authorized a particular processing purpose and whether that authorization remains valid at the time of verification.

Relevant research foundations include:

- General Data Protection Regulation (GDPR)
- Illinois Biometric Information Privacy Act (BIPA)
- Ghana Data Protection Act, 2012 (Act 843)
- ISO/IEC 27560 — Consent record information structure
- ISO/IEC 24745 — Biometric information protection
- ISO/IEC 23894 — Artificial intelligence risk management

These frameworks inform the design. The prototype does not claim regulatory certification or comprehensive legal compliance.

---

## 3. Implemented System Architecture

The final deployment uses four architectural layers.

| Layer | Implementation | Responsibility |
| --- | --- | --- |
| Presentation | HTML, CSS, JavaScript | Role-based operational interface |
| Application | FastAPI and Python | Authentication and consent authorization |
| Persistence | PostgreSQL 17 and Psycopg | Transactional consent and audit storage |
| Infrastructure | Jetstream2, OpenStack, Docker Compose | Cloud execution and service isolation |

### 3.1 Deployment Architecture

```text
LOCAL CLIENT ENVIRONMENT

    Subject / Relying Client / Auditor
                    |
             Browser Interface
             localhost:18000
                    |
             Encrypted SSH Tunnel
                    |
================================================
JETSTREAM2 OPENSTACK CLOUD

    Ubuntu 24.04 Virtual Machine
    Docker Compose
                    |
    Application Container
    Host loopback port 8000
                    |
    FastAPI Authentication Boundary
                    |
    Deterministic Consent Engine
                    |
    Transactional Storage Interface
                    |
    Restricted PostgreSQL Connection
                    |
    PostgreSQL 17 Container
       |                    |
    Consent Records      Audit Events
       |                    |
       +--------------------+
                    |
          Persistent Docker Volume
================================================

ENGINEERING TOOLCHAIN

Cloudmesh | GitHub | pytest | Docker | Cline | LLMs
```

### 3.2 Architectural Boundaries

The application is accessed through an SSH tunnel rather than a publicly published application endpoint.

The database container is not published to the VM's external network interface.

Both services run on one cloud virtual machine. This is a containerized cloud prototype rather than a geographically distributed or highly available production deployment.

The architecture separates application authentication, consent enforcement, persistent storage, and infrastructure administration.

LLMs belong to the engineering toolchain and are not part of the runtime authorization path.

---

## 4. Application Design and Consent Lifecycle

The application separates authenticated identities from user-supplied processing requests.

### 4.1 System Roles

| Role | Authorized Operations |
| --- | --- |
| Subject | Grant, inspect, and revoke own consent |
| Relying client | Verify permission for registered purposes |
| Auditor | Retrieve authorized audit records |
| Application administrator | No consent override or audit-reading privileges |

### 4.2 Consent Lifecycle

1. A subject authenticates.
2. The subject grants consent for a registered purpose.
3. The consent record and associated audit event are committed.
4. A relying client requests authorization.
5. The engine evaluates the current consent state and purpose.
6. The engine returns a deterministic ALLOW or DENY.
7. The subject may withdraw consent.
8. Subsequent verification evaluates the revoked state.
9. Authorized auditors inspect recorded lifecycle events.

### 4.3 Demonstrated Authorization Decisions

| Scenario | Decision | Reason |
| --- | --- | --- |
| Active account authentication consent | ALLOW | `active-purpose-matched` |
| Client requests advertising | DENY | `client-purpose-not-permitted` |
| Previously authorized purpose after revocation | DENY | `revoked` |
| Unauthorized administrator override | Rejected | Role restriction |

Consent verification is not biometric recognition. It determines permission for a simulated processing operation before that operation is performed.

An external relying application must actually respect the returned decision for enforcement to be effective.

---

## 5. Source Code Architecture

The implementation separates business logic, HTTP interfaces, storage, deployment, and verification.

| Source Component | Responsibility |
| --- | --- |
| `src/biometric_consent/consent.py` | Deterministic consent policies |
| `src/biometric_consent/api.py` | FastAPI authentication and endpoints |
| `src/biometric_consent/storage.py` | Storage and transaction contracts |
| `src/biometric_consent/memory_store.py` | In-memory storage implementation |
| `src/biometric_consent/postgres_store.py` | Transactional PostgreSQL implementation |
| `src/biometric_consent/config.py` | Storage configuration |
| `src/biometric_consent/web/` | Browser-based operational interface |
| `migrations/mvp3/` | Database schema, roles, and privileges |
| `Dockerfile` | Application container packaging |
| `compose.yaml` | Application and database orchestration |
| `scripts/` | Provisioning and verification procedures |
| `tests/` | Automated application and integration tests |

### 5.1 Application Programming Interface

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Application liveness |
| GET | `/system/info` | Storage backend and source fingerprint |
| GET | `/session` | Authenticated identity and role |
| POST | `/consents` | Create consent |
| GET | `/consents/{id}` | Retrieve consent |
| POST | `/consents/{id}/revoke` | Withdraw consent |
| POST | `/verifications` | Evaluate processing authorization |
| GET | `/audit/events` | Retrieve audit history |

Authentication uses demonstration bearer credentials mapped to trusted server-side identities.

The client cannot assign its own role by submitting a role value in a request.

### 5.2 Repository Structure

```text
AnieWall/
|
|-- assignments/
|   |-- STATUS.md
|   |-- reports/
|       |-- evidence/
|
|-- project/
|   |-- project.md
|   |-- presentation/
|
|-- docs/
|   |-- index.md
|   |-- architecture.md
|   |-- security.md
|   |-- project/
|       |-- project.md
|
|-- src/
|   |-- biometric_consent/
|       |-- api.py
|       |-- consent.py
|       |-- config.py
|       |-- demo.py
|       |-- storage.py
|       |-- memory_store.py
|       |-- postgres_store.py
|       |-- web/
|
|-- migrations/
|   |-- mvp3/
|
|-- deploy/
|   |-- postgres/
|
|-- scripts/
|-- tests/
|-- Dockerfile
|-- compose.yaml
|-- Makefile
|-- mkdocs.yml
|-- pyproject.toml
|-- README.md
```

---

## 6. Persistent Data Architecture

PostgreSQL was selected to support durable storage, transaction management, database role separation, concurrency controls, and explicit access privileges.

The in-memory implementation remains available for isolated development and repeatable testing.

### 6.1 Transactional Consistency

Consent operations and their corresponding audit events are committed within the same transaction.

If an audit operation fails, the associated transaction can be rolled back rather than leaving an incomplete consent lifecycle record.

PostgreSQL advisory transaction locks serialize cooperating consent transactions. Database constraints also prevent duplicate active consent records.

The implementation was tested for:

- Concurrent consent grants.
- Duplicate active consent rejection.
- Idempotent revocation.
- Transaction rollback.
- Shared storage across service instances.
- Audit-event persistence.

### 6.2 Consent Records

Consent records contain structured information necessary to evaluate the authorization state, including:

- Consent identifier.
- Synthetic subject identifier.
- Approved processing purpose.
- Creation timestamp.
- Revocation timestamp.

### 6.3 Audit Records

Audit records provide evidence of consent-related operations and authorization decisions.

They contain structured information concerning the action, actor, role, subject, purpose, outcome, reason, and relevant timestamps.

The audit mechanism supports reconstruction of the consent lifecycle without storing actual biometric samples.

### 6.4 Persistence Boundary

The PostgreSQL database uses a named Docker volume.

The live cloud verification confirmed that consent state, revocation timestamps, and audit history survived application and database container restarts.

Recovery following complete VM or storage loss has not been demonstrated.

---

## 7. Cloud Computing Implementation

### 7.1 Deployment Environment

| Component | Configuration |
| --- | --- |
| Cloud provider | Jetstream2 |
| Infrastructure platform | OpenStack |
| Provisioning framework | Cloudmesh |
| Instance flavor | m3.small |
| Guest operating system | Ubuntu 24.04 |
| Application runtime | Python 3.15.2 |
| Database | PostgreSQL 17 |
| Database driver | Psycopg 3.3.10 |
| Container orchestration | Docker Compose |
| Application access | SSH local port forwarding |

### 7.2 Cloudmesh Infrastructure Management

Cloudmesh provided the infrastructure-management layer. The project used its Jetstream provider to provision the cloud virtual machine.

The application deployment is independently verifiable through the cloud VM, Docker Compose, HTTP endpoints, and database-backed lifecycle tests.

### 7.3 Containerization

The Dockerfile packages the application and its runtime dependencies into a container image.

Docker Compose coordinates the application and PostgreSQL services, including:

- Service dependencies.
- Container health checks.
- Externalized environment configuration.
- Internal service communication.
- Restricted host-port publication.
- Persistent database storage.

The application container operates independently of the database container, allowing controlled application replacement without restarting PostgreSQL.

### 7.4 Deployment Scope

The original proposal considered Chameleon, Azure, and multi-cloud deployment.

The final implementation prioritized one verified non-local cloud environment, consistent with the simplified class project scope.

Azure and Chameleon are not part of the final application deployment.

---

## 8. Security Architecture and Administrator Misuse

The security model separates application authorization, database privileges, and infrastructure administration.

### 8.1 Implemented Controls

- Trusted server-side identity and role mapping.
- Purpose-specific deterministic authorization.
- Denial of unauthorized consent operations.
- Restricted application database roles.
- Transactional consent and audit recording.
- Prevention of duplicate active consent records.
- Restricted database modification privileges.
- Revocation and reactivation safeguards.
- Loopback-only application port publication.
- Database isolation from external port publication.
- Non-root application container execution.
- Externalized credentials excluded from source control.
- Synthetic data throughout the demonstration.

### 8.2 Database Audit Protection

The restricted application database role can read and append audit events but cannot update, delete, or truncate them.

Consent modification is restricted to permitted revocation operations.

Database safeguards prevent unauthorized reactivation and revocation timestamp modification.

The live security checks used a restricted test database role with the corresponding schema and privilege configuration.

### 8.3 Administrator Misuse

An application administrator cannot override consent or retrieve restricted audit records through the API.

However, a fully privileged VM administrator or PostgreSQL superuser remains outside this application security boundary.

The audit architecture is privilege-protected, not cryptographically immutable against all infrastructure administrators.

This distinction addresses the concern raised during classroom discussions regarding the potential misuse of privileged administrative access.

### 8.4 Threat Model

| Threat | Implemented Mitigation | Remaining Limitation |
| --- | --- | --- |
| Unauthorized consent creation | Authenticated subject role | Demonstration credentials |
| Processing for an unapproved purpose | Deterministic purpose checks | External clients must respect decisions |
| Processing after revocation | Current-state verification | External processing is simulated |
| Duplicate active consent | Database uniqueness constraint | No distributed database deployment |
| Audit modification | Restricted database privileges | Superusers remain trusted |
| Administrator override | Application role enforcement | VM administrators retain infrastructure privileges |
| Credential exposure | Externalized configuration and rotation procedures | Production secrets management not implemented |
| Network exposure | SSH tunneling and loopback port publication | Public HTTPS deployment not implemented |
| LLM-generated authorization errors | LLM excluded from authorization path | Runtime advisory integration remains future work |

### 8.5 Credential Management

Demonstration credentials are supplied through environment configuration outside source control.

Following an accidental credential disclosure during development, three demonstration tokens were rotated and the application container recreated.

The first rotation was verified by confirming that the old tokens returned HTTP 401 and their replacements authenticated with the correct roles.

A subsequent disclosure in development conversation was identified, and another rotation was deferred.

These demonstration credentials must not be reused for production purposes and should be rotated or invalidated before any broader access is permitted.

### 8.6 Cloud Shared Responsibility

The infrastructure provider supplies the underlying cloud computing environment.

The application developer remains responsible for application authentication, authorization, guest operating system configuration, application security, database access restrictions, credential management, and consent enforcement.

The project therefore treats cloud infrastructure security and application security as related but distinct responsibilities.

---

## 9. DevOps and Reproducibility

The engineering workflow combines:

- Git and GitHub version control.
- Incremental implementation and regression checkpoints.
- Isolated Python virtual environments.
- Automated pytest verification.
- Explicit PostgreSQL migrations.
- Docker-based application packaging.
- Docker Compose service configuration.
- Cloudmesh infrastructure provisioning.
- Live application smoke testing.
- Timestamped verification evidence.
- SHA-256 evidence integrity manifests.
- MkDocs technical documentation.

### 9.1 Reproducible Development Commands

```bash
python -m pip install -e ".[dev,docs]"
python -m pytest -q
python -m pip check
python -m mkdocs build --strict
```

The full PostgreSQL integration suite requires the separately configured test database and restricted test role.

### 9.2 Deployment and Health Inspection

```bash
sudo docker compose ps
```

```bash
curl --fail --silent http://127.0.0.1:8000/health
```

```bash
curl --fail --silent http://127.0.0.1:8000/system/info
```

The repository includes deployment configuration, database initialization scripts, and verification procedures.

The full deployment requires cloud access, SSH configuration, Docker, and privately generated environment credentials.

### 9.3 Implementation Milestones

| Milestone | Implementation | Status |
| --- | --- | --- |
| MVP 1 | Deterministic consent lifecycle engine | Completed |
| MVP 2 | Authenticated FastAPI application | Completed |
| MVP 3 | PostgreSQL persistence and protected audit storage | Completed |
| MVP 4 | Containerized Jetstream2 deployment | Completed |
| Final enhancement | Role-based operational interface and cloud revalidation | Completed |
| Runtime LLM adapter | Consent-language interpretation | Deferred to future research |
| Final delivery | Technical documentation and classroom walkthrough | In progress |

### 9.4 Version Control and Recovery Checkpoints

Git feature branches and verification tags were used to preserve independently tested implementation milestones.

The original verified MVP 4 checkpoint remains available through the `mvp4-verified` tag.

The final interface implementation was subsequently tested locally and redeployed to Jetstream2.

Evidence was archived separately from the tested application source so that documentation updates do not alter the identity of the verified application revision.

---

## 10. Testing and Technical Validation

Three distinct verification categories were used.

### 10.1 Automated Regression and Integration Testing

The final local suite completed with:

```text
101 passed in 12.10s
Exit code: 0
```

The suite includes consent lifecycle behavior, authentication, API validation, storage contracts, concurrency, transaction rollback, and PostgreSQL integration.

### 10.2 Live Cloud Database Security Verification

Sixteen checks passed against the PostgreSQL deployment using the restricted test database role.

These included:

- Restricted database connection.
- Consent and audit insertion.
- Duplicate active consent rejection.
- Unauthorized subject identity modification.
- Consent deletion and truncation restrictions.
- Audit modification, deletion, and truncation restrictions.
- Authorized revocation.
- Unauthorized reactivation rejection.
- Revocation timestamp protection.
- Database owner role assumption restrictions.
- Unauthorized schema creation restrictions.
- Synthetic test-record rollback.

```text
ALL 16 DATABASE SECURITY CHECKS PASSED
Exit code: 0
```

### 10.3 Live Cloud Application Smoke Testing

The final cloud smoke test was executed on December 9, 2026, against the deployed Jetstream2 application.

All 21 checks passed in 5.77 seconds with exit code 0.

The verification included:

- Restricted database connectivity.
- Live application availability.
- Homepage and stylesheet availability.
- Unauthenticated request rejection.
- Authenticated consent creation.
- Authorized and unauthorized processing decisions.
- Duplicate consent rejection.
- Administrator override and audit-access rejection.
- Application restart persistence.
- Consent revocation enforcement.
- Database restart persistence.
- Preservation of audit history and revocation timestamps.

```text
Total checks passed: 21
Elapsed seconds: 5.77
ALL LIVE CLOUD APPLICATION SMOKE CHECKS PASSED
Exit code: 0
```

### 10.4 Testing Methodology

| Testing Category | Purpose |
| --- | --- |
| Unit testing | Validate individual software components |
| Regression testing | Detect unintended behavior changes |
| Integration testing | Validate interactions between application and database components |
| Security testing | Verify authentication, authorization, and database restrictions |
| Live smoke testing | Verify essential behavior in the deployed cloud environment |
| Manual browser testing | Validate the authenticated operational interface |

Automated component tests and live deployment smoke tests address different technical risks.

A successful unit test alone does not establish that a cloud deployment operates correctly.

### 10.5 Verified Application Revision

```text
65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1
```

The application's source fingerprint returned by the deployed API is:

```text
738373f0efd7
```

The source fingerprint identifies packaged application files and is not a Git commit hash.

### 10.6 Evidence Integrity

The final deployment evidence includes a SHA-256 manifest to support verification of the archived files.

Windows and Linux line-ending differences were normalized before the final evidence hashes were generated.

The original raw evidence was retained separately.

---

## 11. Responsible Use of Artificial Intelligence

Cline, Gemma 4, and ChatGPT supported implementation, technical analysis, debugging, test preparation, and documentation.

Model-generated suggestions were treated as proposals requiring independent technical validation.

### 11.1 AI-Assisted Engineering

Artificial intelligence supported activities including:

- Architectural analysis.
- Source code review.
- Implementation suggestions.
- Test preparation.
- Error diagnosis.
- Deployment troubleshooting.
- Documentation refinement.
- Interface development.

### 11.2 Independent Verification

An earlier storage implementation proposed SQLite rather than satisfying the intended PostgreSQL architecture.

The discrepancy was identified and corrected, followed by PostgreSQL integration and security verification.

This illustrates the importance of understanding generated code rather than accepting it solely because an LLM produced it.

The engineering approach therefore emphasized:

1. Defining the intended technical requirements.
2. Reviewing model-generated suggestions.
3. Identifying architectural or implementation discrepancies.
4. Correcting unsuitable implementations.
5. Executing independent automated and live tests.
6. Preserving reproducible verification evidence.

### 11.3 AI Authorization Boundary

The implemented application does not use an LLM to grant, revoke, or authorize biometric consent.

The final authorization mechanism is deterministic and independently testable.

A runtime consent-language interpretation adapter remains a possible future research extension. It is not an implemented capability of the final class prototype.

This design avoids introducing probabilistic model behavior into a security-sensitive authorization decision.

### 11.4 AI Acknowledgment

Cline, Gemma 4, and OpenAI ChatGPT were used to support software development, technical troubleshooting, code review, test preparation, and documentation.

The student retains responsibility for understanding the implementation, validating generated suggestions, evaluating the verification results, and accurately reporting the project's capabilities and limitations.

---

## 12. Engineering Challenges and Resolutions

| Challenge | Resolution |
| --- | --- |
| LLM-generated storage architecture mismatch | PostgreSQL implementation and independent validation |
| Local Windows port reuse | Separate dynamically selected verification ports |
| Cloudmesh automated SSH verification stalled | Independent VM inspection and direct SSH validation |
| Docker Buildx unavailable | Successful legacy Docker builder fallback |
| Package mirror availability | Preserved working Docker installation |
| Credential exposure during development | Initial rotation and invalidation verification |
| Windows and Linux line-ending differences | Normalized evidence and explicit LF attributes |

These challenges were documented rather than excluded from the engineering record.

The cause of the stalled automated SSH verification was not conclusively established.

The successful deployment was independently verified through direct SSH connectivity, container health inspection, authenticated application requests, and persistent database behavior.

---

## 13. Limitations and Future Research

The final project is a functioning educational prototype with explicit limitations.

It does not provide:

- Actual biometric recognition or template storage.
- Production identity management.
- Public HTTPS application deployment.
- Cryptographic audit immutability.
- Protection against every privileged administrator.
- Multi-cloud application distribution.
- High availability or automatic failover.
- Verified disaster recovery following VM loss.
- A runtime LLM consent-language interpreter.
- Comprehensive regulatory compliance.

### 13.1 Future Research Directions

Future research could investigate:

- Distributed consent enforcement across cloud services.
- Standards-based consent interoperability.
- Privacy-preserving biometric references.
- Cryptographically verifiable consent records.
- Cryptographic audit integrity.
- Stronger administrator-resistant architectures.
- Managed identity and secrets infrastructure.
- Distributed revocation propagation.
- Backup, recovery, and high-availability mechanisms.
- Human-reviewed LLM-assisted consent-language interpretation.

The class implementation establishes a technical foundation for these research extensions.

---

## 14. Live Technical Walkthrough

The final classroom walkthrough demonstrates:

1. Published MkDocs technical documentation.
2. Implemented architecture and trust boundaries.
3. Deterministic consent and authentication code.
4. PostgreSQL persistence and restricted privileges.
5. The live Jetstream2 application.
6. Consent grant, verification, denial, and revocation.
7. Authorized audit retrieval.
8. Docker deployment and verification evidence.
9. Responsible AI-assisted engineering.

The live browser demonstration uses an SSH tunnel and privately authenticated synthetic identities.

### 14.1 Demonstration Sequence

| Step | Role | Operation | Expected Outcome |
| --- | --- | --- | --- |
| 1 | Subject | Authenticate | Trusted subject identity |
| 2 | Subject | Grant account authentication consent | HTTP 201 — Consent active |
| 3 | Relying client | Verify account authentication | ALLOW |
| 4 | Relying client | Verify advertising | DENY |
| 5 | Subject | Revoke consent | HTTP 200 — Consent revoked |
| 6 | Relying client | Verify account authentication again | DENY |
| 7 | Auditor | Retrieve audit records | HTTP 200 |
| 8 | Auditor | Filter authorization events | Relevant audit evidence displayed |

### 14.2 Classroom Walkthrough Schedule

| Time | Technical Focus |
| --- | --- |
| 00:00–01:00 | Project introduction and research motivation |
| 01:00–03:00 | System architecture and cloud infrastructure |
| 03:00–04:30 | Source code and implementation |
| 04:30–07:30 | Live application demonstration |
| 07:30–09:00 | DevOps and technical validation |
| 09:00–10:00 | Responsible AI use and conclusion |

The ten-minute walkthrough is followed by a five-minute technical question-and-answer session.

---

## 15. Repository Evidence

### 15.1 Tested Source

- [Final tested application revision](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1)
- [Original MVP 4 verified checkpoint](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp4-verified)

### 15.2 Verification Evidence

- [Final automated regression results](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y)
- [Original MVP 4 cloud deployment and security evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4)
- [Final cloud deployment and smoke-test evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

### 15.3 Source Code References

- [Deterministic consent engine](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/consent.py)
- [FastAPI application](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/api.py)
- [PostgreSQL storage implementation](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/postgres_store.py)
- [Database privileges](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/migrations/mvp3/grants.sql)
- [Dockerfile](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/Dockerfile)
- [Docker Compose configuration](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/compose.yaml)
- [Live cloud smoke-test script](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/scripts/smoke-cloud.py)

### 15.4 Course Resources

- [Cloudmesh VM Framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)
- [Cloud Computing Course Resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/)
- [MkDocs Documentation](https://www.mkdocs.org/)

---

## 16. Conclusion

The project demonstrates that biometric consent can be represented as an executable authorization control rather than solely as a documented administrative decision.

The integration of deterministic policy enforcement, authenticated interfaces, transactional PostgreSQL storage, restricted audit privileges, and verified Jetstream2 deployment establishes a working technical foundation for continued Biometric Contracts research.

The implementation applies Cloud Computing, DevOps, and AI-assisted engineering while maintaining clear distinctions between proposed capabilities, verified results, and unresolved security limitations.

Through independent verification, reproducible deployment practices, and explicit security boundaries, the project demonstrates how consent governance can be translated into an operational cloud computing application.

---

## Appendix A. Verified Results and Evidence

This appendix presents the detailed technical verification results supporting the implemented Cloud-Native Biometric
Consent and Audit Platform.

### A.1 Verification Summary

| Verification Category | Result |
| --- | --- |
| Complete automated regression and integration suite | 101 passed |
| Automated regression and integration execution time | 12.10 seconds |
| Live cloud PostgreSQL security checks | 16 passed |
| Final live Jetstream2 application smoke checks | 21 passed |
| Final cloud smoke-test execution time | 5.77 seconds |
| Application restart persistence | Verified |
| PostgreSQL restart persistence | Verified |
| Administrator override rejection | Verified |
| Restricted audit access | Verified |
| Original audit history preservation | Verified |
| Revocation timestamp preservation | Verified |
| Authenticated browser lifecycle | Manually demonstrated |
| Initial credential rotation and invalidation | Verified |

The automated regression suite, database security checks, and live application smoke tests represent distinct
verification procedures.

Their execution times describe the recorded verification procedures and should not be interpreted as production
performance benchmarks.

### A.2 Automated Regression and Integration Results

```text
101 passed in 12.10s
Exit code: 0
```

The automated suite evaluated the consent lifecycle, authentication, authorization, API behavior, storage contracts, transactional consistency, concurrency, and PostgreSQL integration.

[View automated regression and integration evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y)

### A.3 Live PostgreSQL Security Verification

```text
ALL 16 DATABASE SECURITY CHECKS PASSED
Exit code: 0
```

The verification evaluated database privileges, duplicate consent prevention, restricted audit modification,
revocation integrity, unauthorized role assumption, and transaction rollback.

These checks were executed using the restricted PostgreSQL test database role.

[View PostgreSQL security verification evidence](https://github.com/cloudmesh-ai-luc/AnieWall/blob/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4/bioconsent-evidence/cloud-postgres-security.txt)

### A.4 Final Live Cloud Application Smoke Test

```text
Total checks passed: 21
Elapsed seconds: 5.77
ALL LIVE CLOUD APPLICATION SMOKE CHECKS PASSED
Exit code: 0
```

The final cloud verification was executed on December 9, 2026, against the Jetstream2 deployment.

The procedure verified essential application behavior, authorization restrictions, consent revocation,
application restart persistence, and PostgreSQL restart persistence.

[View final cloud smoke-test results](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/smoke-cloud.txt)

### A.5 Verified Deployment Information

| Deployment Component | Recorded Value |
| --- | --- |
| Cloud provider | Jetstream2 |
| Infrastructure platform | OpenStack |
| Application container | bioconsent-app-1 |
| Database container | bioconsent-db-1 |
| Application health | Healthy |
| PostgreSQL health | Healthy |
| Storage backend | PostgreSQL |
| Application source fingerprint | 738373f0efd7 |
| Final evidence commit | 285203a |

The exact application source revision tested on Jetstream2 was:

```text
65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1
```

The application source fingerprint is distinct from the Git commit identifier.

[View deployed application source](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1)

[View final health verification](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/final-health-verification.txt)

### A.6 Credential Rotation Verification

The initial credential rotation procedure verified that
the previous demonstration credentials were rejected
and their replacements authenticated with the appropriate
application roles.

| Credential | Previous Credential | Replacement Credential |
| --- | --- | --- |
| Subject | HTTP 401 | HTTP 200 |
| Relying client | HTTP 401 | HTTP 200 |
| Auditor | HTTP 401 | HTTP 200 |

```text
ALL CREDENTIAL ROTATION CHECKS PASSED
```

These results document the initial rotation only. They do not establish the continued confidentiality of replacement credentials following a subsequent credential-handling incident.

[View initial credential rotation verification](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/token-rotation-verification.txt)

### A.7 Evidence Archive

The final deployment evidence is maintained in:

```text
assignments/reports/evidence/2026-12-09-biometric-final/
```

The archive contains application build evidence, deployment verification, cloud smoke-test results,
service health information, credential rotation verification, and a SHA-256 integrity manifest.

[View complete final deployment evidence archive](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

---
**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago  
December 2026
