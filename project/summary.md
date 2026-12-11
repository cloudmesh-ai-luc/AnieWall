# Biometric Contracts: Cloud‑Native Biometric Consent and Audit Platform
**Author:** Stephanie Wallace
**Supervisor:** Gregor von Laszewski
**Keywords:** Biometric Consent, Cloud‑Native, FastAPI, PostgreSQL, DevOps, AI‑assisted Engineering

## Project Overview
The project builds a prototype that makes biometric consent an executable, auditable technical control rather than a static administrative requirement.  It provides a FastAPI service that lets subjects grant or revoke purpose‑specific consent, enables relying clients to query authorization decisions, and records every operation in a PostgreSQL audit log.  Synthetic identities are used throughout, so no real biometric data are processed.

## Cloud Computing
The platform runs on a single Jetstream2 OpenStack virtual machine (Ubuntu 24.04, ≈2 vCPUs, 6 GiB RAM, 20 GB storage).  Docker Compose orchestrates the FastAPI application container and a PostgreSQL 17 container, both accessed locally via an SSH tunnel that forwards the application port (8000) to the developer’s workstation.  This design offers isolated services, persistent storage through a Docker volume, and a reproducible single‑cloud deployment.

## DevOps
Source code is managed in a GitHub repository with feature branches, pull‑request reviews, and a Makefile‑driven CI workflow.  Automated verification includes 101 pytest unit‑integration tests, 16 database‑security checks, and 21 live‑cloud smoke tests.  Documentation is generated with MkDocs and published via GitHub Pages.  Cloudmesh automates VM provisioning, while Docker and Docker Compose ensure consistent container builds across environments.

## AI
Artificial‑intelligence tools (Cline, Gemma 4, ChatGPT) were employed during design, code review, test preparation, and documentation, but no LLM participates in runtime consent evaluation.  The authorization engine is entirely deterministic, ensuring that decisions are reproducible and independently verifiable.

## Cross‑Domain Integration
The solution intertwines cloud provisioning (Cloudmesh + Jetstream2), DevOps practices (Git, CI, Docker, MkDocs), and AI‑assisted engineering to deliver a cohesive platform.  The FastAPI service, PostgreSQL backend, and container orchestration are built, verified, and deployed through a single pipeline that spans infrastructure, application, and documentation layers.

## References
- Repository URL: [https://github.com/cloudmesh-ai-luc/AnieWall](https://github.com/cloudmesh-ai-luc/AnieWall)  
- Report URL: [https://github.com/cloudmesh-ai-luc/AnieWall/blob/main/project/project.md](https://github.com/cloudmesh-ai-luc/AnieWall/blob/main/project/project.md)  
- Documentation/Manual URL: [https://cloudmesh-ai-luc.github.io/AnieWall/](https://cloudmesh-ai-luc.github.io/AnieWall/)