# Cloud-Native Biometric Consent and Audit Platform

## Biometric Contracts

**Student:** Stephanie Wallace  
**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Instructor:** Professor Gregor von Laszewski  
**Institution:** Loyola University Chicago  
**GitHub ID:** AnieWall  
**Date:** December 9, 2026  
**Status:** Implemented, deployed, and technically verified

[GitHub Repository](https://github.com/cloudmesh-ai-luc/AnieWall)

---

## Abstract

The Cloud-Native Biometric Consent and Audit Platform investigates how biometric consent can be transformed from a documented administrative requirement into an enforceable and auditable technical authorization control.

The implemented prototype integrates an authenticated FastAPI application, a deterministic Python consent engine, a role-based browser interface, and transactional PostgreSQL storage. The application and database operate as separate Docker containers on a Jetstream2 OpenStack virtual machine provisioned using the Cloudmesh infrastructure-management framework.

The system supports purpose-specific consent creation, authorization verification, revocation, and restricted audit retrieval. Security controls include role-based authorization, least-privilege database access, transactional consistency, protected audit records, and restricted network exposure.

Technical validation produced 101 successful automated regression and integration tests, 16 successful live cloud database security checks, and 21 successful live cloud application smoke checks. Consent state, revocation timestamps, and audit history were preserved across application and database container restarts.

Artificial intelligence supported software engineering, debugging, testing, and documentation, with independent verification of model-generated suggestions. The runtime authorization mechanism remains deterministic and does not depend on LLM inference.

The prototype operates exclusively on synthetic identifiers and simulated biometric-processing requests, establishing a technical foundation for further research into secure, auditable, and distributed biometric consent governance.

**Keywords:** Biometric consent, Cloud Computing, DevOps, Jetstream2, OpenStack, Cloudmesh, PostgreSQL, FastAPI, Docker, auditability, AI-assisted software engineering.

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement and Research Motivation](#2-problem-statement-and-research-motivation)
3. [Implemented System Architecture](#3-implemented-system-architecture)
4. [Application Design and Consent Lifecycle](#4-application-design-and-consent-lifecycle)
5. [Source Code Architecture](#5-source-code-architecture)
6. [Persistent Data Architecture](#6-persistent-data-architecture)
7. [Cloud Computing Implementation](#7-cloud-computing-implementation)
8. [Security Architecture and Administrator Misuse](#8-security-architecture-and-administrator-misuse)
9. [DevOps and Reproducibility](#9-devops-and-reproducibility)
10. [Testing and Technical Validation](#10-testing-and-technical-validation)
11. [Responsible Use of Artificial Intelligence](#11-responsible-use-of-artificial-intelligence)
12. [Engineering Challenges and Resolutions](#12-engineering-challenges-and-resolutions)
13. [Limitations and Future Research](#13-limitations-and-future-research)
14. [Live Technical Walkthrough](#14-live-technical-walkthrough)
15. [Repository Evidence](#15-repository-evidence)
16. [Conclusion](#16-conclusion)

### Appendices

- [Appendix A. Verified Results and Evidence](#appendix-a-verified-results-and-evidence)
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

### 2.1 Problem Statement

Biometric technologies increasingly rely on sensitive physiological and behavioral characteristics to identify and authenticate individuals.

Although consent may be obtained before biometric information is collected or processed, recording consent does not necessarily guarantee that subsequent processing respects its limitations.

The project addresses several technical questions:

- How can a system determine whether consent remains valid?
- How can processing be restricted to the exact purpose authorized?
- What happens when a subject withdraws consent?
- How can unauthorized applications and administrators be prevented from overriding consent?
- How can authorization decisions be reconstructed during an audit?
- How can consent state remain consistent across application and database restarts?

These questions are particularly important because compromised biometric characteristics cannot readily be replaced in the same manner as passwords.

### 2.2 Research Question

> How can we design biometric systems in which consent is not merely documented, but translated into enforceable technical controls that remain auditable throughout the data lifecycle?

The prototype demonstrates how an application can evaluate whether a synthetic subject has authorized a particular processing purpose and whether that authorization remains valid at the time of verification.

### 2.3 Research Foundation

The project builds upon the ongoing Biometric Contracts research, which investigates consent governance, privacy requirements, technical enforceability, and biometric-system accountability.

Relevant regulatory and technical foundations include:

- General Data Protection Regulation (GDPR).
- Illinois Biometric Information Privacy Act (BIPA).
- Ghana Data Protection Act, 2012 (Act 843).
- ISO/IEC 27560 — Consent record information structure.
- ISO/IEC 24745 — Biometric information protection.
- ISO/IEC 23894 — Artificial intelligence risk management.

These frameworks inform the system design. The educational prototype does not claim regulatory certification or comprehensive legal compliance.

### 2.4 Project Objectives

| Objective | Technical Implementation | Status |
| --- | --- | --- |
| Consent creation | Authenticated, purpose-specific consent grants | Implemented |
| Consent verification | Deterministic ALLOW or DENY decisions | Implemented |
| Consent revocation | Current-state authorization checks | Implemented |
| Access control | Trusted identity and role mapping | Implemented |
| Auditability | Structured, persistent audit events | Implemented |
| Persistent storage | Transactional PostgreSQL database | Implemented |
| Cloud deployment | Jetstream2 OpenStack virtual machine | Implemented |
| DevOps reproducibility | Scripts, tests, container configuration, and documentation | Implemented |
| AI-assisted engineering | LLM-supported development and independent verification | Implemented |
| Runtime consent-language interpretation | Advisory LLM adapter | Deferred to future research |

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

### 3.3 Architectural Design Principles

The implementation follows these principles:

- Separation of concerns.
- Deterministic authorization.
- Least-privilege access.
- Transactional consistency.
- Restricted audit modification.
- Externalized configuration.
- Minimal network exposure.
- Reproducible deployment.
- Independent verification of AI-generated suggestions.
- Synthetic data minimization.

### 3.4 Cloud-Native Design Characteristics

The project applies cloud-native engineering principles through modular application components, containerized deployment, externalized configuration, persistent storage, health checks, and repeatable cloud provisioning.

The implementation establishes a foundation for future distribution across multiple infrastructure environments.

However, the verified deployment currently operates on a single Jetstream2 virtual machine and does not claim distributed execution, automatic scaling, or high availability.

---

## 4. Application Design and Consent Lifecycle

The application separates authenticated identities from user-supplied processing requests.

### 4.1 System Roles

| Role | Authorized Operations | Restrictions |
| --- | --- | --- |
| Subject | Grant, inspect, and revoke own consent | Cannot modify another subject's consent |
| Relying client | Verify permission for registered purposes | Cannot grant or revoke consent |
| Auditor | Retrieve authorized audit records | Cannot modify consent or audit records through the API |
| Application administrator | No consent override or audit-reading privileges | Cannot bypass subject authorization through application endpoints |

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

### 4.3 Consent Enforcement Flow

```text
Authenticated Relying Client
              |
              v
     Verification Request
              |
              v
    Client Purpose Authorized?
        |             |
       No            Yes
        |             |
       DENY           v
              Retrieve Consent
                   Record
                |       |
              Missing  Exists
                |       |
               DENY     v
                  Consent Active?
                    |       |
                   No      Yes
                    |       |
                   DENY    ALLOW

Relevant authorization decisions generate audit events.
```

### 4.4 Demonstrated Authorization Decisions

| Scenario | Decision | Reason |
| --- | --- | --- |
| Active account authentication consent | ALLOW | `active-purpose-matched` |
| Client requests advertising | DENY | `client-purpose-not-permitted` |
| Previously authorized purpose after revocation | DENY | `revoked` |
| Duplicate active consent creation | Rejected | Consent conflict |
| Unauthorized administrator override | Rejected | Role restriction |
| Unauthenticated request | Rejected | HTTP 401 |

Consent verification is not biometric recognition. It determines permission for a simulated processing operation before that operation is performed.

An external relying application must actually respect the returned decision for enforcement to be effective.

### 4.5 Operational Browser Interface

The final interface provides separate operational workspaces for:

- Session authentication.
- Consent granting.
- Consent verification.
- Consent revocation.
- Audit retrieval.

The available operations depend on the authenticated role.

The interface also displays structured authorization results, consent identifiers, timestamps, audit outcomes, and deployment information.

The browser interface does not independently determine authorization. All security-sensitive decisions are enforced by the application API and consent engine.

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
| `src/biometric_consent/demo.py` | Executable synthetic-data demonstration |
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

### 5.2 Deterministic Consent Engine

The consent engine represents the central business logic of the application.

Its responsibilities include:

- Validating consent purposes.
- Enforcing subject ownership.
- Rejecting unauthorized actors.
- Preventing duplicate active consent.
- Evaluating relying-client purpose permissions.
- Retrieving the current consent state.
- Enforcing revocation.
- Generating structured audit events.

The engine is separated from the HTTP interface so that its behavior can be tested independently.

### 5.3 Storage Abstraction

The application defines a storage contract that separates consent-management logic from the underlying persistence mechanism.

Two implementations are provided:

| Storage Implementation | Purpose |
| --- | --- |
| In-memory storage | Lightweight local development and isolated testing |
| PostgreSQL storage | Persistent application operation and database-backed integration testing |

This separation allows the consent engine to retain consistent business rules while supporting different storage implementations.

### 5.4 Repository Structure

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

Consent records contain structured information necessary to evaluate the authorization state.

| Data Element | Purpose |
| --- | --- |
| Consent identifier | Unique reference to a consent record |
| Subject identifier | Synthetic identity associated with consent |
| Processing purpose | Specific authorized operation |
| Creation timestamp | Time at which consent was recorded |
| Revocation timestamp | Time at which consent was withdrawn |

### 6.3 Audit Records

Audit records provide evidence of consent-related operations and authorization decisions.

They contain structured information concerning:

- Audit sequence.
- Event timestamp.
- Action.
- Actor identifier.
- Actor role.
- Subject identifier.
- Processing purpose.
- Consent identifier.
- Outcome.
- Decision reason.

The audit mechanism supports reconstruction of the consent lifecycle without storing actual biometric samples.

### 6.4 Database Role Separation

| Database Role | Responsibility |
| --- | --- |
| Database owner | Schema ownership and privileged maintenance |
| `bioconsent_app` | Restricted application database operations |
| `bioconsent_test_app` | Restricted operations within the separate test database |

The application does not connect using the PostgreSQL superuser account.

The restricted application role is permitted to perform only the database operations required for the consent lifecycle.

### 6.5 Persistence Boundary

The PostgreSQL database uses a named Docker volume.

The live cloud verification confirmed that consent state, revocation timestamps, and audit history survived application and database container restarts.

Recovery following complete VM or storage loss has not been demonstrated.

### 6.6 Revocation and Retention

Consent revocation prevents subsequent authorization under the withdrawn consent record.

The system retains limited consent and audit metadata to support accountability and reconstruction of prior authorization decisions.

Revocation enforcement must be distinguished from deletion of biometric information.

The prototype does not store actual biometric information or implement a complete regulatory retention and deletion policy.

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
| Virtual CPUs | 2 |
| Allocated memory | 6 GB |
| Application runtime | Python 3.15.2 |
| Database | PostgreSQL 17 |
| Database driver | Psycopg 3.3.10 |
| Container orchestration | Docker Compose |
| Application access | SSH local port forwarding |

### 7.2 Cloudmesh Infrastructure Management

Cloudmesh provided the infrastructure-management layer.

The project used its Jetstream provider to provision the cloud virtual machine, assign network access, and inspect infrastructure state.

The cloud deployment demonstrates practical application of the VM lifecycle and provider-management concepts introduced throughout the course.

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

### 7.4 Container Services

| Service | Function | Network Exposure |
| --- | --- | --- |
| Application | FastAPI, consent engine, and browser interface | VM loopback port 8000 |
| Database | PostgreSQL consent and audit persistence | Internal Docker network |

The PostgreSQL service is not published to an external host port.

### 7.5 SSH Tunneling

The browser connects to the deployed application through SSH local port forwarding.

```text
Local Browser
127.0.0.1:18000
        |
        v
Encrypted SSH Connection
        |
        v
Remote VM Loopback
127.0.0.1:8000
        |
        v
Application Container
        |
        v
Internal PostgreSQL Service
```

This configuration avoids directly exposing the demonstration application to the public internet.

### 7.6 Deployment Scope

The original proposal considered Chameleon, Azure, and multi-cloud deployment.

Following the instructor's guidance to prioritize a working application on at least one non-local cloud, the final implementation focused on a verified Jetstream2 deployment.

Azure and Chameleon are not part of the final application deployment.

The separate Cloudmesh provider assignments remain distinct from this individual class project.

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

An important architectural concern raised by Professor Gregor was whether an administrator could exploit privileged access to override consent or obtain sensitive biometric information.

The implementation addresses this concern through separation of application authorization and infrastructure administration.

An application administrator cannot override consent or retrieve restricted audit records through the API.

The application database role is also restricted from unauthorized consent modification and audit deletion.

However, a fully privileged VM administrator or PostgreSQL superuser remains outside this application security boundary.

The audit architecture is privilege-protected, not cryptographically immutable against all infrastructure administrators.

Stronger protection would require additional mechanisms such as independent key management, externally protected audit storage, infrastructure isolation, and stronger privileged-access governance.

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
| Application restart | Persistent PostgreSQL storage | No automatic failover |
| Complete infrastructure loss | Persistent storage within the deployment | Disaster recovery not verified |

### 8.5 Credential Management

Demonstration credentials are supplied through environment configuration outside source control.

Following an accidental credential disclosure during development, three demonstration tokens were rotated and the application container recreated.

The initial rotation was verified by confirming that the old tokens returned HTTP 401 and their replacements authenticated with the correct roles.

A subsequent disclosure in development conversation was identified, and further rotation was deferred.

These demonstration credentials must not be reused for production purposes and should be invalidated or rotated before any broader access is permitted.

Credentials, private SSH keys, and sensitive configuration values are excluded from published verification evidence.

### 8.6 Cloud Shared Responsibility

The project incorporates the cloud shared-responsibility principles introduced in the Computer Security and Cloud Computing courses.

| Responsibility | Infrastructure Provider | Application Developer |
| --- | --- | --- |
| Physical infrastructure | Primary responsibility | No direct control |
| Virtualization infrastructure | Primary responsibility | Consumer of infrastructure |
| Guest operating system | Provides infrastructure capabilities | Configuration and maintenance |
| Application security | Not responsible for custom application logic | Primary responsibility |
| Authentication | Infrastructure identity capabilities | Application identity enforcement |
| Consent authorization | Not responsible | Primary responsibility |
| Database security | Provides underlying computing resources | Database privileges and configuration |
| Network exposure | Provides networking mechanisms | Configures application access restrictions |
| Audit protection | Provides infrastructure capabilities | Implements and protects application audit records |
| Secrets management | Provides possible supporting mechanisms | Responsible for application credentials |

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

### 9.1 Engineering Workflow

```text
Technical Requirements
          |
          v
Implementation and AI-Assisted Review
          |
          v
Automated Unit and Integration Tests
          |
          v
Database Security Verification
          |
          v
Git Commit and Verified Checkpoint
          |
          v
Docker Image Build
          |
          v
Jetstream2 Deployment
          |
          v
Live Application Smoke Test
          |
          v
Evidence Collection and Documentation
```

### 9.2 Reproducible Development Commands

```bash
python -m pip install -e ".[dev,docs]"
```

```bash
python -m pytest -q
```

```bash
python -m pip check
```

```bash
python -m mkdocs build --strict
```

The full PostgreSQL integration suite requires the separately configured test database and restricted test role.

### 9.3 Deployment and Health Inspection

Inspect running services:

```bash
sudo docker compose ps
```

Verify application liveness:

```bash
curl --fail --silent http://127.0.0.1:8000/health
```

Inspect the storage backend and source fingerprint:

```bash
curl --fail --silent http://127.0.0.1:8000/system/info
```

The repository includes deployment configuration, database initialization scripts, and verification procedures.

The full deployment requires cloud access, SSH configuration, Docker, and privately generated environment credentials.

### 9.4 Implementation Milestones

| Milestone | Implementation | Status |
| --- | --- | --- |
| MVP 1 | Deterministic consent lifecycle engine | Completed |
| MVP 2 | Authenticated FastAPI application | Completed |
| MVP 3 | PostgreSQL persistence and protected audit storage | Completed |
| MVP 4 | Containerized Jetstream2 deployment | Completed |
| Final enhancement | Role-based operational interface and cloud revalidation | Completed |
| Runtime LLM adapter | Consent-language interpretation | Deferred to future research |
| Final delivery | Technical documentation and classroom walkthrough | In progress |

### 9.5 Version Control and Recovery Checkpoints

Git feature branches and verification tags were used to preserve independently tested implementation milestones.

The original verified MVP 4 checkpoint remains available through the `mvp4-verified` tag.

The final interface implementation was subsequently tested locally and redeployed to Jetstream2.

Evidence was archived separately from the tested application source so that documentation updates do not alter the identity of the verified application revision.

### 9.6 Documentation Publishing

MkDocs provides the project's technical documentation and serves as the primary medium for the final classroom walkthrough.

The documentation is maintained alongside the application source code.

The GitHub Actions publishing workflow is configured to deploy MkDocs documentation when changes are pushed to the main branch.

Final publication must be verified following integration of the completed documentation.

---

## 10. Testing and Technical Validation

Three principal verification categories were used.

### 10.1 Automated Regression and Integration Testing

The final local suite completed with:

```text
101 passed in 12.10s
Exit code: 0
```

The suite includes:

- Consent lifecycle behavior.
- Authentication and authorization.
- API input validation.
- Storage contracts.
- Concurrent consent operations.
- Idempotent revocation.
- Transaction rollback.
- PostgreSQL integration.
- Interface-related API behavior.

### 10.2 Live Cloud Database Security Verification

Sixteen checks passed against the PostgreSQL deployment using the restricted test database role.

These included:

1. Restricted PostgreSQL connection.
2. Consent insertion with generated identity.
3. Audit insertion with generated sequence.
4. Duplicate active consent rejection.
5. Unauthorized subject identity modification rejection.
6. Consent deletion restriction.
7. Consent truncation restriction.
8. Audit modification restriction.
9. Audit deletion restriction.
10. Audit truncation restriction.
11. Authorized database revocation.
12. Unauthorized reactivation rejection.
13. Revocation timestamp modification rejection.
14. Database owner role assumption rejection.
15. Unauthorized schema creation rejection.
16. Synthetic test-record rollback.

```text
ALL 16 DATABASE SECURITY CHECKS PASSED
Exit code: 0
```

These results demonstrate the restrictions enforced against the tested database role. They do not establish protection against PostgreSQL superusers.

### 10.3 Live Cloud Application Smoke Testing

The final cloud smoke test was executed on December 9, 2026, against the deployed Jetstream2 application.

All 21 checks passed in 5.77 seconds with exit code 0.

| No. | Verified Cloud Operation | Result |
| --- | --- | --- |
| 1 | Restricted development database connection | PASS |
| 2 | Live cloud application health | PASS |
| 3 | Homepage and stylesheet availability | PASS |
| 4 | Unauthenticated grant rejection | PASS |
| 5 | Default or previously revoked consent denial | PASS |
| 6 | Authenticated consent grant | PASS |
| 7 | Authorized processing | PASS |
| 8 | Unauthorized processing purpose denial | PASS |
| 9 | Duplicate active consent rejection | PASS |
| 10 | Administrator override rejection | PASS |
| 11 | Administrator audit-access rejection | PASS |
| 12 | Consent preservation after denied administrator action | PASS |
| 13 | Application container restart | PASS |
| 14 | Active consent persistence after application restart | PASS |
| 15 | Authorized revocation | PASS |
| 16 | Revoked consent denial | PASS |
| 17 | Required consent and denial audit events | PASS |
| 18 | PostgreSQL process and container restart | PASS |
| 19 | Revocation persistence after database restart | PASS |
| 20 | Original audit history persistence | PASS |
| 21 | Original revocation timestamp preservation | PASS |

```text
Total checks passed: 21
Elapsed seconds: 5.77
ALL LIVE CLOUD APPLICATION SMOKE CHECKS PASSED
Exit code: 0
```

The recorded execution time describes the smoke verification procedure. It is not a production performance benchmark or load-testing result.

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

The live smoke test therefore complements the automated regression suite by validating actual application behavior on Jetstream2.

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

The evidence archive can be verified using:

```bash
sha256sum -c SHA256SUMS
```

These hashes establish consistency with the archived evidence files. They do not independently prove the authenticity of the original test execution.

### 10.7 Browser-Based Validation

The final interface was manually exercised against both the local development environment and the Jetstream2 PostgreSQL-backed deployment.

The demonstrated lifecycle included:

- Subject authentication.
- Consent granting.
- Authorized processing verification.
- Unauthorized purpose denial.
- Consent revocation.
- Post-revocation verification.
- Audit retrieval.

The cloud browser demonstration used the same deterministic application and persistent database validated by the automated cloud smoke test.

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

Cline was used within the VS Code development environment to support analysis and implementation.

### 11.2 Independent Verification

An earlier LLM-assisted storage implementation proposed SQLite rather than satisfying the intended PostgreSQL architecture.

The discrepancy was identified and corrected, followed by PostgreSQL integration and security verification.

This illustrates the importance of understanding generated code rather than accepting it solely because an LLM produced it.

The engineering approach therefore emphasized:

1. Defining the intended technical requirements.
2. Reviewing model-generated suggestions.
3. Identifying architectural or implementation discrepancies.
4. Correcting unsuitable implementations.
5. Executing independent automated and live tests.
6. Preserving reproducible verification evidence.

### 11.3 AI-Assisted Development Boundary

```text
Student Defines Requirements
              |
              v
LLM-Assisted Analysis and Suggestions
              |
              v
Student Review and Technical Correction
              |
              v
Independent Tests and Security Verification
              |
              v
Verified Application Implementation
```

The LLM supports the engineering process, but its suggestions must satisfy the project's technical requirements and independent verification procedures.

### 11.4 AI Authorization Boundary

The implemented application does not use an LLM to grant, revoke, or authorize biometric consent.

The final authorization mechanism is deterministic and independently testable.

A runtime consent-language interpretation adapter remains a possible future research extension. It is not an implemented capability of the final class prototype.

This design avoids introducing probabilistic model behavior into a security-sensitive authorization decision.

### 11.5 Future LLM Integration

Future research could investigate advisory LLM capabilities for:

- Identifying possible consent purposes from natural-language statements.
- Detecting ambiguous consent descriptions.
- Suggesting structured purpose mappings.
- Explaining authorization outcomes in understandable language.

Such capabilities would require structured output validation, human review, failure-mode testing, and predictable mock-service verification.

The deterministic consent engine would remain responsible for final authorization.

### 11.6 AI Acknowledgment

Cline, Gemma 4, and OpenAI ChatGPT were used to support software development, technical troubleshooting, code review, test preparation, and documentation.

The student retains responsibility for understanding the implementation, validating generated suggestions, evaluating the verification results, and accurately reporting the project's capabilities and limitations.

---

## 12. Engineering Challenges and Resolutions

The development process encountered several technical challenges that required independent investigation and corrective action.

| Challenge | Resolution |
| --- | --- |
| LLM-generated storage architecture mismatch | PostgreSQL implementation and independent validation |
| Local Windows port reuse | Separate dynamically selected verification ports |
| Cloudmesh automated SSH verification stalled | Independent VM inspection and direct SSH validation |
| Docker Buildx unavailable | Successful legacy Docker builder fallback |
| Package mirror availability | Preserved working Docker installation |
| Credential exposure during development | Initial rotation and invalidation verification |
| Windows and Linux line-ending differences | Normalized evidence and explicit LF attributes |
| Potential duplicate active consent | PostgreSQL constraint and concurrency tests |
| Audit failure during consent operations | Transactional rollback verification |

### 12.1 Cloudmesh SSH Verification

Cloudmesh successfully provisioned the Jetstream2 virtual machine and assigned network access.

However, the automated SSH verification process stalled.

The VM state and connectivity were independently verified through infrastructure inspection and direct SSH access.

The precise cause of the automated verification stall was not conclusively established.

### 12.2 Docker Buildx Availability

The initial Docker image build encountered a missing Buildx component.

Attempts to retrieve the additional component were affected by package mirror availability.

The application image was successfully built using Docker's legacy builder.

The resulting containerized deployment was subsequently validated through application health checks, database security verification, and live cloud smoke testing.

The fallback resolved the immediate deployment requirement but does not remove the need for a supported modern build environment in future deployments.

### 12.3 Engineering Lessons

The development process reinforced several course concepts:

- Successful code generation is not equivalent to correct implementation.
- A running virtual machine does not automatically establish application availability.
- Successful unit tests do not replace live cloud smoke testing.
- Container restart persistence is different from disaster recovery.
- Application authorization does not eliminate infrastructure administrator privileges.
- Reproducibility requires accurate documentation and evidence of the actual executed procedures.

---

## 13. Limitations and Future Research

The final project is a functioning educational prototype with explicit limitations.

It does not provide:

- Actual biometric recognition or template storage.
- Production identity management.
- Public HTTPS application deployment.
- Comprehensive encryption-at-rest verification.
- Cryptographic audit immutability.
- Protection against every privileged administrator.
- Multi-cloud application distribution.
- High availability or automatic failover.
- Verified disaster recovery following VM loss.
- Production-scale performance and load testing.
- A runtime LLM consent-language interpreter.
- Comprehensive regulatory compliance.

### 13.1 Distributed Consent Enforcement

The broader Biometric Contracts research investigates how consent enforcement can extend across different stages of the biometric data lifecycle.

Future architecture could distribute consent-management, authorization, processing, and audit responsibilities across multiple services and infrastructure environments.

The current implementation establishes the core consent and persistence mechanisms necessary for investigating these distributed relationships.

It does not yet implement distributed revocation propagation or cross-cloud authorization consistency.

### 13.2 Future Research Directions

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

The final classroom walkthrough demonstrates the technical architecture and implemented application in accordance with the instructor's final assignment requirements.

The presentation uses published MkDocs documentation, GitHub source code, and the live Jetstream2 application rather than a separate slide presentation.

### 14.1 Demonstration Components

The walkthrough includes:

1. Project purpose and research motivation.
2. Implemented architecture and trust boundaries.
3. Deterministic consent and authentication code.
4. PostgreSQL persistence and restricted privileges.
5. Cloudmesh and Jetstream2 infrastructure.
6. The live containerized application.
7. Consent grant, verification, denial, and revocation.
8. Authorized audit retrieval.
9. Docker deployment and verification evidence.
10. Responsible AI-assisted engineering.

### 14.2 Demonstration Sequence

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

The live browser demonstration uses an SSH tunnel and privately authenticated synthetic identities.

### 14.3 Source Code Walkthrough

| File | Technical Focus |
| --- | --- |
| `consent.py` | Deterministic consent authorization |
| `api.py` | Authentication, roles, and HTTP endpoints |
| `postgres_store.py` | Transactional storage and concurrency |
| `storage.py` | Storage abstraction |
| `migrations/mvp3/grants.sql` | Least-privilege database access |
| `compose.yaml` | Container services, networking, and persistence |
| `scripts/smoke-cloud.py` | Live deployment verification |

### 14.4 Classroom Walkthrough Schedule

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
- [Final deployment evidence commit](https://github.com/cloudmesh-ai-luc/AnieWall/commit/285203a)

### 15.2 Verification Evidence

- [Final automated regression results](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y)
- [Original MVP 4 cloud deployment and security evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4)
- [Final cloud deployment and smoke-test evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

### 15.3 Source Code References

- [Deterministic consent engine](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/consent.py)
- [FastAPI application](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/api.py)
- [Storage contract](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/storage.py)
- [PostgreSQL storage implementation](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/postgres_store.py)
- [Database privileges](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/migrations/mvp3/grants.sql)
- [Browser interface](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20/src/biometric_consent/web)
- [Dockerfile](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/Dockerfile)
- [Docker Compose configuration](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/compose.yaml)
- [Jetstream2 provisioning script](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/scripts/provision-jetstream.sh)
- [Live cloud smoke-test script](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/scripts/smoke-cloud.py)
- [Automated tests](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20/tests)

### 15.4 Course and Technical Resources

- [Cloudmesh VM Framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)
- [Cloud Computing Course Resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/)
- [Jetstream2 Documentation](https://docs.jetstream-cloud.org/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [MkDocs Documentation](https://www.mkdocs.org/)

### 15.5 Relationship to Classroom Guidance

The implementation incorporates the instructor's guidance to:

- Prioritize a working executable application.
- Deploy the application on at least one non-local cloud.
- Explain technical architecture and source code.
- Address administrative misuse and security boundaries.
- Use LLMs responsibly.
- Independently verify generated code.
- Preserve reproducible technical evidence.
- Publish project documentation through MkDocs.

The separate Cloudmesh provider-development and smoke-testing assignments complement the individual project but are not substituted for its application-specific verification.

---

## 16. Conclusion

The Cloud-Native Biometric Consent and Audit Platform demonstrates that biometric consent can be represented as an executable authorization control rather than solely as a documented administrative decision.

The integration of deterministic policy enforcement, authenticated interfaces, transactional PostgreSQL storage, restricted audit privileges, and verified Jetstream2 deployment establishes a working technical foundation for continued Biometric Contracts research.

The project applies Cloud Computing through remote infrastructure provisioning and containerized application deployment.

It applies DevOps through modular implementation, version control, automated testing, database security verification, reproducible deployment, live smoke testing, and technical documentation.

It applies Artificial Intelligence through assisted software engineering while preserving independent technical validation and excluding probabilistic model behavior from security-sensitive authorization decisions.

The final implementation achieved 101 successful automated regression and integration tests, 16 successful live cloud database security checks, and 21 successful live cloud application smoke checks.

Through explicit security boundaries, reproducible engineering practices, and transparent reporting of limitations, the project demonstrates how consent governance can be translated into an operational cloud computing application.

The implementation also establishes a foundation for future research into distributed consent enforcement, privacy-preserving biometric architectures, and stronger administrative accountability.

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
