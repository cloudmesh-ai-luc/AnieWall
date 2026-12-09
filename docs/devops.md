# DevOps and Reproducibility

## Cloud-Native Biometric Consent and Audit Platform

**Project:** Biometric Contracts  
**Author:** Stephanie Wallace  
**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Institution:** Loyola University Chicago  
**Last Updated:** December 9, 2026

---

## 1. Overview

The Biometric Contracts project applies DevOps principles through
version-controlled development, automated testing, containerized
deployment, infrastructure management, independent verification,
and reproducible technical documentation.

The engineering objective was not merely to produce functional
source code, but to establish that the application operates
correctly within an actual cloud environment.

The workflow distinguishes software correctness, infrastructure
availability, application readiness, and deployed application
behavior.

---

## 2. DevOps Engineering Workflow

```mermaid
flowchart TD

    REQUIREMENTS["Technical Requirements"]

    DEVELOPMENT["Development and AI-Assisted Review"]

    TESTS["Automated Unit and Integration Tests"]

    SECURITY["Database Security Verification"]

    CHECK{"Verification Successful?"}

    FIX["Diagnose and Correct"]

    VERSION["Version-Controlled Checkpoint"]

    BUILD["Docker Image Build"]

    DEPLOY["Jetstream2 Deployment"]

    SMOKE["Live Cloud Application Smoke Test"]

    CLOUDCHECK{"Cloud Verification Successful?"}

    EVIDENCE["Archive Verification Evidence"]

    DOCS["MkDocs Technical Documentation"]

    REQUIREMENTS --> DEVELOPMENT
    DEVELOPMENT --> TESTS
    TESTS --> SECURITY
    SECURITY --> CHECK

    CHECK -->|"No"| FIX
    FIX --> DEVELOPMENT

    CHECK -->|"Yes"| VERSION
    VERSION --> BUILD
    BUILD --> DEPLOY
    DEPLOY --> SMOKE
    SMOKE --> CLOUDCHECK

    CLOUDCHECK -->|"No"| FIX
    CLOUDCHECK -->|"Yes"| EVIDENCE

    EVIDENCE --> DOCS

    classDef verified fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef correction fill:#fff0d9,stroke:#a47735,color:#5d411b

    class VERSION,EVIDENCE,DOCS verified
    class FIX correction
```

Verification was performed at successive stages rather than
only after the final deployment.

Unsuccessful operations were investigated and corrected before
the relevant implementation was considered verified.

---

## 3. Development Environment

The project was developed using Visual Studio Code and Git Bash
on Windows, with separate Python virtual environments for
application development and Cloudmesh infrastructure management.

| Tool | Engineering Responsibility |
| --- | --- |
| Visual Studio Code | Source code development |
| Git Bash | Command execution and automation |
| Python | Application implementation |
| Virtual environments | Dependency isolation |
| Git | Version control |
| GitHub | Source publication and collaboration |
| pytest | Automated software verification |
| PostgreSQL | Persistent transactional storage |
| Docker | Application packaging |
| Docker Compose | Container service orchestration |
| Cloudmesh | Cloud infrastructure management |
| Cline and LLMs | Assisted engineering and troubleshooting |
| MkDocs | Technical documentation |

The tested application environment used Python 3.15.2
and Psycopg 3.3.10.

---

## 4. Version Control and Incremental Development

The implementation was divided into independently verifiable
development milestones.

| Milestone | Technical Deliverable |
| --- | --- |
| MVP 1 | Deterministic consent lifecycle |
| MVP 2 | Authenticated FastAPI interface |
| MVP 3 | PostgreSQL persistence and database security |
| MVP 4 | Containerized Jetstream2 deployment |
| Final enhancement | Role-based browser interface and cloud revalidation |

Feature branches, commits, and verification tags were used
to preserve implementation checkpoints.

The original verified MVP 4 checkpoint remains available
through the `mvp4-verified` Git tag.

The final browser-interface enhancement was developed on
the `feature/biometric-consent-ui` branch and independently
verified before cloud redeployment.

### 4.1 Reproducibility Checkpoints

| Checkpoint | Reference |
| --- | --- |
| Cloudmesh infrastructure revision | 93efff4 |
| Verified MVP 2 checkpoint | mvp2-verified |
| Original cloud deployment checkpoint | mvp4-verified |
| Final tested application revision | 65b2f20 |
| Final cloud evidence commit | 285203a |

The application source revision and evidence commit serve
different purposes.

The application revision identifies the implementation tested
on Jetstream2. The evidence commit records the subsequently
collected verification artifacts.

Documentation-only changes do not require application
redeployment unless they alter packaged runtime content.

---

## 5. Reproducible Local Development

### 5.1 Repository Setup

A development environment requires Git, a suitable Python
installation, and access to the project repository.

```bash
git clone https://github.com/cloudmesh-ai-luc/AnieWall.git

cd AnieWall
```

To reproduce the final tested application, the following
revision may be checked out in a separate clean repository:

```bash
git checkout 65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1
```

This historical revision should not be checked out over
uncommitted work in an active development repository.

### 5.2 Python Environment

Create an isolated environment using the intended Python version:

```bash
python -m venv .venv
```

For Windows Git Bash:

```bash
source .venv/Scripts/activate
```

For Linux:

```bash
source .venv/bin/activate
```

Install development and documentation dependencies:

```bash
python -m pip install -e ".[dev,docs]"
```

Verify dependency consistency:

```bash
python -m pip check
```

The recorded verification environment used Python 3.15.2.

Dependencies are defined in `pyproject.toml`. Some dependencies
use version ranges, so future installations may resolve
different compatible package versions.

### 5.3 Makefile Automation

The repository provides a Makefile for common development
operations.

| Command | Responsibility |
| --- | --- |
| `make help` | Display development commands |
| `make install` | Install development and documentation dependencies |
| `make test` | Run the configured pytest suite |
| `make api-demo` | Start the local demonstration API |
| `make view` | Serve MkDocs documentation locally |
| `make clean` | Remove Python cache and test artifacts |

The API demonstration requires privately configured
authentication credentials.

The PostgreSQL integration tests require a separately
configured test database and restricted test account.

[View Makefile](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/Makefile)

---

## 6. Verification Strategy

The project uses distinct verification procedures because
different tests address different engineering risks.

### 6.1 Unit Testing Versus Smoke Testing

| Characteristic | Unit Testing | Live Cloud Smoke Testing |
| --- | --- | --- |
| Primary purpose | Verify individual software behavior | Verify essential deployed application behavior |
| Environment | Controlled development or test environment | Actual deployed cloud environment |
| Dependencies | Often isolated or substituted | Actual running application services |
| Scope | Individual functions and components | Critical operational workflows |
| Typical failure | Incorrect software logic | Deployment, connectivity, configuration, or integration failure |
| Project example | Consent authorization rules | Authenticated consent lifecycle on Jetstream2 |

Passing unit tests does not establish that a cloud deployment
is operational.

Similarly, a successful smoke test does not establish
exhaustive correctness of every software component.

The two verification approaches are complementary.

### 6.2 Verification Layers

```mermaid
flowchart TB

    UNIT["Unit and Component Tests"]

    INTEGRATION["API and PostgreSQL Integration Tests"]

    SECURITY["Restricted Database Security Checks"]

    LOCAL["Local Application Smoke Tests"]

    CLOUD["Live Jetstream2 Application Smoke Tests"]

    BROWSER["Authenticated Browser Demonstration"]

    UNIT --> INTEGRATION
    INTEGRATION --> SECURITY
    SECURITY --> LOCAL
    LOCAL --> CLOUD
    CLOUD --> BROWSER
```

Each verification layer increases confidence in a different
aspect of the implemented system.

Detailed numerical results are provided in the project report's
verification appendix.

---

## 7. Automated Verification Scripts

The repository preserves the actual scripts used during
development and deployment verification.

| Script | Purpose |
| --- | --- |
| `scripts/verify-mvp3d.sh` | Historical storage and PostgreSQL integration verification |
| `scripts/verify-mvp3e.sh` | Final regression and PostgreSQL HTTP integration verification |
| `scripts/verify-postgres-security.py` | Restricted database security checks |
| `scripts/verify-postgres-security.sh` | Database security verification wrapper |
| `scripts/smoke-local.py` | Local application lifecycle verification |
| `scripts/smoke-local.sh` | Local smoke-test orchestration |
| `scripts/provision-jetstream.sh` | Cloudmesh Jetstream2 provisioning procedure |
| `scripts/smoke-cloud.py` | Live cloud application lifecycle and restart verification |

### 7.1 Automated Regression Verification

The database-independent test suite can be executed using:

```bash
python -m pytest -q
```

The dedicated verification script additionally supports
PostgreSQL integration testing:

```bash
bash scripts/verify-mvp3e.sh
```

This script:

1. Records the source revision and development environment.
2. Checks dependency consistency.
3. Records selected source-file integrity hashes.
4. Executes the database-independent test suite.
5. Privately requests the restricted test database password.
6. Enables PostgreSQL integration tests.
7. Executes the complete verification suite.
8. Records test output and exit codes.

The required PostgreSQL test database must already be
configured before the complete verification is attempted.

The script creates a timestamped evidence directory and
removes the exported test password from its shell environment
when execution ends.

### 7.2 Test Environment Isolation

The PostgreSQL test environment uses a separate database
and restricted account.

| Environment | Database | Role |
| --- | --- | --- |
| Running application | bioconsent_dev | bioconsent_app |
| Verification environment | bioconsent_test | bioconsent_test_app |

This separation reduces interference between the demonstration
application and database integration testing.

Historical verification scripts and evidence directories
are retained for traceability. The latest verification script
should be preferred for generating a new test record.

[View final regression verification script](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/scripts/verify-mvp3e.sh)

---

## 8. Infrastructure and Deployment Automation

Cloudmesh and Docker Compose serve separate functions
within the deployment workflow.

Cloudmesh manages the virtual machine infrastructure.
Docker packages the application, while Docker Compose manages
the application and database services inside the VM.

```mermaid
flowchart LR

    SOURCE["GitHub Source"]

    CMX["Cloudmesh"]

    VM["Jetstream2 VM"]

    BUILD["Docker Image"]

    COMPOSE["Docker Compose"]

    APP["FastAPI Application"]

    DB[("PostgreSQL")]

    CMX --> VM

    SOURCE --> BUILD
    BUILD --> COMPOSE

    VM --> COMPOSE

    COMPOSE --> APP
    COMPOSE --> DB

    APP --> DB
```

The provisioning script checks for an existing virtual
machine before attempting to create another instance.

During actual provisioning, Cloudmesh created the virtual
machine successfully, but its automated SSH verification
stalled.

Independent infrastructure inspection and direct SSH access
were therefore used to verify the operational VM.

The provisioning procedure should not be blindly repeated
against an existing deployment.

Further infrastructure details are provided in the
[Cloud Deployment and Infrastructure](cloud-deployment.md)
documentation.

---

## 9. Containerized Deployment

### 9.1 Application Packaging

The Dockerfile defines the application runtime, installs
dependencies, packages the browser interface, and configures
non-root application execution.

The verified cloud build used the following fallback
because Docker Buildx was unavailable:

```bash
sudo env DOCKER_BUILDKIT=0 \
    docker build -t bioconsent-app:mvp4 .
```

This command represents the actual successful build method.

It is not presented as the preferred long-term alternative
to a maintained BuildKit environment.

### 9.2 Controlled Application Redeployment

The updated browser interface was deployed by recreating
only the application service.

```bash
sudo docker compose up -d \
    --no-deps \
    --no-build \
    --pull never \
    --force-recreate \
    --wait \
    --wait-timeout 120 \
    app
```

This procedure requires an existing healthy database service,
a successfully built application image, and valid private
environment configuration.

The original PostgreSQL container was preserved during
the application replacement.

### 9.3 Persistent Service Architecture

The application and database operate independently.

The PostgreSQL database uses a named persistent volume,
allowing application service replacement without intentionally
deleting stored consent and audit records.

Destructive volume removal is excluded from ordinary
application redeployment procedures.

[View Docker Compose configuration](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/compose.yaml)

---

## 10. Live Cloud Application Smoke Testing

The application-specific smoke test is implemented in:

```text
scripts/smoke-cloud.py
```

The test communicates with the deployed FastAPI application
through actual HTTP requests and authenticates using the
privately configured demonstration identities.

It also inspects the real Docker Compose services and
verifies persistence across controlled service restarts.

### 10.1 Smoke-Test Workflow

```mermaid
flowchart TD

    HEALTH["Verify Application and Database Availability"]

    GRANT["Grant Synthetic Consent"]

    VERIFY["Verify Authorized Processing"]

    DENY["Reject Unauthorized Purpose and Administrator Access"]

    RESTARTAPP["Restart Application Container"]

    PERSIST["Verify Active Consent Persistence"]

    REVOKE["Revoke Consent"]

    POSTREVOKE["Verify Processing Denial"]

    RESTARTDB["Restart PostgreSQL"]

    AUDIT["Verify Revocation and Original Audit History"]

    RESULT["Record Results and Exit Status"]

    HEALTH --> GRANT
    GRANT --> VERIFY
    VERIFY --> DENY
    DENY --> RESTARTAPP
    RESTARTAPP --> PERSIST
    PERSIST --> REVOKE
    REVOKE --> POSTREVOKE
    POSTREVOKE --> RESTARTDB
    RESTARTDB --> AUDIT
    AUDIT --> RESULT
```

### 10.2 Execution Preconditions

The smoke test requires:

- An authorized and operational demonstration VM.
- Running application and PostgreSQL services.
- Valid private demonstration credentials.
- A synthetic subject identifier.
- Distinct authentication tokens for the configured roles.
- Permission to inspect and restart the Docker services.
- No existing active consent for the smoke-test subject
  and tested purpose.

The test creates and revokes consent records, generates
audit events, and restarts the application and database.

It must therefore be executed only against the intended
educational demonstration environment.

It is not a read-only production monitoring procedure.

### 10.3 Verification Evidence

The final smoke-test procedure completed successfully on
December 9, 2026.

The recorded results are available in
[Appendix A of the Project Report](project/project.md#appendix-a-verified-results-and-evidence).

[View the live cloud smoke-test implementation](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/scripts/smoke-cloud.py)

### 10.4 Distinction from Cloudmesh Provider Smoke Tests

The Cloudmesh provider assignments verify virtual machine
management operations such as provisioning, starting,
stopping, SSH connectivity, key management, and deletion.

The Biometric Contracts application smoke test verifies
application-specific behavior running within a cloud VM.

These procedures have different technical scopes and should
not be represented as interchangeable tests.

---

## 11. Evidence Management and Integrity

Reproducibility requires preserving the actual procedures
and their observed outputs.

The project maintains timestamped verification artifacts
under:

```text
assignments/reports/evidence/
```

The final deployment evidence includes:

- Exact tested source revision.
- Docker build output.
- Application redeployment verification.
- Live cloud smoke-test output.
- Service health verification.
- Initial credential rotation verification.
- Evidence integrity manifest.

Sensitive configuration values are excluded from the
published evidence.

Raw verification artifacts were retained separately
from the reviewed and normalized repository copies.

### 11.1 Evidence Integrity

SHA-256 hashes were generated for the archived
verification files.

The evidence directory includes a `.gitattributes` file
to preserve consistent LF line endings across platforms.

From the repository root, the final archive can be checked
using:

```bash
cd assignments/reports/evidence/2026-12-09-biometric-final

sha256sum -c SHA256SUMS
```

Matching hashes establish consistency with the archived files.

They do not independently establish the authenticity of
the original test execution.

[View final deployment evidence archive](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

---

## 12. Responsible AI-Assisted Engineering

Cline, Gemma 4, and ChatGPT supported architectural analysis,
implementation, debugging, testing, and documentation.

AI-generated suggestions were evaluated against explicit
technical requirements.

```mermaid
flowchart LR

    REQUIREMENTS["Student Requirements"]

    AI["LLM-Assisted Suggestions"]

    REVIEW["Technical Review"]

    TEST["Independent Verification"]

    CHECK{"Correct Implementation?"}

    FIX["Revise Implementation"]

    ACCEPT["Verified Source Code"]

    REQUIREMENTS --> AI
    AI --> REVIEW
    REVIEW --> TEST
    TEST --> CHECK

    CHECK -->|"No"| FIX
    FIX --> REVIEW

    CHECK -->|"Yes"| ACCEPT
```

An earlier LLM-assisted storage implementation proposed
SQLite rather than the intended PostgreSQL architecture.

The discrepancy was identified and corrected, followed by
independent PostgreSQL integration and security verification.

This demonstrates that AI-generated software must be
understood and tested rather than accepted solely because
it appears functional.

The runtime authorization engine remains deterministic
and independent of LLM inference.

---

## 13. Documentation and Continuous Integration

MkDocs provides the technical documentation associated
with the implemented application.

The documentation is maintained alongside the application
source and includes:

- Project report.
- System architecture.
- Security and privacy.
- Cloud deployment.
- DevOps and reproducibility.
- Technical verification evidence.

### 13.1 Local Documentation Validation

The documentation can be built locally using:

```bash
python -m mkdocs build --strict
```

The strict build treats reported build warnings as errors.

The documentation can also be served locally using:

```bash
python -m mkdocs serve
```

Mermaid diagrams are configured through the Material for
MkDocs theme and SuperFences extension.

A successful documentation build should be supplemented
by browser inspection to confirm that diagrams and
navigation render correctly.

### 13.2 GitHub Actions Publishing Workflow

The repository contains a GitHub Actions workflow for
publishing MkDocs documentation following changes to
the main branch.

```mermaid
flowchart LR

    BRANCH["Documentation Feature Branch"]

    REVIEW["Review and Strict Build"]

    MAIN["Main Branch"]

    ACTIONS["GitHub Actions"]

    PAGES["Published GitHub Pages"]

    BRANCH --> REVIEW
    REVIEW --> MAIN
    MAIN --> ACTIONS
    ACTIONS --> PAGES
```

[View documentation publishing workflow](https://github.com/cloudmesh-ai-luc/AnieWall/blob/feature/biometric-consent-ui/.github/workflows/publish.yml)

The documentation publication workflow is distinct
from automated cloud application deployment.

The project does not claim a fully automated continuous
deployment pipeline for the Jetstream2 application.

Final publication must be confirmed by inspecting the
GitHub Actions result and the rendered website.

---

## 14. Engineering Limitations

The implemented workflow supports repeatable development,
testing, packaging, and deployment verification.

However, several capabilities remain outside the
verified scope:

- Fully automated cloud infrastructure provisioning
  without manual intervention.
- Automated application deployment triggered by every commit.
- Production-grade secrets management.
- Fully locked and reproducible dependency resolution.
- Infrastructure-wide security assessment.
- Automated backup and recovery verification.
- High availability and automatic failover.
- Production-scale performance testing.

The project distinguishes reproducible documented procedures
from complete production automation.

---

## 15. Conclusion

The Biometric Contracts project demonstrates the practical
application of DevOps through incremental development,
version control, automated testing, container packaging,
cloud infrastructure management, and independent deployment
verification.

The engineering workflow establishes that generating
source code, passing unit tests, creating a virtual machine,
and deploying a correct application are separate technical
achievements requiring different verification methods.

Through preserved scripts, versioned configuration, explicit
engineering limitations, and archived verification evidence,
the project provides a reproducible foundation for continued
Biometric Contracts research.

---

## Related Documentation

- [Complete Project Report](project/project.md)
- [System Architecture](architecture.md)
- [Security and Privacy](security.md)
- [Cloud Deployment and Infrastructure](cloud-deployment.md)
- [Cloud Security and Shared Responsibility](cloud-security-shared-responsibility.md)

## Technical References

- [Cloudmesh VM Framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)
- [Cloud Computing Course Resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/)
- [pytest Documentation](https://docs.pytest.org/)
- [Docker Documentation](https://docs.docker.com/)
- [Git Documentation](https://git-scm.com/doc)
- [MkDocs Documentation](https://www.mkdocs.org/)

---

**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago  
December 2026
