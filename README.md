# Stephanie Wallace — Cloud Computing, DevOps, and AI

**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Instructor:** Professor Gregor von Laszewski  
**Institution:** Loyola University Chicago  
**Semester:** Fall 2026  
**GitHub ID:** `AnieWall` | **Benchmark ID:** `swallace6`  
**Last updated:** December 9, 2026

[Course resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/) · [Weekly status](assignments/STATUS.md) · [Published MkDocs documentation](https://cloudmesh-ai-luc.github.io/AnieWall/) · [Piazza account information](https://piazza.com/class/mt5rkdsycb31c3/post/12)

## 1. Course Overview

This repository documents my semester-long development in cloud computing, DevOps, software engineering and artificial intelligence. It brings together weekly assignments, hands-on infrastructure management, contributions to the shared Cloudmesh VM framework, collaborative debugging, testing and benchmark evidence, and my individual final project.

The course work progressed from managing virtual machines and configuring development environments to automating cloud operations, investigating provider implementation defects, contributing tested fixes through GitHub, and deploying a working application on remote infrastructure. AI-assisted engineering supported this process, with technical conclusions grounded in actual source code and independently verified execution results.

## 2. Technical Learning and Practical Experience

| Area | Concepts and practical work |
| --- | --- |
| Cloud computing | Virtualization, local and remote VMs, cloud provider abstractions, OpenStack, images, flavors, networks, floating IPs, reservations, quotas and resource cleanup |
| DevOps | Git and GitHub workflows, Git Bash, feature branches, rebasing and merging, Makefiles, shell automation, reproducible Python environments, Docker, Docker Compose and documentation publication |
| Software engineering | Python, package structure, dependency management, Cloudmesh CLI and provider interfaces, Libcloud and OpenStack SDK integration, error handling, REST APIs and transactional storage |
| Testing and verification | Unit, regression, integration and live smoke testing; failure diagnosis; benchmark generation and comparison; exit-code verification and archived evidence |
| Artificial intelligence | Jetstream-hosted LLM access, Cline in Visual Studio Code, Gemma 4, AI-assisted source inspection, debugging, test development and independent evaluation of generated suggestions |
| Security | SSH authentication and agents, public/private key handling, passphrase detection, cloud credential protection, security groups, least privilege, authorization and auditability |
| Technical communication | Markdown, MkDocs, architecture diagrams, reproducibility instructions, issue reports, peer demonstrations and technical presentation |

These areas reflect the documented assignments and implementation work, rather than a claim that every topic in the lecture material was implemented.

## 3. Weekly Assignments

| Period | Focus and evidence |
| --- | --- |
| [Week 1](assignments/week1/) | Local virtual machine setup and login |
| [Week 2](assignments/week2/) | Backup strategy and foundational environment configuration |
| [Week 3](assignments/week3/) | Jetstream2 and Chameleon cloud VM exercises |
| [Week 4](assignments/week4/) | Multipass, Jetstream2 and Chameleon lifecycle automation with Make; Python environment review |
| [Week 5](assignments/week5/README.md) | Shared Cloudmesh framework, provider inspection, Jetstream defects and regression testing |
| [Week 6](assignments/week6/README.md) | Real-cloud Jetstream2 and Chameleon provider validation |
| [Week 7](assignments/week7/README.md) | Smoke-test reliability, SSH and GitHub key management, Multipass benchmarks and pull-request review |
| November–December | Continued provider testing, WSL2 and Chameleon safety work, peer-assisted demonstrations, final Jetstream2 smoke tests and individual project development |

The [assignment index](assignments/README.md) organizes the weekly deliverables. The [consolidated STATUS.md](assignments/STATUS.md) records chronological progress, issues, pull requests, evidence and outstanding activities. Earlier weekly documents retain the results and context of their original reporting periods.

## 4. Cloud Infrastructure and Automation

The shared [Cloudmesh AI VM framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm) provided a common interface for studying and managing multiple cloud environments.

| Environment | Practical experience | Final reporting status |
| --- | --- | --- |
| Multipass / Windows | Local VM lifecycle with Makefiles, CLI testing and benchmarking | Historical lifecycle results accepted; subsequent guest-execution fix has passing regression tests but unresolved networking failure |
| Jetstream2 / OpenStack | Remote VM creation, SSH, floating IPs, provider testing, automated lifecycle verification and application hosting | Final December 4 provider smoke tests passed; individual application deployed separately |
| Chameleon KVM@TACC | Lease-based provisioning, VM lifecycle, cleanup and deletion-safety investigation | Historical successful lifecycle tests; December 2 incident interrupted a later run and remains unresolved |
| Microsoft Azure | Student subscription, portal access and Cloudmesh provider feasibility assessment | Live provider lifecycle not verified; deferred |
| WSL2 | Local Linux environment and missing-binary diagnostic investigation | Targeted regression verification documented |

Following the instructor's revised December guidance, the final weekly provider smoke-test submission focused on Jetstream2. This does not imply that all cloud providers were successfully verified in the final reporting period.

The individual final project uses a single non-local cloud, Jetstream2; Multipass, Chameleon and Azure were not deployed as tiers of that application.

## 5. Shared Cloudmesh Contributions

I contributed to the shared framework through issue reproduction, source inspection, focused fixes, regression tests, review and collaboration. The following is a selection of documented contributions.

| Issue or pull request | Contribution | Status |
| --- | --- | --- |
| [Issue #35](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/35), [PR #36](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/36) | Jetstream VM-list fallback defect | Investigation and proposed fix documented |
| [Issue #37](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/37), [PR #38](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/38) | Jetstream flavor-discovery fallback | Regression and live provider verification documented |
| [PR #55](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/55) | Missing `Optional` import preventing smoke-test collection | Merged |
| [PR #56](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/56) | Provider-specific lifecycle-test isolation | Merged |
| [PR #60](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/60) | OpenStack floating-IP helper | Merged |
| [PR #65](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/65) | GitHub SSH-key field handling | Closed as redundant after equivalent upstream functionality was verified |
| [PR #67](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/67) | Noninteractive SSH private-key passphrase detection using Paramiko | Merged |
| [PR #70](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/70) | Multipass benchmark submission | Closed; results moved to dedicated repository |
| [Issue #99](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/99), [PR #97](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/97) | Python compatibility investigation | Original workaround closed without merging |
| [Issue #109](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/109) | WSL2 missing-binary requirement check | Targeted fix and verification documented |
| [Issue #117](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/117) | Chameleon doctor diagnostic limitation | Observation documented |
| [Issue #123](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/123), [PR #132](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/132) | Collaborative Chameleon VM deletion-safety correction | Merged |
| [PR #190](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/190) | Multipass guest-execution failure propagation | Open; 56 automated tests passed, live guest execution unverified |

The Chameleon deletion-safety work included collaboration with Khalidou Bass. I independently verified 37 targeted tests and the 207-test suite after integrating the conflict resolution. Peer-assisted demonstrations with Alessandra Vellucci Solari also covered Git Bash, SSH, repository management and Cline.

**Supporting records:** [Shared contributions](docs/contributions.md), [WSL2 verification](assignments/reports/2026-11-11-wsl2-issue109-verification.md), [November 18 proficiency report](assignments/reports/2026-11-18-cloudmesh-catchup-proficiency-evidence.md), [December 2 Chameleon incident](assignments/reports/2026-12-02-chameleon-kvm-tacc-incident.md), and [weekly status](assignments/STATUS.md).

## 6. Testing, Verification and Benchmark Analytics

An important course distinction is that automated unit and regression tests verify software behavior under controlled conditions, while live smoke tests establish essential operational behavior in the actual cloud or virtual-machine environment. A successful unit test does not substitute for a successful live provider lifecycle.

| Verification activity | Recorded outcome | Evidence |
| --- | --- | --- |
| October Multipass CLI and lifecycle smoke tests | Passed; benchmark results merged | [Results PR #1](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/1) |
| November Chameleon deletion-safety verification | 37 targeted tests; 207 complete unit tests | [PR #132](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/132) |
| Multipass guest-execution error propagation | 56 automated tests passed; no successful live guest execution established | [PR #190](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/190) |
| December 4 Jetstream2 native CLI smoke tests | 2 passed; 15/15 benchmark operations successful; 216.32 seconds | [Results PR #8](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/8) |
| December 4 supplementary Jetstream2 lifecycle | PASS; 204 seconds; temporary VM cleanup verified | [Supporting evidence PR #6](https://github.com/cloudmesh-ai-luc/AnieWall/pull/6) |

The December 4 provider smoke tests used Cloudmesh `dev4` at commit `93efff4f9b57eb1ed0aba91d25a92ad464299b61`, Python 3.15.2 and pytest 9.2.0. Native benchmark TXT and JSON results were compared with the instructor's reference for operation coverage, successful statuses and consistency. The official results and supporting coursework pull requests remain open as of December 9; instructor acceptance is not claimed.

The benchmark submissions belong in [cloudmesh-ai-vm-results](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results). See the [benchmark index](benchmarks/README.md) and [current status](assignments/STATUS.md) for supporting context. The individual application verification described below is a separate testing activity.

## 7. Artificial Intelligence and Responsible Engineering

Jetstream LLM access and Cline integration in Visual Studio Code formed part of the practical course work. Cline with Gemma 4 and ChatGPT supported source-code analysis, debugging, regression test development, lifecycle scripting, benchmark comparison and technical documentation.

The engineering approach was to identify a requirement or reproducible failure, inspect the relevant implementation, evaluate model suggestions, execute the appropriate tests, and preserve the observed evidence. Incorrect or unsupported AI-generated changes were rejected. Examples include an unintended provider SSH timeout modification, an incorrect benchmark timer count, and a proposed SQLite implementation that did not satisfy the final project's PostgreSQL requirement.

The student retains responsibility for understanding the code, reviewing generated changes, running tests and accurately reporting results. The final application's authorization decisions remain deterministic; no LLM grants or revokes consent at runtime.

## 8. Individual Final Project — Biometric Contracts

**Cloud-Native Biometric Consent and Audit Platform**

The project investigates how biometric consent can be transformed from a documented administrative requirement into an enforceable and auditable technical authorization control. It integrates the course's cloud computing, DevOps, AI-assisted engineering and security concepts into a working application.

The implemented system combines an authenticated FastAPI API, deterministic Python consent engine, role-based browser interface, transactional PostgreSQL storage and protected audit records. Cloudmesh provisioned a Jetstream2 OpenStack VM, with Docker Compose managing the separate application and database containers. Access is through an authorized SSH tunnel; PostgreSQL is not published on a host port.

| Milestone | Implemented capability |
| --- | --- |
| MVP 1 | Deterministic consent grant, verification, revocation and audit |
| MVP 2 | Authenticated FastAPI interface |
| MVP 3 | Transactional PostgreSQL persistence and database safeguards |
| MVP 4 | Containerized deployment on Jetstream2 |
| Final enhancement | Role-based operational browser interface and cloud revalidation |

The verified application recorded 101 passing regression and integration tests, 16 live PostgreSQL security checks and 21 live application smoke checks. The cloud smoke test established essential authorization behavior, administrator override rejection, and persistence across application and database restarts. Detailed test results are in the project report's verification appendix; these are not production performance benchmarks.

**Project resources:**

- [Official project report](project/project.md)
- [Published MkDocs documentation](https://cloudmesh-ai-luc.github.io/AnieWall/)
- [Architecture](docs/architecture.md) · [Security and privacy](docs/security.md) · [Cloud shared responsibility](docs/cloud-security-shared-responsibility.md)
- [Cloud deployment](docs/cloud-deployment.md) · [DevOps and reproducibility](docs/devops.md)
- [Appendix A — verified results and evidence](project/project.md#appendix-a-verified-results-and-evidence)
- [Final project PR #7](https://github.com/cloudmesh-ai-luc/AnieWall/pull/7) — merged December 9, 2026

All demonstration data is synthetic. This is a single-cloud educational prototype, not a production biometric recognition system, a highly available multi-cloud deployment or proof of regulatory compliance. Fully automated, non-interactive recreation of the entire cloud environment has not yet been independently demonstrated.

## 9. Getting Started and Reproducing the Project

### Local development

Use Git, Python 3.15.2 (the recorded test environment), and a compatible shell. Run the following in a fresh development checkout:

```bash
git clone https://github.com/cloudmesh-ai-luc/AnieWall.git
cd AnieWall
python -m venv .venv
```

Activate the virtual environment with `source .venv/Scripts/activate` in Windows Git Bash or `source .venv/bin/activate` on Linux. Then:

```bash
python -m pip install -e ".[dev,docs]"
python -m pip check
python -m biometric_consent.demo
python -m pytest -q
```

The database-independent suite does not run all PostgreSQL-dependent tests. For exact historical source reproduction, check out `65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1` in a separate clean clone before installation. Some dependencies use version ranges rather than a full lock file.

### Authenticated local API

For an isolated synthetic demonstration, configure distinct private bearer tokens and start the memory-backed API. Do not expose the generated credentials during screen sharing or in logs.

```bash
set +x
export BIOCONSENT_STORAGE=memory
for role in SUBJECT CLIENT AUDITOR ADMIN; do
    export "BIOCONSENT_${role}_TOKEN=$(python -c 'import secrets; print(secrets.token_hex(32))')"
done
export BIOCONSENT_SUBJECT_ID=synthetic-local-demo-001
make api-demo
```

Open `http://127.0.0.1:8000/` for the browser interface or `/docs` for interactive API documentation. Authenticate with the appropriate privately configured role token. Core consent operations are accessible programmatically through `/consents`, `/consents/{id}`, `/consents/{id}/revoke`, `/verifications` and `/audit/events`. The browser is a demonstration interface, not an alternative authorization mechanism. The memory-backed configuration is not durable across process restarts.

### Containerized deployment

On a fresh authorized Linux host with Docker and Docker Compose installed, initialize a private `.env` from the [environment template](.env.example). The following example generates distinct random credentials without printing them and refuses to overwrite an existing file:

```bash
python3 - <<'PY'
import os
import secrets

keys = (
    'POSTGRES_PASSWORD', 'BIOCONSENT_DB_PASSWORD',
    'BIOCONSENT_TEST_PASSWORD', 'BIOCONSENT_SUBJECT_TOKEN',
    'BIOCONSENT_CLIENT_TOKEN', 'BIOCONSENT_AUDITOR_TOKEN',
    'BIOCONSENT_ADMIN_TOKEN',
)
fd = os.open('.env', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'w') as f:
    for key in keys:
        f.write(f'{key}={secrets.token_hex(32)}\n')
    f.write('BIOCONSENT_SUBJECT_ID=synthetic-cloud-demo-001\n')
PY
sudo docker compose build app
sudo docker compose up -d --no-build --wait --wait-timeout 180
sudo docker compose ps
curl --fail --silent --show-error http://127.0.0.1:8000/health
curl --fail --silent --show-error http://127.0.0.1:8000/system/info
```

On fresh database initialization, Compose runs the supplied SQL initialization and migrations. The expected health response is `{"status":"ok"}`, and system information should report PostgreSQL storage. The database uses a persistent volume; ordinary redeployment must not remove it.

The actual Jetstream2 deployment used the fallback `sudo env DOCKER_BUILDKIT=0 docker build -t bioconsent-app:mvp4 .` because Buildx was unavailable. The [Cloudmesh provisioning script](scripts/provision-jetstream.sh) preserves the tested infrastructure procedure and expected Cloudmesh revision. VM creation succeeded, but automated SSH verification stalled and was completed independently. The script must not be blindly repeated against an existing VM. Its configured VM name and local Cloudmesh checkout path are specific to the recorded deployment.

For authorized remote access, set `JETSTREAM_VM_IP` to the intended VM address, verify the remote SSH host identity, and use:

```bash
ssh -N -o ExitOnForwardFailure=yes \
    -L 127.0.0.1:18000:127.0.0.1:8000 \
    -i ~/.ssh/id_ed25519 "ubuntu@${JETSTREAM_VM_IP}"
```

The tunneled application is then available at `http://127.0.0.1:18000/`. The public MkDocs website is documentation, not the running application.

For the complete recorded procedure, prerequisites, database preparation and troubleshooting, refer to [cloud deployment](docs/cloud-deployment.md), [DevOps and reproducibility](docs/devops.md), and the [preserved detailed setup instructions](https://github.com/cloudmesh-ai-luc/AnieWall/blob/4d35cf42f859bdbbd26ab898266c2ce4a3130b43/README.md#6-getting-started). The condensed setup above is assembled from the existing verified components; it is not a newly executed end-to-end recreation test.

### Verification commands

| Command | Purpose and prerequisites |
| --- | --- |
| `make test` | Run the configured pytest suite |
| `bash scripts/verify-mvp3e.sh` | Complete regression and PostgreSQL integration verification; requires a prepared local restricted test database and private test password |
| `bash scripts/verify-postgres-security.sh` | Restricted database security verification; requires initialized test database |
| `python3 scripts/smoke-cloud.py` | Live application verification on the authorized demonstration VM; requires running Compose services, valid private `.env`, synthetic subject without active consent for the tested purpose, and authorized passwordless Docker inspection/restart |
| `make view` | Serve documentation locally |

The cloud smoke test changes consent state and restarts services. Do not run it against production or during a live demonstration. The local PostgreSQL wrappers require a separately prepared local test database; the Compose database is intentionally not published to the host.

## 10. Repository Organization and Documentation

```text
AnieWall/
├── assignments/    Weekly coursework, STATUS.md, reports and evidence
├── benchmarks/     Provider benchmark documentation
├── docs/           MkDocs technical documentation
├── project/        Academic report, scope decisions and presentation material
├── src/            Python application source and browser assets
├── tests/          Unit and integration tests
├── scripts/        Provisioning, verification and smoke-test scripts
├── migrations/     PostgreSQL roles, schema and grants
├── deploy/         Database initialization
├── .github/        GitHub Actions workflows
├── Dockerfile      Application image definition
├── compose.yaml    Application and database orchestration
├── .env.example    Credential-free configuration template
├── Makefile        Common development operations
├── mkdocs.yml      Documentation-site configuration
└── pyproject.toml  Python package metadata and dependencies
```

The final documentation was integrated into `main` through PR #7 and published successfully on December 9, 2026. See the [publishing workflow](https://github.com/cloudmesh-ai-luc/AnieWall/actions/runs/48433430289) and [GitHub Pages deployment](https://github.com/cloudmesh-ai-luc/AnieWall/actions/runs/48433481506).

To validate or preview the documentation locally from the current branch:

```bash
python -m mkdocs build --strict
python -m mkdocs serve -a 127.0.0.1:8001
```

The GitHub Actions workflow publishes documentation from `main`; it is not an automated cloud application deployment pipeline.

### Verified revisions and evidence

| Reference | Purpose |
| --- | --- |
| [`mvp2-verified`](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp2-verified) | Authenticated API checkpoint |
| [`mvp4-verified`](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp4-verified) | Original verified cloud deployment checkpoint |
| [`65b2f20`](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1) | Final tested application source |
| [`285203a`](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final) | Final cloud evidence archive |
| [`4d35cf4`](https://github.com/cloudmesh-ai-luc/AnieWall/tree/4d35cf42f859bdbbd26ab898266c2ce4a3130b43) | Final project integration and publication source |

Historical tags retain their original files; the active `main` branch provides the current course record. See [regression evidence](assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y/), [original cloud verification](assignments/reports/evidence/2026-12-09-biometric-mvp4/) and [final deployment evidence](assignments/reports/evidence/2026-12-09-biometric-final/).

## 11. Security, Resource Management and Remaining Activities

Credentials, private SSH keys and populated `.env` files must remain outside Git. Verification artifacts must be reviewed before publication. Use synthetic data, restricted accounts and authorized cloud resources only. Preserve required evidence and release only project-specific infrastructure once it is no longer needed.

The first credential rotation was verified; additional exposed demonstration credentials require invalidation. Remaining technical limitations include unresolved provider issues, unverified Azure lifecycle operations, complete non-interactive cloud recreation, production security hardening, high availability and disaster recovery. Instructor review of the final project and outstanding submissions remains pending.

## 12. Semester Reflection

The course work demonstrates progression from foundational virtual machine management to collaborative cloud software development, automated verification, responsible AI-assisted engineering and deployment of a working cloud-native application. A central lesson is that software correctness, infrastructure availability and operational application behavior require different forms of verification, and that engineering claims must be supported by reproducible evidence.

---

**Stephanie Wallace**  
M.S. Computer Science, Loyola University Chicago  
December 2026
