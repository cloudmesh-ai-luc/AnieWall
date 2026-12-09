# Biometric Contracts

## Cloud-Native Biometric Consent and Audit Platform

**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago

**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Instructor:** Professor Gregor von Laszewski  
**Semester:** Fall 2026

---

## Project Overview

How can biometric consent be transformed from a documented
administrative requirement into an enforceable and auditable
technical authorization control?

The Biometric Contracts project addresses this question
through a functioning cloud-native application that integrates
deterministic consent enforcement, authenticated application
interfaces, transactional persistence, and restricted audit
storage.

The application is deployed on Jetstream2 using Cloudmesh,
Docker Compose, FastAPI, and PostgreSQL.

[Read the Project Report](project/project.md){ .md-button .md-button--primary }
[View Source Code](https://github.com/cloudmesh-ai-luc/AnieWall){ .md-button }

---

## System Architecture

```mermaid
flowchart TB

    USER["Subject / Relying Client / Auditor"]

    UI["Operational Browser Interface"]

    SSH["SSH Tunnel"]

    subgraph CLOUD["Jetstream2 OpenStack VM"]

        subgraph COMPOSE["Docker Compose"]

            API["Authenticated FastAPI"]

            ENGINE["Deterministic Consent Engine"]

            DB[("PostgreSQL")]

            API --> ENGINE
            ENGINE --> DB

        end

        VOLUME[("Persistent Database Volume")]

        DB --> VOLUME

    end

    CMX["Cloudmesh Infrastructure Management"]

    USER --> UI
    UI --> SSH
    SSH --> API

    CMX -.->|"Infrastructure provisioning"| CLOUD
```

The architecture separates infrastructure management,
application authorization, and persistent data storage.

[Explore the System Architecture](architecture.md)

---

## Core Capabilities

<div class="grid cards" markdown>

-   **Consent Management**

    ---

    Authenticated consent creation, ownership enforcement,
    purpose limitation, and revocation.

-   **Deterministic Authorization**

    ---

    Processing requests receive explicit ALLOW or DENY
    decisions based on current consent state.

-   **Persistent Auditability**

    ---

    PostgreSQL transactions preserve consent state and
    audit history across service restarts.

-   **Cloud Deployment**

    ---

    Cloudmesh infrastructure provisioning and Docker
    Compose application deployment on Jetstream2.

-   **Security and Privacy**

    ---

    Restricted database privileges, administrative
    access controls, and synthetic demonstration data.

-   **Reproducible Engineering**

    ---

    Version-controlled source code, automated testing,
    preserved scripts, and live cloud verification.

</div>

---

## Application of Course Concepts

| Course Area | Technical Implementation |
| --- | --- |
| Cloud Computing | Jetstream2, OpenStack, Cloudmesh, and virtual infrastructure |
| DevOps | Git, GitHub, Docker, Docker Compose, and automated verification |
| Artificial Intelligence | Cline, Gemma 4, and ChatGPT-assisted engineering |
| Cloud Security | Authentication, authorization, least privilege, and audit protection |

Artificial intelligence supports the development process.

The runtime authorization mechanism remains deterministic
and independent of LLM inference.

---

## Technical Documentation

<div class="grid cards" markdown>

-   **[Project Report](project/project.md)**

    ---

    Research motivation, implemented system, technical
    contribution, limitations, and verification appendix.

-   **[Architecture](architecture.md)**

    ---

    Application components, storage architecture,
    authorization flow, and deployment boundaries.

-   **[Security and Privacy](security.md)**

    ---

    Authentication, authorization, database protections,
    administrator misuse, and security limitations.

-   **[Cloud Deployment](cloud-deployment.md)**

    ---

    Infrastructure provisioning, container deployment,
    SSH connectivity, and operational verification.

-   **[DevOps and Reproducibility](devops.md)**

    ---

    Development workflow, automation scripts, testing,
    and evidence management.

-   **[Cloud Shared Responsibility](cloud-security-shared-responsibility.md)**

    ---

    Application of cloud security principles to the
    implemented Jetstream2 environment.

</div>

---

## Technical Verification

The implemented application was independently verified
through automated regression and integration tests,
live PostgreSQL security checks, and live Jetstream2
application smoke testing.

The verification also established persistence of consent
state and audit history across application and database
restarts.

Detailed numerical results and supporting evidence are
available in:

[Appendix A — Verified Results and Evidence](project/project.md#appendix-a-verified-results-and-evidence)

---

## Course Contributions

The individual Biometric Contracts project is distinct
from the collaborative Cloudmesh provider-development
assignments.

Additional coursework includes VM lifecycle testing,
SSH authentication, provider troubleshooting, regression
testing, and contributions to the shared Cloudmesh framework.

- [Shared Cloudmesh Contributions](contributions.md)
- [Weekly Assignment Status](https://github.com/cloudmesh-ai-luc/AnieWall/blob/main/assignments/STATUS.md)
- [Course Assignment Index](https://github.com/cloudmesh-ai-luc/AnieWall/blob/main/assignments/README.md)
- [Cloudmesh AI VM Framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)

---

## Project Scope

The implemented system is a verified single-cloud
educational prototype.

All demonstration identifiers are synthetic. No actual
biometric samples or templates are stored.

The project establishes a technical foundation for
continued research into distributed biometric consent
enforcement and accountable data governance.

It does not claim production readiness, comprehensive
regulatory compliance, or complete protection against
fully privileged infrastructure administrators.

---

## Repository and Reproducibility

- [Project Source Repository](https://github.com/cloudmesh-ai-luc/AnieWall)
- [Installation and Reproduction Instructions](https://github.com/cloudmesh-ai-luc/AnieWall/blob/main/README.md)
- [Verified Application Revision](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1)
- [Final Cloud Verification Evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

---

**Stephanie Wallace**  
Loyola University Chicago  
December 2026
