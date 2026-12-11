# Biometric Contracts: Cloud-Native Biometric Consent and Audit Platform

**Stephanie Wallace | CS 388/488 — Cloud Computing, DevOps, and AI**

**Professor Gregor von Laszewski | Loyola University Chicago | December 10, 2026**

## Project Overview

Biometric Contracts investigates how biometric consent can become an enforceable, auditable technical authorization control rather than merely a documented requirement. The implemented prototype allows subjects to grant and revoke purpose-specific consent, relying clients to verify processing permission, and auditors to examine historical decisions. It uses synthetic identities and simulated processing requests, not actual biometric samples.

## System Architecture and Security Design

```text
Browser (Subject / Relying Client / Auditor)
                  | SSH tunnel
Jetstream2 / OpenStack — Ubuntu 24.04 VM
    Docker Compose
      Uvicorn / FastAPI → Python consent engine
                  | Psycopg (restricted database role)
      PostgreSQL 17 → Persistent Docker volume
```

The HTML/CSS/JavaScript interface communicates with FastAPI, which validates bearer credentials against a server-side identity registry and enforces role-based access. The deterministic consent engine evaluates client permissions, processing purpose and current consent state, returning ALLOW or DENY with an explicit reason. PostgreSQL provides transactional consent and audit storage, advisory locking, and duplicate-active-consent prevention. Least-privilege permissions restrict audit modification and deletion by the application account. Consent withdrawal changes subsequent authorization decisions while retaining historical accountability.

## Cloud Deployment and DevOps

Cloudmesh provisioned an Ubuntu 24.04 Jetstream2 VM (2 vCPUs, 6 GiB RAM, 20 GB storage). Docker Compose manages separate application and database containers with health checks and persistent storage. The application is accessible through SSH port forwarding; the database has no published host port. VM creation and connectivity were independently confirmed after automated SSH verification stalled.

Development used Git branches, pull requests, Makefiles, pytest and verification scripts. MkDocs documentation is published through GitHub Actions and GitHub Pages. Cline (Gemma 4) and ChatGPT assisted engineering; no LLM participates in runtime authorization.

## Verified Outcomes and Scope

The final implementation recorded **101 passing automated tests, 16 database security checks and 21 live cloud smoke checks**. Restart tests verified persistence of consent, revocation and audit history. The December 10 browser rehearsal provided supplementary visual evidence of authorization, denial, withdrawal and audit retrieval.

The project establishes a verified single-cloud foundation for future distributed biometric consent enforcement; production deployment, multicloud operation and enforcement by independent processors remain outside its current scope.

[Full project report](project/project.md) · [Published documentation](https://cloudmesh-ai-luc.github.io/AnieWall/) · [Source code](../src/biometric_consent/) · [Visual evidence](../assignments/reports/evidence/2026-12-10-biometric-visual-evidence/)