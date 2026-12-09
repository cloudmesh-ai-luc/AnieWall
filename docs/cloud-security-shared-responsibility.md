# Cloud Security — Shared Responsibility and Technical Controls

## Cloud-Native Biometric Consent and Audit Platform

**Project:** Biometric Contracts  
**Author:** Stephanie Wallace  
**Institution:** Loyola University Chicago  
**Last Updated:** December 9, 2026

**Related Courses:**

- CS 388/488 — Cloud Computing, DevOps, and AI
- COMP 301/401 — Computer Security

**Academic Reference:**

Abuhamad, M. (2026). *Chapter 10: Cloud Security.*
Week 10 lecture slides, COMP 301/401 — Introduction
to Security, Loyola University Chicago.

- Slide 61: Cloud Security — Resource Security Controls.
- Slide 63: Cloud Responsibility Matrix.

Source: Dr_Abuhamad_Week_10.pdf
(University course material; no public URL available).

**Supporting Technical References:**

- [AWS Shared Responsibility Model](https://aws.amazon.com/compliance/shared-responsibility-model/)
- [OpenStack Networking and Security Groups](https://docs.openstack.org/newton/networking-guide/intro-os-networking.html)

The AWS reference illustrates general cloud shared-responsibility
principles. The implemented application is deployed on Jetstream2,
not AWS.

---

## 1. Introduction

The Cloud-Native Biometric Consent and Audit Platform provides a practical demonstration of cloud security principles through a functioning application deployed on Jetstream2.

The project connects theoretical cloud security concepts with infrastructure provisioning, containerized application deployment, authentication, authorization, persistent storage, database security, and reproducible technical verification.

A central architectural principle is that deploying an application on cloud infrastructure does not transfer responsibility for application security to the cloud provider.

The infrastructure provider supplies computing and networking capabilities, while the application developer remains responsible for the security of custom application logic, consent authorization, database configuration, and sensitive information handling.

This document applies the cloud shared-responsibility model to the implemented Biometric Contracts prototype.

---

## 2. Classroom Foundation

Professor Abuhamad's Week 10 Cloud Security lecture introduced the division of security responsibilities between cloud service providers, application developers, and customers.

Slide 63 distinguishes responsibilities across three principal cloud service models:

- Infrastructure as a Service (IaaS).
- Platform as a Service (PaaS).
- Software as a Service (SaaS).

Slide 61 discusses security groups as mechanisms for controlling network traffic within cloud infrastructure.

These concepts provide the foundation for understanding how infrastructure security and application security interact within the Biometric Contracts architecture.

The following sections apply those classroom concepts to the final implementation rather than treating the original lecture diagrams as deployment-specific configurations.

---

## 3. Cloud Service Model

### 3.1 Infrastructure as a Service

The Biometric Contracts application is deployed on a Jetstream2 OpenStack virtual machine.

This deployment follows the Infrastructure as a Service model.

Jetstream2 provides the underlying virtualized infrastructure, while the project developer configures and manages the guest operating system, application services, container environment, database, and application-specific security controls.

### 3.2 Comparison of Cloud Service Models

| Responsibility | IaaS | PaaS | SaaS |
| --- | --- | --- | --- |
| Physical infrastructure | Provider | Provider | Provider |
| Virtualization | Provider | Provider | Provider |
| Guest operating system | Customer | Typically provider-managed | Provider |
| Application runtime | Customer | Typically provider-managed | Provider |
| Custom application logic | Customer | Customer | Service provider |
| Application configuration | Customer | Customer | Shared |
| User access management | Shared | Shared | Shared |
| Data governance | Customer | Shared | Shared |

This table provides a general conceptual comparison. Exact responsibilities depend on the service, deployment configuration, and applicable agreements.

The Biometric Contracts implementation follows the IaaS model because the developer directly manages the virtual machine's application environment.

### 3.3 Why IaaS Was Selected

Jetstream2 provides an environment in which the project developer can demonstrate:

- Cloud infrastructure provisioning.
- Guest operating system access.
- Container installation and execution.
- Application deployment.
- Network exposure configuration.
- Database initialization.
- Security policy enforcement.
- Live cloud testing.
- Infrastructure troubleshooting.

This approach supports the technical objectives of the Cloud Computing and DevOps course while providing a practical environment for applying cloud security concepts.

---

## 4. Implemented Shared-Responsibility Architecture

The final project separates cloud infrastructure, application services, database security, and user responsibilities.

```mermaid
flowchart TB

    subgraph PROVIDER["Cloud Infrastructure Provider"]

        HARDWARE["Physical Hardware"]
        NETWORK["Physical and Virtual Networking"]
        OPENSTACK["OpenStack Infrastructure"]

        HARDWARE --> OPENSTACK
        NETWORK --> OPENSTACK

    end

    subgraph DEVELOPER["Application Developer Responsibilities"]

        VM["Ubuntu Virtual Machine"]
        DOCKER["Docker and Docker Compose"]
        APP["FastAPI Application"]
        POLICY["Deterministic Consent Engine"]
        DB[("PostgreSQL")]
        SECURITY["Authentication and Authorization"]
        AUDIT[("Restricted Audit Records")]

        VM --> DOCKER
        DOCKER --> APP
        APP --> SECURITY
        SECURITY --> POLICY
        POLICY --> DB
        DB --> AUDIT

    end

    subgraph USERS["Application Users"]

        SUBJECT["Data Subject"]
        CLIENT["Relying Client"]
        AUDITOR["Auditor"]

    end

    OPENSTACK -->|"Provides virtual infrastructure"| VM

    SUBJECT --> APP
    CLIENT --> APP
    AUDITOR --> APP

    classDef provider fill:#eeeaf5,stroke:#75618f,color:#302344
    classDef application fill:#dceaf5,stroke:#35658c,color:#172d43
    classDef storage fill:#e0eee7,stroke:#39765c,color:#173b2b

    class HARDWARE,NETWORK,OPENSTACK provider
    class VM,DOCKER,APP,POLICY,SECURITY application
    class DB,AUDIT storage
```

The cloud provider enables infrastructure execution.

The application developer remains responsible for implementing and validating the security behavior of the consent-management application.

---

## 5. Cloud Shared-Responsibility Matrix

| Security Area | Jetstream2 Infrastructure Provider | Application Developer | Application Users |
| --- | --- | --- | --- |
| Physical infrastructure | Operates underlying infrastructure | No direct control | No direct control |
| Virtualization | Provides virtual computing capabilities | Selects and provisions resources | No direct control |
| Guest operating system | Provides infrastructure support | Configures and maintains Ubuntu | No direct control |
| Container environment | Provides computing resources | Configures Docker and Compose | No direct control |
| Network security | Provides networking mechanisms | Restricts application exposure | Uses authorized access channels |
| Infrastructure identity | Provides cloud-account access mechanisms | Protects cloud and SSH credentials | No direct control |
| Application authentication | Does not define custom application users | Implements trusted identity mapping | Protects assigned credentials |
| Application authorization | Does not define custom consent policies | Implements roles and authorization rules | Operates within assigned permissions |
| Database security | Provides infrastructure resources | Configures database roles and restrictions | Accesses data through authorized interfaces |
| Consent management | Not an infrastructure responsibility | Implements consent lifecycle enforcement | Subject grants or withdraws consent |
| Audit protection | Provides infrastructure capabilities | Implements restricted audit storage | Auditor reviews permitted records |
| Secrets management | May provide supporting services | Protects project credentials | Protects personal authentication credentials |
| Backup and recovery | Provides possible supporting capabilities | Designs and validates application recovery | No direct control |
| Regulatory compliance | Responsible for applicable provider obligations | Responsible for application-specific obligations | Responsibilities depend on role and context |

The matrix represents the architectural division of responsibilities in this project.

It is not a contractual statement of every Jetstream2 service obligation.

---

## 6. Security Groups and Network Boundaries

### 6.1 Classroom Concept

Cloud security groups control permitted network traffic to and from cloud resources.

They operate at the infrastructure networking layer.

Security groups can restrict access by protocol, port, and source or destination according to the capabilities and configuration of the cloud environment.

However, network-level access control cannot determine whether a biometric-processing operation is authorized by a data subject.

A request that passes a network firewall must still satisfy the application's authentication and consent policies.

### 6.2 Implemented Network Architecture

The Biometric Contracts application reduces network exposure through:

- SSH-based access to the cloud virtual machine.
- SSH local port forwarding.
- Loopback-only application port publication.
- Internal Docker service communication.
- No externally published PostgreSQL host port.

```mermaid
flowchart TB

    USER["Authorized Local User"]

    BROWSER["Browser<br/>127.0.0.1:18000"]

    TUNNEL["Encrypted SSH Tunnel"]

    subgraph CLOUD["Jetstream2 Virtual Machine"]

        SSH["SSH Service"]

        LOOPBACK["Host Loopback<br/>127.0.0.1:8000"]

        subgraph NETWORK["Docker Compose Network"]

            APP["FastAPI Application"]

            DB[("PostgreSQL<br/>Internal Port 5432")]

        end

        SSH --> LOOPBACK
        LOOPBACK --> APP
        APP --> DB

    end

    USER --> BROWSER
    BROWSER --> TUNNEL
    TUNNEL --> SSH

    PUBLIC["Direct External Application Request"]

    BLOCK["Application Port Not Publicly Published"]

    PUBLIC --> BLOCK

    classDef protected fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f

    class TUNNEL,APP,DB protected
    class BLOCK denied
```

### 6.3 Application Port Configuration

The Docker Compose configuration restricts the application host port to the virtual machine's loopback interface.

```yaml
ports:
  - "127.0.0.1:8000:8000"
```

The browser accesses the service through an SSH tunnel rather than directly connecting to a publicly exposed application port.

### 6.4 Database Network Configuration

The PostgreSQL service communicates with the application through the internal Docker Compose network.

Its database port is not published to an external host port.

This reduces unnecessary network exposure but does not prevent access by every privileged host administrator.

### 6.5 Network Security Limitations

The project demonstrates restricted application and database port publication.

A comprehensive audit of the effective OpenStack security-group rules and external firewall behavior has not been independently documented as part of the final verification suite.

Therefore, the implemented network exposure controls must be distinguished from a complete infrastructure firewall assessment.

---

## 7. Infrastructure Access Versus Application Authorization

Infrastructure access and application authorization represent separate security boundaries.

A user who can access a cloud virtual machine does not automatically possess legitimate application-level permission to grant biometric consent.

Similarly, a relying client that can reach an application endpoint is not automatically permitted to process biometric information.

```mermaid
flowchart TD

    REQUEST["Incoming Application Request"]

    NETWORK{"Network Access Available?"}

    NETWORKDENY["Connection Unavailable"]

    AUTH{"Authenticated Identity?"}

    AUTHDENY["HTTP 401"]

    ROLE{"Authorized Application Role?"}

    ROLEDENY["HTTP 403"]

    CONSENT{"Applicable Active Consent?"}

    CONSENTDENY["DENY"]

    ALLOW["ALLOW"]

    REQUEST --> NETWORK

    NETWORK -->|"No"| NETWORKDENY
    NETWORK -->|"Yes"| AUTH

    AUTH -->|"No"| AUTHDENY
    AUTH -->|"Yes"| ROLE

    ROLE -->|"No"| ROLEDENY
    ROLE -->|"Yes"| CONSENT

    CONSENT -->|"No"| CONSENTDENY
    CONSENT -->|"Yes"| ALLOW

    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f
    classDef allowed fill:#e0eee7,stroke:#39765c,color:#173b2b

    class NETWORKDENY,AUTHDENY,ROLEDENY,CONSENTDENY denied
    class ALLOW allowed
```

The diagram illustrates a biometric-processing verification request.

Other application operations, such as granting or revoking consent, use their own role and ownership requirements.

The security boundaries answer different questions:

| Security Layer | Question |
| --- | --- |
| Network security | Can the request reach the application? |
| Authentication | Who is making the request? |
| Role-based authorization | Is this actor permitted to perform the operation? |
| Consent policy | Has the subject authorized this processing purpose? |
| Persistence security | Can stored records be accessed or modified appropriately? |
| Auditability | Can the operation and its outcome be reconstructed? |

Passing one security boundary does not eliminate the requirements of subsequent boundaries.

---

## 8. Application of Cloud Security Principles

### 8.1 Defense in Depth

The system does not rely on one security mechanism.

It combines network restrictions, authentication, application authorization, deterministic consent policy, database privileges, and transactional integrity.

If a request reaches the application, it must still satisfy the relevant security policies.

### 8.2 Least Privilege

Least privilege limits actors and services to the permissions required for their responsibilities.

The implementation applies least privilege through:

- Restricted PostgreSQL application roles.
- Separate application and test databases.
- Restricted consent modification privileges.
- Read-and-append audit permissions.
- Non-root application container execution.
- Role-specific application operations.

### 8.3 Separation of Duties

The application separates the responsibilities of subjects, relying clients, auditors, and application administrators.

| Actor | Authorized Responsibility |
| --- | --- |
| Subject | Grant, inspect, and revoke own consent |
| Relying client | Verify permission for registered purposes |
| Auditor | Retrieve authorized audit records |
| Application administrator | Administrative identity without consent-override privileges |
| Database owner | Privileged database ownership and maintenance |
| Infrastructure administrator | Virtual machine and infrastructure management |

Application roles and infrastructure privileges are not interchangeable.

### 8.4 Default-Deny Authorization

The consent engine denies processing unless the required authorization conditions are satisfied.

A relying client must be registered, permitted to request the specific purpose, and supported by an applicable active consent record.

### 8.5 Data Minimization

The prototype operates using synthetic identifiers and simulated biometric-processing requests.

No actual biometric images or templates are stored.

This limits the sensitive information required to demonstrate the system's architectural behavior.

---

## 9. Confidentiality, Integrity, and Availability

The project applies the confidentiality, integrity, and availability principles of information security.

```mermaid
flowchart TB

    CIA["Information Security Objectives"]

    C["Confidentiality"]
    I["Integrity"]
    A["Availability"]

    CIA --> C
    CIA --> I
    CIA --> A

    C --> C1["Authentication"]
    C --> C2["Restricted Network Exposure"]
    C --> C3["Least-Privilege Access"]

    I --> I1["Database Constraints"]
    I --> I2["Transactional Consistency"]
    I --> I3["Restricted Audit Modification"]

    A --> A1["Container Health Checks"]
    A --> A2["Persistent Database Volume"]
    A --> A3["Restart Persistence Verification"]
```

### 9.1 Confidentiality

The project supports confidentiality through:

- Trusted authentication.
- Role-based application access.
- Restricted database privileges.
- Limited network exposure.
- SSH-tunneled access.
- Synthetic data minimization.

Comprehensive encryption at rest and end-to-end TLS remain unverified production requirements.

### 9.2 Integrity

The project supports integrity through:

- Deterministic authorization rules.
- Transactional consent and audit recording.
- Duplicate active consent prevention.
- Protected revocation timestamps.
- Restricted audit modification.
- Automated security verification.

### 9.3 Availability

The project supports basic operational availability through:

- Application health checks.
- PostgreSQL health checks.
- Persistent storage.
- Independent container lifecycle management.
- Verified application and database restart persistence.

These mechanisms do not establish high availability, automatic failover, or disaster recovery following complete infrastructure loss.

---

## 10. Administrator Misuse

Professor Gregor raised an important concern regarding whether administrators could exploit privileged access to override biometric consent or obtain sensitive biometric information.

The implemented architecture distinguishes application administrators from fully privileged infrastructure administrators.

### 10.1 Application Administrator Restrictions

The application administrator role cannot:

- Grant consent on behalf of another subject.
- Revoke another subject's consent.
- Override a denied authorization decision.
- Retrieve restricted audit records.

The live cloud smoke test verified administrator override rejection and administrator audit-access rejection.

It also verified that the denied administrator operation did not modify the existing consent state.

### 10.2 Database Administrator Boundary

The restricted application database role can perform only explicitly granted operations.

It cannot modify or delete existing audit records, delete consent records, truncate protected tables, or assume the database owner role.

However, PostgreSQL superusers possess privileges outside those restrictions.

### 10.3 Infrastructure Administrator Boundary

A fully privileged infrastructure administrator may have access to:

- Guest operating system configuration.
- Docker administration.
- Application environment configuration.
- Application source files.
- Database volumes.
- Infrastructure credentials.

Therefore, application-level controls cannot guarantee protection against every possible action by a fully privileged infrastructure administrator.

### 10.4 Architectural Trust Boundary

```mermaid
flowchart TB

    APPADMIN["Application Administrator"]

    API["Application API"]

    DENY["Unauthorized Consent Override Rejected"]

    INFRAADMIN["Privileged Infrastructure Administrator"]

    HOST["VM and Docker Host"]

    SUPERUSER["PostgreSQL Superuser"]

    DATA[("Database and Persistent Storage")]

    APPADMIN --> API
    API --> DENY

    INFRAADMIN -.->|"Privileged infrastructure access"| HOST
    HOST -.-> DATA

    SUPERUSER -.->|"Privileged database access"| DATA

    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f
    classDef warning fill:#fff0d9,stroke:#a47735,color:#5d411b

    class DENY denied
    class INFRAADMIN,HOST,SUPERUSER warning
```

The application prevents unauthorized administrative operations within its authorization boundary.

The infrastructure and database superuser trust boundaries remain explicit limitations.

This distinction is central to the broader Biometric Contracts research.

---

## 11. Database Security as a Developer Responsibility

Jetstream2 supplies the infrastructure on which PostgreSQL operates.

The project developer remains responsible for configuring the database schema, roles, privileges, authentication, and transactional behavior.

### 11.1 Implemented Database Controls

| Control | Implementation |
| --- | --- |
| Restricted application identity | `bioconsent_app` |
| Restricted verification identity | `bioconsent_test_app` |
| Separate database ownership | `bioconsent_owner` |
| Duplicate active consent prevention | Partial unique index |
| Revocation integrity | PostgreSQL trigger |
| Transactional consistency | Explicit PostgreSQL transactions |
| Concurrency coordination | Advisory transaction locks |
| Audit protection | Restricted database grants |
| Persistent storage | Named Docker volume |

### 11.2 Database Access Restrictions

The application database role can read and append audit records.

It cannot update, delete, or truncate existing audit records.

Consent updates are restricted to the revocation timestamp and remain subject to database safeguards.

These controls demonstrate that securing a database involves more than deploying it within a cloud environment.

### 11.3 Database Verification

Sixteen live PostgreSQL security checks passed in the Jetstream2 deployment.

The checks verified restricted privileges, duplicate consent protection, revocation integrity, unauthorized role assumption, and rollback of synthetic test records.

The results demonstrate the enforcement of restrictions against the tested database role.

They do not establish protection against all privileged database administrators.

---

## 12. Consent Governance as an Application Security Responsibility

A cloud infrastructure provider does not determine whether a particular biometric-processing purpose has been authorized by an individual.

That responsibility belongs to the application and its associated governance mechanisms.

### 12.1 Consent Enforcement

```mermaid
sequenceDiagram

    participant S as Data Subject
    participant C as Relying Client
    participant A as Consent Application
    participant DB as PostgreSQL

    S->>A: Grant account authentication
    A->>DB: Commit consent and audit record
    A-->>S: Consent active

    C->>A: Verify account authentication
    A->>DB: Evaluate current consent
    A-->>C: ALLOW

    C->>A: Verify advertising
    A-->>C: DENY

    S->>A: Revoke consent
    A->>DB: Commit revocation and audit record

    C->>A: Verify account authentication
    A->>DB: Evaluate revoked consent
    A-->>C: DENY
```

The authorization and denial decisions are recorded through the application's audit mechanism.

### 12.2 Infrastructure Security Is Not Consent Authorization

An operational virtual machine, permitted network connection, and authenticated cloud account do not establish biometric-processing authorization.

The application must independently evaluate:

- Actor identity.
- Application role.
- Registered processing purpose.
- Subject ownership where applicable.
- Current consent state.
- Revocation status.

These requirements represent application-specific security logic.

---

## 13. Artificial Intelligence and Cloud Security

Artificial intelligence supported the development, debugging, testing, and documentation of the project.

The application does not rely on an LLM to authorize biometric processing.

### 13.1 AI-Assisted Development

Cline, Gemma 4, and ChatGPT supported:

- Architectural analysis.
- Implementation suggestions.
- Technical troubleshooting.
- Security test preparation.
- Documentation refinement.

Model-generated suggestions were independently reviewed and tested.

### 13.2 Security-Sensitive AI Boundary

```mermaid
flowchart LR

    LLM["LLM-Assisted Suggestions"]

    REVIEW["Human Technical Review"]

    TEST["Independent Security Testing"]

    CODE["Verified Implementation"]

    ENGINE["Deterministic Authorization"]

    LLM --> REVIEW
    REVIEW --> TEST
    TEST --> CODE
    CODE --> ENGINE
```

The LLM contributes to the development process.

It does not participate in runtime consent authorization.

### 13.3 AI Security Responsibilities

The application developer remains responsible for evaluating the correctness and security of AI-generated code.

Using an LLM does not transfer software security responsibility to the model or its provider.

The project demonstrates responsible AI-assisted engineering through explicit requirements, independent testing, correction of unsuitable suggestions, and transparent documentation.

---

## 14. Cloud Security Verification

The project combines automated software verification and live cloud testing.

### 14.1 Verification Results

| Verification Category | Result |
| --- | --- |
| Automated regression and integration tests | 101 passed |
| Live PostgreSQL security checks | 16 passed |
| Final live cloud application smoke checks | 21 passed |
| Administrator override rejection | Verified |
| Restricted audit access | Verified |
| Application restart persistence | Verified |
| Database restart persistence | Verified |
| Revocation timestamp preservation | Verified |
| Initial credential invalidation | Verified |

### 14.2 Negative Security Testing

Negative testing establishes whether the system rejects operations that should not be permitted.

| Attempted Operation | Expected Security Behavior | Result |
| --- | --- | --- |
| Grant consent without authentication | HTTP 401 | PASS |
| Request an unauthorized processing purpose | DENY | PASS |
| Override consent as administrator | Rejected | PASS |
| Retrieve audit history as administrator | Rejected | PASS |
| Create duplicate active consent | Rejected | PASS |
| Modify protected subject identity | Rejected | PASS |
| Delete existing audit records | Rejected | PASS |
| Reactivate revoked consent | Rejected | PASS |
| Modify original revocation timestamp | Rejected | PASS |
| Assume the database owner role | Rejected | PASS |

### 14.3 Cloud Persistence Verification

The live application smoke test confirmed that:

- Active consent survived an application container restart.
- Revoked consent survived a PostgreSQL restart.
- Original audit history remained available.
- Original revocation timestamps remained unchanged.

The final smoke test completed all 21 checks in 5.77 seconds with exit code 0.

These results establish the tested restart-persistence behavior.

They do not establish disaster recovery, production availability, or comprehensive penetration-test coverage.

### 14.4 Verification Evidence

- [Automated regression and integration evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y)
- [Live PostgreSQL security evidence](https://github.com/cloudmesh-ai-luc/AnieWall/blob/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4/bioconsent-evidence/cloud-postgres-security.txt)
- [Final live cloud smoke-test evidence](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/smoke-cloud.txt)
- [Final deployment evidence archive](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

---

## 15. Connection Between Cloud Computing and Computer Security

The Biometric Contracts project demonstrates the relationship between infrastructure management and application security.

| Cloud Computing Concept | Computer Security Application |
| --- | --- |
| OpenStack virtual machines | Infrastructure trust boundary |
| Cloudmesh provisioning | Repeatable infrastructure management |
| SSH access | Protected remote administration |
| Docker containers | Service separation and reduced application privileges |
| Docker Compose networking | Restricted service exposure |
| FastAPI | Authentication and authorization boundary |
| PostgreSQL | Data integrity and least-privilege access |
| Persistent volumes | Restart persistence |
| Automated testing | Verification of security behavior |
| Live smoke testing | Validation of deployed security controls |
| Git and GitHub | Source traceability and reproducibility |
| MkDocs | Technical security documentation |
| AI-assisted engineering | Independent validation of generated suggestions |

This relationship establishes that cloud computing provides the execution environment, while computer security determines how that environment and its applications should protect information and enforce authorized behavior.

---

## 16. Production Security Requirements and Future Work

The current implementation is an educational prototype rather than a production biometric platform.

Additional security requirements include:

| Security Requirement | Current Status |
| --- | --- |
| Production identity management | Not implemented |
| Multi-factor authentication | Not implemented |
| Managed secrets infrastructure | Not implemented |
| Public HTTPS deployment | Not implemented |
| Comprehensive database TLS | Not verified |
| Encryption at rest | Not independently verified |
| Complete security-group assessment | Not independently documented |
| Cryptographic audit immutability | Not implemented |
| Infrastructure administrator resistance | Not fully implemented |
| Independent penetration testing | Not performed |
| Backup restoration | Not verified |
| Disaster recovery | Not verified |
| Distributed revocation propagation | Future research |
| Regulatory compliance certification | Not established |

These limitations provide explicit boundaries for interpreting the current verification results.

They also establish future research opportunities for secure and distributed biometric consent governance.

---

## 17. Relationship to the Biometric Contracts Research

The broader Biometric Contracts research investigates how consent can remain enforceable and auditable throughout the biometric data lifecycle.

Future distributed implementations may involve separate cloud infrastructure components for:

- Consent governance.
- Identity management.
- Authorization verification.
- Biometric processing.
- Protected biometric storage.
- Revocation propagation.
- Independent audit services.

Such an architecture would require clearly defined security responsibilities across each participating service and infrastructure provider.

The current Jetstream2 implementation establishes a working foundation for investigating these relationships.

It does not yet distribute biometric-processing and consent-governance responsibilities across independent cloud environments.

---

## 18. Conclusion

The Cloud-Native Biometric Consent and Audit Platform demonstrates the practical application of cloud shared responsibility.

Jetstream2 provides the virtualized infrastructure necessary to execute the application.

The application developer remains responsible for authentication, authorization, consent governance, database security, credential management, container configuration, and technical verification.

The implementation integrates defense in depth, least privilege, separation of duties, transactional integrity, default-deny authorization, restricted network exposure, and structured auditability.

The project also explicitly distinguishes application administrators from fully privileged infrastructure administrators, acknowledging that application-level security does not eliminate the broader infrastructure trust requirement.

Through automated tests, database security checks, live cloud smoke testing, and reproducible documentation, the project connects the theoretical principles of Computer Security with the practical implementation of Cloud Computing and DevOps.

These capabilities establish a foundation for continued research into enforceable biometric consent, distributed cloud architectures, and stronger administrative accountability.

---

## Related Documentation

- [Complete Project Report](project/project.md)
- [System Architecture](architecture.md)
- [Security and Privacy Architecture](security.md)
- [Jetstream2 Documentation](https://docs.jetstream-cloud.org/)
- [Cloudmesh VM Framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)
- [Cloud Computing Course Resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/)

---

**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago  
December 2026
