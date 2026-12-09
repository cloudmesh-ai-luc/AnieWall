# Stephanie Wallace — Cloud Computing, DevOps, and AI

## Biometric Contracts

### Cloud-Native Biometric Consent and Audit Platform

**Student:** Stephanie Wallace  
**GitHub ID:** AnieWall  
**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Instructor:** Professor Gregor von Laszewski  
**Institution:** Loyola University Chicago  
**Last Updated:** December 9, 2026  
**Project Status:** Implemented, deployed, and technically verified

[Course Repository](https://github.com/cloudmesh-ai-luc/AnieWall) |
[Course Resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/) |
[Cloudmesh Framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)

---

## 1. Overview

This repository contains individual course assignments,
shared Cloudmesh framework contributions, infrastructure
verification evidence, and the Cloud-Native Biometric
Consent and Audit Platform.

The individual project investigates how biometric consent
can be transformed from a documented administrative
requirement into an enforceable and auditable technical
authorization control.

The implemented platform combines:

- An authenticated FastAPI application.
- A deterministic Python consent engine.
- A role-based browser interface.
- Transactional PostgreSQL storage.
- Restricted database and audit privileges.
- Docker-based application packaging.
- Jetstream2 OpenStack cloud infrastructure.
- Cloudmesh infrastructure provisioning.
- Automated software and live cloud verification.

Artificial intelligence supported software engineering,
debugging, testing, and documentation.

The runtime authorization mechanism does not depend on
LLM inference.

The prototype uses synthetic identifiers and simulated
biometric-processing requests. No actual biometric
samples or templates are stored.

---

## 2. Project Documentation

The official academic and technical project report is:

**[Cloud-Native Biometric Consent and Audit Platform — Project Report](project/project.md)**

Supporting documentation:

| Document | Purpose |
| --- | --- |
| [Project Report — MkDocs](docs/project/project.md) | Expanded academic and technical documentation |
| [System Architecture](docs/architecture.md) | Implemented architecture, components, and technical diagrams |
| [Security and Privacy](docs/security.md) | Security controls, threat model, and administrator misuse |
| [Cloud Deployment](docs/cloud-deployment.md) | Jetstream2 provisioning and application deployment |
| [DevOps and Reproducibility](docs/devops.md) | Engineering workflow and verification procedures |
| [Cloud Security and Shared Responsibility](docs/cloud-security-shared-responsibility.md) | Application of cloud security principles |
| [Shared Cloudmesh Contributions](docs/contributions.md) | Collaborative framework development |
| [Project Scope and Instructor Feedback](project/2026-11-18-scope-and-feedback.md) | Original scope decisions and instructor guidance |
| [Weekly Assignment Status](assignments/STATUS.md) | Consolidated coursework and development status |

Detailed numerical verification results and supporting
artifacts are provided in Appendix A of the project report.

---

## 3. Implemented Architecture

```text
Local Browser
      |
Encrypted SSH Tunnel
      |
Jetstream2 OpenStack VM
      |
Docker Compose
      |
FastAPI Application Container
      |
Authentication and Role Enforcement
      |
Deterministic Consent Engine
      |
Transactional Storage Interface
      |
Restricted PostgreSQL Connection
      |
PostgreSQL Container
      |
Consent Records and Audit Events
      |
Persistent Docker Volume
```

The application and PostgreSQL database operate as separate
containers on one Jetstream2 virtual machine.

The application is accessed through SSH local port forwarding.

PostgreSQL is not published to an external host port.

The deployed system is a functioning single-cloud prototype,
not a distributed multi-cloud or highly available production
architecture.

---

## 4. Application of Course Concepts

| Course Area | Implementation |
| --- | --- |
| Cloud Computing | Jetstream2, OpenStack, Cloudmesh, virtual machines, and remote infrastructure |
| DevOps | Git, GitHub, Python environments, Docker, Docker Compose, testing, and reproducibility |
| Artificial Intelligence | Cline, Gemma 4, and ChatGPT-assisted software engineering |
| Cloud Security | Authentication, authorization, least privilege, network restrictions, and audit protection |

The final application deployment is distinct from the
Cloudmesh VM-provider development assignments.

The individual project operates on Jetstream2.

Multipass, Chameleon, and Azure are not components of the
final biometric application deployment.

---

## 5. Repository Structure

```text
AnieWall/
|
|-- assignments/
|   |-- README.md
|   |-- STATUS.md
|   |-- week1/ ... week7/
|   |-- reports/
|       |-- evidence/
|
|-- benchmarks/
|
|-- docs/
|   |-- index.md
|   |-- architecture.md
|   |-- security.md
|   |-- cloud-deployment.md
|   |-- cloud-security-shared-responsibility.md
|   |-- devops.md
|   |-- contributions.md
|   |-- project/
|       |-- project.md
|
|-- project/
|   |-- project.md
|   |-- 2026-11-18-scope-and-feedback.md
|   |-- presentation/
|
|-- src/
|   |-- biometric_consent/
|
|-- tests/
|-- scripts/
|-- migrations/
|   |-- mvp3/
|
|-- deploy/
|   |-- postgres/
|
|-- .github/
|   |-- workflows/
|
|-- .env.example
|-- .gitignore
|-- .gitattributes
|-- Dockerfile
|-- compose.yaml
|-- Makefile
|-- mkdocs.yml
|-- pyproject.toml
|-- README.md
```

---

## 6. Getting Started

### 6.1 Prerequisites

For local application development:

- Git.
- Python 3.15.2, matching the verified environment.
- Python virtual environment support.
- Git Bash or a compatible shell.

For containerized deployment:

- An authorized Linux environment.
- Docker Engine.
- Docker Compose.
- Sufficient computing and storage resources.

For Jetstream2 deployment:

- Authorized Jetstream2 cloud access.
- Configured Cloudmesh environment.
- Registered SSH key.
- Appropriate cloud networking configuration.

### 6.2 Clone the Repository

```bash
git clone https://github.com/cloudmesh-ai-luc/AnieWall.git

cd AnieWall
```

To reproduce the exact application source tested on
Jetstream2, use a separate clean checkout of:

```bash
git checkout 65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1
```

Do not switch an active development repository to this
historical revision if it contains uncommitted changes.

The final tested revision is available at:

[Verified Application Source](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1)

### 6.3 Create a Python Virtual Environment

```bash
python -m venv .venv
```

Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Linux:

```bash
source .venv/bin/activate
```

### 6.4 Install Dependencies

```bash
python -m pip install -e ".[dev,docs]"
```

Verify dependency consistency:

```bash
python -m pip check
```

Application dependencies are defined in `pyproject.toml`.

The verified environment used Python 3.15.2 and
Psycopg 3.3.10.

Some dependencies are specified using version ranges.
Consequently, a future installation may resolve different
compatible dependency versions.

---

## 7. Local Application Execution

### 7.1 Command-Line Consent Demonstration

The deterministic consent engine can be demonstrated
without provisioning cloud infrastructure:

```bash
python -m biometric_consent.demo
```

This provides a lightweight demonstration of consent
authorization and revocation using synthetic identifiers.

### 7.2 Authenticated Local API

The application can also run locally using the in-memory
storage implementation.

Generate distinct temporary demonstration credentials
without displaying them:

```bash
set +x

export BIOCONSENT_STORAGE=memory

export BIOCONSENT_SUBJECT_TOKEN="$(python -c 'import secrets; print(secrets.token_hex(32))')"

export BIOCONSENT_CLIENT_TOKEN="$(python -c 'import secrets; print(secrets.token_hex(32))')"

export BIOCONSENT_AUDITOR_TOKEN="$(python -c 'import secrets; print(secrets.token_hex(32))')"

export BIOCONSENT_ADMIN_TOKEN="$(python -c 'import secrets; print(secrets.token_hex(32))')"

export BIOCONSENT_SUBJECT_ID=synthetic-local-demo-001
```

Start the application:

```bash
python -m uvicorn biometric_consent.api:create_demo_app \
    --factory \
    --host 127.0.0.1 \
    --port 8000
```

Open the browser at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

The generated demonstration credentials must be handled
privately when authenticating through the application.

Do not display credentials in screenshots, terminal
recordings, shared screens, or published documentation.

The local in-memory configuration does not provide durable
consent persistence across process restarts.

---

## 8. Containerized PostgreSQL Deployment

The following procedure describes how to recreate the
application and database services on a fresh, authorized
Linux deployment environment with Docker and Docker Compose
already installed.

It is intended for a clean demonstration environment.

Do not execute the fresh-environment initialization
procedure against the existing classroom demonstration VM.

### 8.1 Generate Private Environment Configuration

The repository provides an `.env.example` template.

The following setup example creates distinct random
credentials without printing their values.

An existing `.env` file is not overwritten.

```bash
python3 - <<'PY'
import os
import secrets

keys = (
    "POSTGRES_PASSWORD",
    "BIOCONSENT_DB_PASSWORD",
    "BIOCONSENT_TEST_PASSWORD",
    "BIOCONSENT_SUBJECT_TOKEN",
    "BIOCONSENT_CLIENT_TOKEN",
    "BIOCONSENT_AUDITOR_TOKEN",
    "BIOCONSENT_ADMIN_TOKEN",
)

fd = os.open(
    ".env",
    os.O_WRONLY | os.O_CREAT | os.O_EXCL,
    0o600,
)

with os.fdopen(fd, "w") as file:
    for key in keys:
        file.write(f"{key}={secrets.token_hex(32)}\n")

    file.write(
        "BIOCONSENT_SUBJECT_ID=synthetic-cloud-demo-001\n"
    )

print("Private environment configuration created.")
PY
```

The populated `.env` file must remain outside version
control.

### 8.2 Build the Application Image

Using an operational Docker build environment:

```bash
sudo docker compose build app
```

During the verified Jetstream2 deployment, Docker Buildx
was unavailable.

The following legacy builder fallback was successfully
used in that environment:

```bash
sudo env DOCKER_BUILDKIT=0 \
    docker build -t bioconsent-app:mvp4 .
```

The fallback is documented for reproducibility of the
observed deployment, rather than as the preferred
long-term build configuration.

### 8.3 Start Application and Database Services

```bash
sudo docker compose up -d \
    --no-build \
    --wait \
    --wait-timeout 180
```

On first initialization of a fresh database volume,
the PostgreSQL container applies the supplied SQL
migration files and configures restricted application
and test database roles.

The application service depends on a healthy database
service.

### 8.4 Verify Service Health

```bash
sudo docker compose ps
```

```bash
curl --fail --silent --show-error \
    http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

Inspect application deployment information:

```bash
curl --fail --silent --show-error \
    http://127.0.0.1:8000/system/info
```

The configured storage backend should report `postgres`.

The build fingerprint depends on the packaged application
source and web assets.

### 8.5 Database Persistence

The PostgreSQL service uses a named Docker volume.

Application replacement and ordinary service restarts
do not require removing that volume.

Do not remove the database volume unless the stored
demonstration data is intentionally being destroyed.

---

## 9. Jetstream2 Cloud Deployment

### 9.1 Verified Infrastructure

| Component | Configuration |
| --- | --- |
| Cloud provider | Jetstream2 |
| Infrastructure platform | OpenStack |
| Provisioning framework | Cloudmesh |
| Cloudmesh branch | dev4 |
| Requested image | Featured-Ubuntu24 |
| Instance flavor | m3.small |
| Guest operating system | Ubuntu 24.04.5 LTS |
| Application runtime | Python 3.15.2 |
| Database | PostgreSQL 17 |
| Container orchestration | Docker Compose |

### 9.2 Infrastructure Provisioning

The executed provisioning procedure is preserved in:

```text
scripts/provision-jetstream.sh
```

The script uses the Cloudmesh Jetstream provider
and validates the expected Cloudmesh source revision.

```text
93efff4f9b57eb1ed0aba91d25a92ad464299b61
```

The script also checks provider configuration,
SSH key availability, cloud key registration,
and duplicate virtual machine names.

The virtual machine was successfully created, but
automated SSH verification stalled.

Infrastructure availability was independently confirmed
through Cloudmesh inspection and direct SSH connectivity.

The provisioning procedure must not be repeated blindly
against an existing virtual machine.

[Infrastructure Provisioning Script](scripts/provision-jetstream.sh)

### 9.3 Remote Application Access

From an authorized local workstation:

```bash
ssh -N \
    -o ExitOnForwardFailure=yes \
    -L 127.0.0.1:18000:127.0.0.1:8000 \
    -i ~/.ssh/id_ed25519 \
    ubuntu@<JETSTREAM_VM_IP>
```

Replace the placeholder with the address of the
authorized deployment VM.

Verify the remote SSH host identity through a trusted
channel before accepting an unfamiliar host key.

While the SSH forwarding session remains active, open:

```text
http://127.0.0.1:18000
```

The application remains bound to the remote VM's
loopback interface.

### 9.4 Deployment Documentation

The complete infrastructure workflow, initialization
procedure, deployment challenges, and verification
evidence are documented in:

[Cloud Deployment and Infrastructure](docs/cloud-deployment.md)

---

## 10. Application Programming Interface

The application exposes its core operations through
authenticated HTTP endpoints.

| Method | Endpoint | Required Role |
| --- | --- | --- |
| GET | `/health` | None |
| GET | `/system/info` | None |
| GET | `/session` | Authenticated principal |
| POST | `/consents` | Subject |
| GET | `/consents/{id}` | Owning subject |
| POST | `/consents/{id}/revoke` | Owning subject |
| POST | `/verifications` | Relying client |
| GET | `/audit/events` | Auditor |

All core consent lifecycle operations are available
through the API.

The browser interface is provided to make role switching,
consent management, authorization decisions, and audit
inspection understandable during the classroom demonstration.

The browser does not replace the programmatic API or
independently enforce authorization policy.

This interface therefore supports demonstration usability
while preserving API-based application interaction.

### 10.1 Authorization Lifecycle

| Operation | Expected Result |
| --- | --- |
| Subject grants account-authentication consent | Consent active |
| Relying client verifies account authentication | ALLOW |
| Relying client verifies advertising | DENY |
| Subject revokes consent | Consent revoked |
| Relying client verifies account authentication again | DENY |
| Authorized auditor requests audit history | Records returned |
| Administrator attempts consent override | Rejected |

Authorization is evaluated deterministically against
trusted identities, registered processing purposes,
and current consent state.

---

## 11. Testing and Verification

### 11.1 Database-Independent Tests

```bash
python -m pytest -q
```

PostgreSQL-dependent verification requires the
corresponding test database configuration.

### 11.2 Complete Regression and Integration Suite

```bash
bash scripts/verify-mvp3e.sh
```

This script records the development environment,
source revision, dependency consistency,
verification output, and exit codes.

It privately requests the PostgreSQL test database
password before executing the database-backed tests.

### 11.3 Database Security Verification

```bash
bash scripts/verify-postgres-security.sh
```

The security verification requires an initialized
PostgreSQL test database and its restricted test role.

The standard local verification wrappers are not
intended to connect directly to the unpublished
database port inside the cloud Compose deployment.

### 11.4 Live Cloud Application Smoke Test

The application-specific smoke-test implementation is:

```text
scripts/smoke-cloud.py
```

On the authorized demonstration VM, with both Compose
services running and the required private configuration
available:

```bash
python3 scripts/smoke-cloud.py
```

The procedure requires passwordless authorized Docker
inspection and restart operations through `sudo -n`,
a synthetic subject, distinct demonstration credentials,
and no existing active consent for the tested purpose.

The procedure creates and revokes synthetic consent,
generates audit events, and restarts the application
and database containers.

It must not be executed against a production system or
during an active classroom demonstration.

### 11.5 Recorded Verification Results

The final implementation successfully completed automated
regression and integration testing, live PostgreSQL security
verification, and live Jetstream2 application smoke testing.

The detailed results, execution times, and archived
outputs are provided in:

[Appendix A — Verified Results and Evidence](project/project.md#appendix-a-verified-results-and-evidence)

---

## 12. Development Automation

The repository provides a Makefile for common
development operations.

| Command | Purpose |
| --- | --- |
| `make help` | Display development commands |
| `make install` | Install development and documentation dependencies |
| `make test` | Execute the configured pytest suite |
| `make api-demo` | Run the authenticated local demonstration API |
| `make view` | Serve the MkDocs documentation locally |
| `make clean` | Remove Python cache and test artifacts |

The deployment also includes:

- A Cloudmesh provisioning script.
- A Dockerfile.
- Docker Compose service configuration.
- PostgreSQL initialization and migration scripts.
- Automated regression verification scripts.
- Database security verification scripts.
- Local and live cloud smoke-test scripts.

The implemented workflow supports script-based
deployment and verification.

A completely non-interactive, single-command recreation
of the entire cloud infrastructure and application
environment has not yet been independently demonstrated.

The fresh-environment setup sequence in this README
combines the existing implementation and verified
deployment procedures. It is not presented as a
separately verified end-to-end automation run.

---

## 13. Evidence and Version Control

The repository preserves verified implementation
checkpoints and archived test evidence.

| Reference | Purpose |
| --- | --- |
| `mvp2-verified` | Authenticated API verification checkpoint |
| `mvp4-verified` | Original verified cloud deployment |
| `65b2f20` | Final tested application source |
| `285203a` | Final deployment evidence archive |

### 13.1 Verification Evidence

- [Automated Regression and Integration Results](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y)
- [Original Cloud Deployment and Database Security Evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4)
- [Final Cloud Deployment Evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

### 13.2 Evidence Integrity

The final deployment archive contains SHA-256 hashes
for its verification files.

From the repository root:

```bash
cd assignments/reports/evidence/2026-12-09-biometric-final

sha256sum -c SHA256SUMS
```

Matching hashes establish consistency with the archived
files but do not independently prove the authenticity
of the original test execution.

---

## 14. Course Assignments

Weekly coursework is maintained separately from the
individual Biometric Contracts project.

- [Assignment Index](assignments/README.md)
- [Weekly Status Report](assignments/STATUS.md)
- [Week 1](assignments/week1/)
- [Week 2](assignments/week2/)
- [Week 3](assignments/week3/)
- [Week 4](assignments/week4/)
- [Week 5](assignments/week5/README.md)
- [Week 6](assignments/week6/README.md)
- [Week 7](assignments/week7/README.md)
- [Benchmark Documentation](benchmarks/README.md)

The coursework includes virtual machine management,
SSH authentication, provider testing, collaborative
development, GitHub contributions, and AI-assisted
engineering.

---

## 15. Shared Cloudmesh Contributions

The individual repository also documents contributions
to the shared Cloudmesh AI VM framework.

### 15.1 Selected Contributions

| Reference | Contribution |
| --- | --- |
| [PR #55](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/55) | Missing Optional import in smoke-test collection |
| [PR #56](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/56) | Provider-specific smoke-test isolation |
| [PR #60](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/60) | OpenStack floating-IP helper |
| [PR #67](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/67) | SSH private-key passphrase detection |
| [PR #132](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/132) | Collaborative Chameleon VM deletion safety |
| [PR #190](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/190) | Multipass guest execution error propagation |

The linked pull requests contain their respective
development history, review discussions, and status.

### 15.2 Provider Verification Results

- [Multipass Results PR #1](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/1)
- [December Jetstream2 Results PR #8](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/8)

The provider verification results are separate from
the Biometric Contracts application verification.

A successful provider smoke test does not substitute
for an application-specific cloud smoke test.

A more detailed contribution record is available in:

[Shared Cloudmesh Contributions](docs/contributions.md)

---

## 16. MkDocs Documentation

The technical documentation uses Material for MkDocs.

To build the documentation locally from the current
documentation revision:

```bash
python -m mkdocs build --strict
```

To serve the documentation locally:

```bash
python -m mkdocs serve
```

Open the local documentation at the address reported
by MkDocs, normally:

```text
http://127.0.0.1:8000
```

If the application already occupies port 8000, use
a separate documentation port:

```bash
python -m mkdocs serve -a 127.0.0.1:8001
```

The repository includes a GitHub Actions workflow
configured to publish documentation when changes
are pushed to the main branch.

[Documentation Publishing Workflow](.github/workflows/publish.yml)

Final publication must be verified through the
successful GitHub Actions result and rendered website.

---

## 17. Security and Responsible Resource Management

The prototype operates exclusively on synthetic data.

The following security practices apply:

- Never commit passwords, bearer tokens, private SSH keys,
  or cloud credentials.
- Keep actual environment configuration outside Git.
- Use restricted PostgreSQL accounts.
- Preserve application and infrastructure trust boundaries.
- Restrict application network exposure.
- Review verification artifacts before publishing them.
- Invalidate exposed or retired demonstration credentials.
- Avoid unnecessary cloud resource duplication.
- Preserve required evidence before releasing infrastructure.
- Never delete unrelated resources within a shared cloud project.

The initial demonstration credential rotation was verified.

A subsequent credential-handling incident requires further
rotation or invalidation before broader access or reuse.

Additional details are available in the
[Security and Privacy Documentation](docs/security.md).

---

## 18. Responsible Use of Artificial Intelligence

Cline, Gemma 4, and OpenAI ChatGPT were used to support
architectural analysis, implementation, debugging,
test development, deployment troubleshooting, and
technical documentation.

Generated suggestions were evaluated against explicit
requirements and independently verified.

An earlier storage architecture mismatch involving SQLite
was corrected to satisfy the intended PostgreSQL design.

The resulting implementation was subsequently verified
through automated integration tests, database security
checks, and live cloud application smoke testing.

The student retains responsibility for understanding
the implementation, validating generated code, and
accurately reporting technical results and limitations.

No LLM participates in runtime consent authorization.

---

## 19. Current Limitations

The educational prototype does not claim:

- Actual biometric recognition or template storage.
- Production-grade identity management.
- Complete infrastructure administrator resistance.
- Cryptographic audit immutability.
- Comprehensive encryption-at-rest verification.
- Public HTTPS application deployment.
- Multi-cloud application distribution.
- High availability or automatic failover.
- Fully automated end-to-end cloud recreation.
- Verified disaster recovery.
- Production performance benchmarking.
- Runtime LLM consent-language interpretation.
- Comprehensive regulatory compliance.

These limitations distinguish the verified implementation
from future Biometric Contracts research.

---

## 20. Conclusion

The Cloud-Native Biometric Consent and Audit Platform
demonstrates the practical integration of Cloud Computing,
DevOps, Artificial Intelligence, and application security.

The implementation establishes a working foundation for
enforceable biometric consent through deterministic
authorization, authenticated interfaces, transactional
persistence, protected audit records, and verified
cloud deployment.

The repository preserves the application source,
deployment configuration, verification procedures,
technical documentation, and supporting evidence
required to understand and reproduce the implementation.

---

## Technical References

- [Cloud Computing, DevOps, and AI Course Resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/)
- [Course Project Guidelines](https://github.com/cloudmesh-ai/cloudmesh-ai-lecture/blob/main/docs/lecture/assignments/overview.md)
- [Cloudmesh AI VM](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)
- [Jetstream2 Documentation](https://docs.jetstream-cloud.org/)
- [OpenStack Documentation](https://docs.openstack.org/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [pytest Documentation](https://docs.pytest.org/)
- [MkDocs Documentation](https://www.mkdocs.org/)

---

**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago  
December 2026
