# System Architecture

## Cloud-Native Biometric Consent and Audit Platform

**Project:** Biometric Contracts  
**Author:** Stephanie Wallace  
**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Institution:** Loyola University Chicago  
**Last Updated:** December 9, 2026

---

## 1. Architecture Overview

The Cloud-Native Biometric Consent and Audit Platform implements biometric consent as a deterministic, enforceable, and auditable authorization control.

The architecture separates user interaction, authentication, consent enforcement, persistent storage, and cloud infrastructure.

The implemented system operates on a Jetstream2 OpenStack virtual machine provisioned using Cloudmesh. Docker Compose coordinates the application and PostgreSQL database as separate containerized services.

The platform uses synthetic identities and simulated biometric-processing requests. No actual biometric samples or templates are stored.

### 1.1 Complete System Architecture

```mermaid
flowchart TB

    subgraph LOCAL["Local Client Environment"]
        SUBJECT["Data Subject"]
        CLIENT["Relying Client"]
        AUDITOR["Auditor"]
        BROWSER["Role-Based Browser Interface<br/>127.0.0.1:18000"]

        SUBJECT --> BROWSER
        CLIENT --> BROWSER
        AUDITOR --> BROWSER
    end

    TUNNEL["Encrypted SSH Tunnel"]

    subgraph CLOUD["Jetstream2 — OpenStack Cloud"]

        subgraph VM["Ubuntu 24.04 Virtual Machine"]

            HOST["VM Loopback<br/>127.0.0.1:8000"]

            subgraph APP["Application Container"]

                WEB["HTML / CSS / JavaScript"]
                API["FastAPI Authentication Boundary"]
                RBAC["Trusted Identity and Role Enforcement"]
                ENGINE["Deterministic Consent Engine"]
                STORAGE["Transactional Storage Interface"]
                DRIVER["PostgreSQL Storage Adapter<br/>Psycopg"]

                WEB --> API
                API --> RBAC
                RBAC --> ENGINE
                ENGINE --> STORAGE
                STORAGE --> DRIVER

            end

            subgraph DB["PostgreSQL 17 Container"]

                DATABASE["bioconsent_dev"]
                CONSENT[("Consent Records")]
                AUDIT[("Audit Events")]

                DATABASE --> CONSENT
                DATABASE --> AUDIT

            end

            VOLUME[("Persistent Docker Volume")]

            HOST --> WEB
            HOST --> API
            DRIVER -->|"Restricted database role"| DATABASE
            DB --> VOLUME

        end
    end

    BROWSER --> TUNNEL
    TUNNEL --> HOST

    subgraph DEVOPS["Engineering Toolchain"]
        GIT["Git and GitHub"]
        TEST["pytest and Security Tests"]
        CMX["Cloudmesh"]
        AI["Cline / Gemma 4 / ChatGPT"]
    end

    CMX -.->|"Infrastructure provisioning"| VM
    GIT -.->|"Versioned implementation"| APP
    TEST -.->|"Independent verification"| APP
    AI -.->|"Development assistance"| GIT

    classDef actor fill:#e8eef5,stroke:#355779,color:#172d43
    classDef application fill:#dceaf5,stroke:#35658c,color:#172d43
    classDef database fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef infrastructure fill:#eeeaf5,stroke:#75618f,color:#302344

    class SUBJECT,CLIENT,AUDITOR,BROWSER actor
    class WEB,API,RBAC,ENGINE,STORAGE,DRIVER application
    class DATABASE,CONSENT,AUDIT,VOLUME database
    class HOST,TUNNEL infrastructure
```

The diagram represents the implemented deployment rather than the original proposed multi-cloud architecture.

LLMs support the engineering process but are not connected to the runtime authorization path.

---

## 2. Architectural Layers

The architecture consists of four principal layers.

| Layer | Technology | Responsibility |
| --- | --- | --- |
| Presentation | HTML, CSS, JavaScript | User interaction and operational results |
| Application | FastAPI, Python | Authentication, authorization, and consent enforcement |
| Persistence | PostgreSQL 17, Psycopg | Durable consent records and audit events |
| Infrastructure | Jetstream2, OpenStack, Cloudmesh, Docker | Remote cloud execution and service deployment |

### 2.1 Presentation Layer

The presentation layer provides an operational browser interface with separate workspaces for:

- Session authentication.
- Consent granting.
- Consent verification.
- Consent revocation.
- Audit retrieval.

Available interface operations depend on the authenticated role.

The browser submits requests to the FastAPI application and displays structured responses containing authorization decisions, consent identifiers, timestamps, reasons, and audit events.

The browser does not independently enforce consent policy.

### 2.2 Application Layer

The application layer consists of two principal components:

1. The authenticated FastAPI interface.
2. The deterministic consent-management engine.

FastAPI validates credentials, identifies the actor, checks the required role, and validates incoming request data.

The consent engine evaluates ownership, registered processing purposes, current consent state, and revocation.

### 2.3 Persistence Layer

The persistence layer uses PostgreSQL to maintain consent records and audit events across application restarts.

The application connects through a restricted database account rather than a PostgreSQL superuser.

Consent state and corresponding audit events are handled transactionally.

### 2.4 Infrastructure Layer

The infrastructure layer consists of:

- Jetstream2 cloud infrastructure.
- OpenStack virtual machine services.
- Cloudmesh infrastructure provisioning.
- Ubuntu guest operating system.
- Docker container runtime.
- Docker Compose service configuration.
- SSH tunneling for controlled application access.

---

## 3. Cloud Deployment Architecture

### 3.1 Deployment Environment

| Component | Configuration |
| --- | --- |
| Cloud provider | Jetstream2 |
| Infrastructure platform | OpenStack |
| Infrastructure-management framework | Cloudmesh |
| Virtual machine flavor | m3.small |
| Guest operating system | Ubuntu 24.04 |
| Virtual CPUs | 2 |
| Allocated memory | 6 GiB |
| Application runtime | Python 3.15.2 |
| Application framework | FastAPI |
| ASGI server | Uvicorn |
| Database | PostgreSQL 17 |
| PostgreSQL driver | Psycopg 3.3.10 |
| Application container image | bioconsent-app:mvp4 |
| Database container image | postgres:17-bookworm |
| Container orchestration | Docker Compose |
| Browser access | SSH local port forwarding |

### 3.2 Physical Deployment and Networking

```mermaid
flowchart TB

    subgraph WINDOWS["Windows Development Workstation"]
        BROWSER["Browser<br/>127.0.0.1:18000"]
        TERMINAL["Git Bash / SSH Client"]
        VSCODE["VS Code and Cline"]
    end

    SSH["SSH Connection"]

    subgraph JETSTREAM["Jetstream2 OpenStack"]

        subgraph VM["Ubuntu Virtual Machine"]
            SSHD["SSH Service"]
            LOOPBACK["Host Loopback<br/>127.0.0.1:8000"]

            subgraph NETWORK["Docker Compose Network"]
                APP["Application Container<br/>Uvicorn Port 8000"]
                DB[("PostgreSQL Container<br/>Internal Port 5432")]
            end

            VOLUME[("bioconsent_postgres_data")]

            SSHD --> LOOPBACK
            LOOPBACK --> APP
            APP -->|"Internal database connection"| DB
            DB --> VOLUME
        end

    end

    BROWSER --> SSH
    TERMINAL --> SSH
    SSH --> SSHD

    CLOUDMESH["Cloudmesh Jetstream Provider"]
    CLOUDMESH -.->|"Provision and inspect VM"| VM

    classDef local fill:#e8eef5,stroke:#355779,color:#172d43
    classDef app fill:#dceaf5,stroke:#35658c,color:#172d43
    classDef storage fill:#e0eee7,stroke:#39765c,color:#173b2b

    class BROWSER,TERMINAL,VSCODE local
    class APP,LOOPBACK app
    class DB,VOLUME storage
```

### 3.3 Network Exposure

The application is not directly exposed through a public application port.

Docker Compose publishes the application using:

```yaml
ports:
  - "127.0.0.1:8000:8000"
```

Uvicorn listens on port 8000 inside the application container. The corresponding host port is restricted to the VM loopback interface.

The PostgreSQL service communicates through the internal Docker network and has no externally published host port.

The browser accesses the application through SSH local port forwarding.

This configuration reduces the network exposure of the educational prototype. It does not constitute a production public HTTPS deployment.

### 3.4 Cloudmesh Infrastructure Management

Cloudmesh provides the abstraction between the development environment and the OpenStack cloud infrastructure.

The Jetstream provider was used to provision the virtual machine and assign network access.

The infrastructure was independently inspected, and direct SSH connectivity was verified.

The automated Cloudmesh SSH verification stalled during provisioning. The VM was nevertheless confirmed operational through independent infrastructure and connectivity checks.

The cause of that stall was not conclusively established.

### 3.5 Cloud Deployment Scope

The original project proposal considered Chameleon, Azure, and multi-cloud application distribution.

The final implementation prioritized a verified non-local cloud deployment on Jetstream2.

The architecture does not currently distribute application components across multiple cloud providers.

---

## 4. Software Component Architecture

The source code separates the application interface, policy logic, storage contract, and concrete storage implementations.

```mermaid
flowchart TB

    WEB["web/<br/>Browser Interface"]

    API["api.py<br/>FastAPI Endpoints"]

    CONFIG["config.py<br/>Storage Configuration"]

    ENGINE["consent.py<br/>ConsentService"]

    CONTRACT["storage.py<br/>Storage and Transaction Contracts"]

    MEMORY["memory_store.py<br/>In-Memory Implementation"]

    POSTGRES["postgres_store.py<br/>PostgreSQL Implementation"]

    DB[("PostgreSQL Database")]

    WEB --> API
    API --> ENGINE
    CONFIG --> MEMORY
    CONFIG --> POSTGRES
    ENGINE --> CONTRACT
    CONTRACT --> MEMORY
    CONTRACT --> POSTGRES
    POSTGRES --> DB

    classDef application fill:#dceaf5,stroke:#35658c,color:#172d43
    classDef storage fill:#e0eee7,stroke:#39765c,color:#173b2b

    class WEB,API,ENGINE,CONFIG application
    class CONTRACT,MEMORY,POSTGRES,DB storage
```

### 4.1 Source Code Responsibilities

| Component | Responsibility |
| --- | --- |
| `api.py` | Authenticated HTTP interface and role restrictions |
| `consent.py` | Deterministic consent lifecycle and authorization rules |
| `storage.py` | Storage abstraction and transactional operation contracts |
| `memory_store.py` | In-memory storage for development and testing |
| `postgres_store.py` | PostgreSQL transactions and persistent storage |
| `config.py` | Selection and configuration of the storage backend |
| `demo.py` | Executable synthetic-data demonstration |
| `web/index.html` | Browser workspace structure |
| `web/styles.css` | Interface presentation |
| `web/workspace.js` | Session handling, API requests, and result presentation |

### 4.2 Storage Abstraction

The consent engine does not depend directly on a particular database implementation.

The storage contract allows the same business logic to operate using:

- In-memory storage for lightweight development and testing.
- PostgreSQL storage for persistent application operation.

This separation supports independent testing and reduces coupling between authorization logic and database-specific operations.

### 4.3 Relevant Source Code

- [Consent engine](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/consent.py)
- [FastAPI application](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/api.py)
- [Storage contract](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/storage.py)
- [PostgreSQL storage implementation](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/postgres_store.py)
- [Browser interface](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20/src/biometric_consent/web)

---

## 5. Authentication and Authorization Architecture

### 5.1 Trusted Identity Boundary

The application uses demonstration bearer credentials to identify trusted principals.

An authenticated identity contains an actor identifier, a role, and a subject identifier where applicable.

Role assignment is controlled by the server. A client cannot obtain additional privileges by declaring a different role in its request.

```mermaid
flowchart TD

    REQUEST["Incoming API Request"]

    AUTH{"Valid Bearer Credential?"}

    UNAUTH["HTTP 401<br/>Unauthorized"]

    PRINCIPAL["Resolve Trusted Principal"]

    ROLE{"Required Role?"}

    FORBIDDEN["Record Role Denial<br/>HTTP 403 Forbidden"]

    POLICY["Execute Consent Operation"]

    RESPONSE["Return Structured Response"]

    REQUEST --> AUTH
    AUTH -->|"No"| UNAUTH
    AUTH -->|"Yes"| PRINCIPAL
    PRINCIPAL --> ROLE
    ROLE -->|"No"| FORBIDDEN
    ROLE -->|"Yes"| POLICY
    POLICY --> RESPONSE

    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f
    classDef allowed fill:#e0eee7,stroke:#39765c,color:#173b2b

    class UNAUTH,FORBIDDEN denied
    class POLICY,RESPONSE allowed
```

### 5.2 Role-Based Access Control

| Operation | Subject | Relying Client | Auditor | Application Administrator |
| --- | --- | --- | --- | --- |
| Authenticate | Allowed | Allowed | Allowed | Allowed |
| Grant own consent | Allowed | Denied | Denied | Denied |
| Retrieve own consent | Allowed | Denied | Denied | Denied |
| Revoke own consent | Allowed | Denied | Denied | Denied |
| Verify processing authorization | Denied | Allowed | Denied | Denied |
| Retrieve audit records | Denied | Denied | Allowed | Denied |
| Override subject consent | Denied | Denied | Denied | Denied |

The subject's permitted operations remain subject to ownership and purpose validation.

The relying client's verification privileges remain subject to its registered processing purposes.

### 5.3 HTTP Interface

| HTTP Method | Endpoint | Required Identity |
| --- | --- | --- |
| GET | `/health` | No authentication required |
| GET | `/system/info` | No authentication required |
| GET | `/session` | Authenticated principal |
| POST | `/consents` | Subject |
| GET | `/consents/{id}` | Owning subject |
| POST | `/consents/{id}/revoke` | Owning subject |
| POST | `/verifications` | Relying client |
| GET | `/audit/events` | Auditor |

Application liveness and deployment information are distinct from authorization-sensitive operations.

---

## 6. Deterministic Consent Lifecycle

The consent lifecycle is the central functional component of the platform.

```mermaid
stateDiagram-v2

    [*] --> NoConsent

    NoConsent --> Active: Subject grants consent
    Active --> Active: Authorized verification
    Active --> Revoked: Subject revokes consent
    Revoked --> Revoked: Verification denied
    Revoked --> Active: New consent record granted
```

A new grant after revocation creates a new consent record. It does not reactivate the previously revoked record.

### 6.1 Consent Granting

An authenticated subject grants consent for a supported processing purpose.

The engine validates the request and prevents duplicate active consent for the same subject and purpose.

A successful grant creates a persistent consent record and a corresponding audit event.

### 6.2 Consent Verification

The relying client requests authorization for a synthetic subject and a specific processing purpose.

The consent engine evaluates the registered client permissions and current consent state.

```mermaid
flowchart TD

    START["Verification Request"]

    CLIENT{"Registered Relying Client?"}

    PURPOSE{"Client Permitted for Purpose?"}

    VALID{"Valid Subject and Supported Purpose?"}

    RECORD{"Matching Consent Exists?"}

    ACTIVE{"Consent Active?"}

    D1["DENY<br/>unregistered-client"]
    D2["DENY<br/>client-purpose-not-permitted"]
    D3["DENY<br/>invalid-subject-or-purpose"]
    D4["DENY<br/>no-consent"]
    D5["DENY<br/>revoked"]

    ALLOW["ALLOW<br/>active-purpose-matched"]

    AUDIT["Append Decision Audit Event"]

    RETURN["Commit Transaction<br/>Return Decision"]

    START --> CLIENT

    CLIENT -->|"No"| D1
    CLIENT -->|"Yes"| PURPOSE

    PURPOSE -->|"No"| D2
    PURPOSE -->|"Yes"| VALID

    VALID -->|"No"| D3
    VALID -->|"Yes"| RECORD

    RECORD -->|"No"| D4
    RECORD -->|"Yes"| ACTIVE

    ACTIVE -->|"No"| D5
    ACTIVE -->|"Yes"| ALLOW

    D1 --> AUDIT
    D2 --> AUDIT
    D3 --> AUDIT
    D4 --> AUDIT
    D5 --> AUDIT
    ALLOW --> AUDIT

    AUDIT --> RETURN

    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f
    classDef allowed fill:#e0eee7,stroke:#39765c,color:#173b2b

    class D1,D2,D3,D4,D5 denied
    class ALLOW allowed
```

This diagram follows the deterministic verification rules implemented in `ConsentService.verify()`.

The engine denies requests by default unless the required authorization conditions are satisfied.

### 6.3 Consent Revocation

An authenticated subject may revoke an existing consent record that belongs to that subject.

Revocation records a timestamp and prevents subsequent authorization under the withdrawn grant.

The original consent record and permitted audit metadata remain available for accountability.

The application does not delete real biometric information because the prototype does not store biometric samples.

### 6.4 Demonstrated Lifecycle

```mermaid
sequenceDiagram

    participant S as Subject
    participant C as Relying Client
    participant A as FastAPI and Consent Engine
    participant DB as PostgreSQL
    participant U as Auditor

    S->>A: Grant account authentication
    A->>DB: Insert consent and audit event
    DB-->>A: Transaction committed
    A-->>S: HTTP 201 - Consent active

    C->>A: Verify account authentication
    A->>DB: Read current consent and record decision
    A-->>C: ALLOW

    C->>A: Verify advertising
    A->>DB: Record denied decision
    A-->>C: DENY - purpose not permitted

    S->>A: Revoke consent
    A->>DB: Update revocation and append audit
    DB-->>A: Transaction committed
    A-->>S: HTTP 200 - Consent revoked

    C->>A: Verify account authentication
    A->>DB: Read revoked consent and record decision
    A-->>C: DENY - revoked

    U->>A: Retrieve audit history
    A->>DB: Retrieve authorized audit snapshot
    A-->>U: HTTP 200 - Audit records
```

The lifecycle was demonstrated through the authenticated browser interface and verified by automated tests against the deployed PostgreSQL-backed application.

---

## 7. PostgreSQL Data Architecture

### 7.1 Database Structure

The PostgreSQL implementation uses a dedicated schema named `consent_mgmt`.

The schema contains two principal tables:

- `consents`
- `audit_events`

```mermaid
erDiagram

    CONSENTS {
        uuid consent_id PK
        bigint grant_order UK
        text subject_id
        text purpose
        timestamptz created_at
        timestamptz revoked_at
    }

    AUDIT_EVENTS {
        bigint sequence PK
        timestamptz occurred_at
        text action
        text actor_id
        text actor_role
        text subject_id
        text purpose
        text consent_id
        text outcome
        text reason
    }
```

The audit event contains a logical consent reference when applicable.

The schema does not impose a foreign-key relationship between these two fields. Audit records can also represent denied requests for which no valid consent record exists.

### 7.2 Consent Records

| Field | Responsibility |
| --- | --- |
| `consent_id` | Unique consent identifier |
| `grant_order` | Database-generated ordering of consent grants |
| `subject_id` | Synthetic subject identifier |
| `purpose` | Authorized processing purpose |
| `created_at` | Consent creation timestamp |
| `revoked_at` | Withdrawal timestamp, when applicable |

### 7.3 Audit Events

Audit events record relevant lifecycle operations, actor identities, roles, purposes, outcomes, reasons, and timestamps.

This supports reconstruction of authorization decisions and consent history.

The auditor can inspect the recorded events but cannot modify them through the application.

### 7.4 Transactional Consistency

Consent state changes and corresponding audit events are handled within the same database transaction.

```mermaid
flowchart TD

    START["Begin PostgreSQL Transaction"]

    IDENTITY["Validate Database and Restricted Role"]

    LOCK["Acquire Advisory Transaction Lock"]

    STATE["Read or Modify Consent State"]

    AUDIT["Append Audit Event"]

    RESULT{"Operation Successful?"}

    COMMIT["Commit Transaction"]

    ROLLBACK["Roll Back Transaction"]

    SUCCESS["Return Committed Result"]

    FAILURE["Report Operation Failure"]

    START --> IDENTITY
    IDENTITY --> LOCK
    LOCK --> STATE
    STATE --> AUDIT
    AUDIT --> RESULT

    RESULT -->|"Yes"| COMMIT
    RESULT -->|"No"| ROLLBACK

    COMMIT --> SUCCESS
    ROLLBACK --> FAILURE

    classDef successful fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef failed fill:#f8e3e3,stroke:#ae4747,color:#641f1f

    class COMMIT,SUCCESS successful
    class ROLLBACK,FAILURE failed
```

This diagram describes a successful state-changing operation and unexpected transaction failures.

Expected policy denials are handled separately so that their audit events can be committed without authorizing the denied operation.

The PostgreSQL implementation uses:

- Explicit transactions.
- READ COMMITTED isolation.
- Advisory transaction locks.
- Parameterized SQL values.
- Database constraints.
- Savepoints for recoverable insertion conflicts.
- Transaction rollback on unsuccessful operations.

### 7.5 Concurrency and Data Integrity

A partial unique index prevents multiple active consent records for the same subject and processing purpose.

```sql
CREATE UNIQUE INDEX one_active_consent
ON consent_mgmt.consents (subject_id, purpose)
WHERE revoked_at IS NULL;
```

A database trigger prevents an existing revocation timestamp from being modified.

The PostgreSQL storage adapter also acquires an advisory transaction lock to serialize cooperating consent transactions.

This design prioritizes consistency and straightforward verification over maximum transaction throughput.

It has not been benchmarked as a production-scale distributed database system.

### 7.6 Database Persistence

The PostgreSQL container stores its data in a named Docker volume.

```yaml
volumes:
  - postgres_data:/var/lib/postgresql/data
```

The application container can be replaced without deleting the database volume.

The verified cloud smoke test demonstrated:

- Active consent surviving an application restart.
- Revoked consent surviving a PostgreSQL restart.
- Original audit history remaining available.
- Original revocation timestamps being preserved.

This demonstrates restart persistence, not disaster recovery following complete infrastructure loss.

---

## 8. Security Architecture and Trust Boundaries

The project distinguishes between application-level authorization, database-level access restrictions, and infrastructure-level privileges.

```mermaid
flowchart TB

    subgraph CLIENT["Client Trust Boundary"]
        ACTORS["Subject / Client / Auditor"]
        BROWSER["Browser Workspace"]
        ACTORS --> BROWSER
    end

    subgraph APP["Application Trust Boundary"]
        AUTH["Credential Validation"]
        RBAC["Role-Based Authorization"]
        ENGINE["Deterministic Consent Engine"]
        AUTH --> RBAC
        RBAC --> ENGINE
    end

    subgraph DATA["Database Trust Boundary"]
        DBROLE["Restricted Application Role"]
        CONSENTS[("Consent Records")]
        AUDIT[("Protected Audit Events")]

        DBROLE -->|"Restricted read and write"| CONSENTS
        DBROLE -->|"Read and append only"| AUDIT
    end

    APPADMIN["Application Administrator"]
    DENIED["Consent Override Denied"]

    INFRAADMIN["Privileged Infrastructure Administrator"]
    LIMIT["Infrastructure and Superuser Trust Limitation"]

    BROWSER -->|"SSH Tunnel"| AUTH
    ENGINE --> DBROLE

    APPADMIN --> RBAC
    RBAC -.-> DENIED

    INFRAADMIN -.-> LIMIT
    LIMIT -.-> APP
    LIMIT -.-> DATA

    classDef secure fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef warning fill:#fff0d9,stroke:#a47735,color:#5d411b
    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f

    class AUTH,RBAC,ENGINE,DBROLE secure
    class LIMIT,INFRAADMIN warning
    class DENIED denied
```

### 8.1 Application-Level Security

Implemented application controls include:

- Server-controlled role assignment.
- Authenticated consent operations.
- Subject ownership verification.
- Relying-client purpose restrictions.
- Default-deny authorization.
- Administrator override rejection.
- Restricted auditor access.
- Structured audit recording.

### 8.2 Database-Level Security

The application operates through a restricted PostgreSQL role.

| Database Operation | Consent Table | Audit Table |
| --- | --- | --- |
| SELECT | Allowed | Allowed |
| INSERT | Restricted columns | Restricted columns |
| UPDATE | Revocation timestamp only, subject to safeguards | Denied |
| DELETE | Denied | Denied |
| TRUNCATE | Denied | Denied |

The database owner role is separate from the restricted application account.

The application is not configured to use PostgreSQL superuser privileges.

### 8.3 Administrator Misuse

A principal authenticated as an application administrator cannot override consent or retrieve restricted audit records through the API.

The live cloud smoke test verified both restrictions.

However, a fully privileged VM administrator or PostgreSQL superuser may possess capabilities outside the application authorization boundary.

The prototype does not claim to prevent every possible action by a fully privileged infrastructure administrator.

### 8.4 Audit Integrity

Audit events are protected through database privileges that prevent the restricted application role from updating, deleting, or truncating existing audit records.

This is a privilege-based protection mechanism.

It is not equivalent to cryptographic immutability or independently verifiable tamper-proof storage.

### 8.5 Secrets and Network Protection

The deployment uses externalized environment credentials, restricted application port publication, SSH tunneling, and a non-root application container.

Demonstration credentials are excluded from source control.

Production deployment would require stronger identity management, managed secrets, HTTPS, privileged-access governance, and further security validation.

Additional security details are provided in the [Security and Privacy](security.md) documentation.

---

## 9. Container Architecture

Docker packages the application and its runtime dependencies into a reproducible image.

Docker Compose coordinates the application and PostgreSQL database.

```mermaid
flowchart TB

    SOURCE["Versioned Application Source"]

    DOCKERFILE["Dockerfile"]

    IMAGE["Application Container Image"]

    COMPOSE["Docker Compose"]

    APP["Application Service"]

    DB["PostgreSQL Service"]

    MIGRATIONS["Database Initialization and SQL Migrations"]

    CONFIG["Private Environment Configuration"]

    VOLUME[("Persistent PostgreSQL Volume")]

    SOURCE --> DOCKERFILE
    DOCKERFILE --> IMAGE

    IMAGE --> COMPOSE

    CONFIG --> COMPOSE

    COMPOSE --> APP
    COMPOSE --> DB

    MIGRATIONS -->|"Initial database setup"| DB

    DB --> VOLUME

    DB -.->|"Healthy database dependency"| APP

    APP -->|"Internal database access"| DB
```

### 9.1 Application Container

The application container uses:

- Python 3.15.2.
- FastAPI.
- Uvicorn.
- Psycopg.
- Packaged browser interface assets.
- A dedicated non-root application account.

### 9.2 PostgreSQL Container

The PostgreSQL container uses the `postgres:17-bookworm` image.

Initialization scripts configure the dedicated databases, schema, restricted roles, and privileges when initializing a fresh database volume.

The persistent volume maintains database state independently of the application container.

### 9.3 Health Checks

Docker Compose uses service health checks to inspect availability.

The application health endpoint is:

```text
GET /health
```

The deployment information endpoint is:

```text
GET /system/info
```

The liveness endpoint confirms that the application responds. It is not by itself proof that all database-backed authorization operations succeed.

Those operations are independently verified by live smoke testing.

### 9.4 Controlled Application Redeployment

The redesigned interface was deployed by building an updated application image and recreating only the application container.

The original PostgreSQL container remained running during that application replacement.

A subsequent, separate smoke test deliberately restarted both services to validate persistence.

This distinction demonstrates controlled application deployment and independent restart-persistence verification.

---

## 10. DevOps Architecture

The DevOps approach combines version control, automated verification, container packaging, infrastructure provisioning, deployment testing, and technical documentation.

```mermaid
flowchart TD

    REQUIREMENTS["Technical Requirements"]

    IMPLEMENT["Implementation and AI-Assisted Review"]

    UNIT["Unit and Regression Tests"]

    INTEGRATION["PostgreSQL Integration Tests"]

    SECURITY["Database Security Verification"]

    VERIFIED{"Verification Successful?"}

    CORRECT["Diagnose and Correct"]

    GIT["Git Commit and Verified Checkpoint"]

    BUILD["Build Docker Image"]

    CLOUD["Deploy to Jetstream2"]

    SMOKE["Live Cloud Smoke Test"]

    RESULT{"Cloud Verification Successful?"}

    EVIDENCE["Archive Evidence and Integrity Hashes"]

    DOCS["MkDocs Technical Documentation"]

    REQUIREMENTS --> IMPLEMENT
    IMPLEMENT --> UNIT
    UNIT --> INTEGRATION
    INTEGRATION --> SECURITY
    SECURITY --> VERIFIED

    VERIFIED -->|"No"| CORRECT
    CORRECT --> IMPLEMENT

    VERIFIED -->|"Yes"| GIT
    GIT --> BUILD
    BUILD --> CLOUD
    CLOUD --> SMOKE
    SMOKE --> RESULT

    RESULT -->|"No"| CORRECT
    RESULT -->|"Yes"| EVIDENCE

    EVIDENCE --> DOCS
```

### 10.1 Testing Strategy

| Verification Layer | Purpose |
| --- | --- |
| Unit testing | Validate isolated software behavior |
| Integration testing | Validate application and database interactions |
| Regression testing | Detect unintended implementation changes |
| Security testing | Validate authentication and restricted privileges |
| Cloud smoke testing | Validate essential behavior in the deployed environment |
| Browser testing | Validate authenticated user workflows |

### 10.2 Verified Results

| Verification | Result |
| --- | --- |
| Automated regression and integration suite | 101 passed |
| Live PostgreSQL security checks | 16 passed |
| Final live cloud application smoke checks | 21 passed |
| Final smoke-test duration | 5.77 seconds |
| Application restart persistence | Verified |
| PostgreSQL restart persistence | Verified |
| Administrator override rejection | Verified |
| Audit history preservation | Verified |

These results address different testing scopes and are not presented as a single combined test suite.

---

## 11. Artificial Intelligence Architecture

Artificial intelligence was used as an engineering assistant rather than a runtime authorization authority.

```mermaid
flowchart LR

    subgraph DEVELOPMENT["AI-Assisted Engineering"]

        STUDENT["Student Defines Requirements"]

        LLM["Cline / Gemma 4 / ChatGPT"]

        REVIEW["Human Review and Technical Correction"]

        TESTS["Independent Tests"]

        VERIFIED["Verified Application Code"]

        STUDENT --> LLM
        LLM --> REVIEW
        REVIEW --> TESTS
        TESTS --> VERIFIED

    end

    subgraph RUNTIME["Runtime Authorization"]

        REQUEST["Authenticated Request"]

        ENGINE["Deterministic Consent Engine"]

        DATABASE[("PostgreSQL")]

        DECISION["ALLOW / DENY"]

        REQUEST --> ENGINE
        ENGINE <--> DATABASE
        ENGINE --> DECISION

    end

    VERIFIED -.->|"Versioned application implementation"| ENGINE
```

There is no runtime connection between the LLM and the authorization decision.

### 11.1 AI-Assisted Engineering Responsibilities

LLMs supported:

- Architectural analysis.
- Implementation suggestions.
- Source code review.
- Debugging.
- Test development.
- Deployment troubleshooting.
- Interface development.
- Documentation refinement.

### 11.2 Independent Validation

An earlier LLM-generated storage implementation did not satisfy the intended PostgreSQL architecture because it used SQLite.

The discrepancy was identified and corrected.

The resulting PostgreSQL implementation was subsequently validated through automated integration tests, database security checks, and live cloud application testing.

This demonstrates why AI-generated code must be evaluated against explicit technical requirements rather than accepted without verification.

### 11.3 AI Safety Boundary

The consent engine remains responsible for all authorization decisions.

An LLM cannot:

- Grant consent.
- Revoke consent.
- Assign application roles.
- Override a denied authorization.
- Independently modify consent policy.

A future runtime LLM adapter could assist with interpreting consent language, but its outputs would require validation and human review.

That adapter is not part of the implemented class prototype.

---

## 12. Architecture Verification

The implemented architecture was evaluated through both automated software tests and live cloud verification.

### 12.1 Verified Application Revision

```text
65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1
```

### 12.2 Deployed Source Fingerprint

```text
738373f0efd7
```

This fingerprint identifies packaged application source and web assets. It is not a Git commit hash.

### 12.3 Verification Evidence

- [Final tested application source](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1)
- [Automated regression and integration results](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y)
- [Cloud PostgreSQL security evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4)
- [Final live cloud verification evidence](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)
- [Live cloud smoke-test implementation](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/scripts/smoke-cloud.py)
- [Database schema](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/migrations/mvp3/schema.sql)
- [Database privileges](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/migrations/mvp3/grants.sql)
- [Docker Compose configuration](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/compose.yaml)

---

## 13. Current Architecture and Future Research

The implemented class project establishes a working foundation for the broader Biometric Contracts research.

The future research direction considers how consent governance could operate across multiple services and cloud infrastructure environments.

```mermaid
flowchart TB

    SUBJECT["Data Subject"]

    CONSENT["Consent Governance Service"]

    POLICY["Authorization Service"]

    subgraph DISTRIBUTED["Potential Distributed Infrastructure"]
        PROCESSING["Biometric Processing Service"]
        STORAGE[("Protected Biometric Storage")]
        AUDIT[("Independent Audit Service")]
    end

    REVOCATION["Revocation Propagation"]

    SUBJECT --> CONSENT
    CONSENT --> POLICY
    POLICY --> PROCESSING
    PROCESSING --> STORAGE
    POLICY --> AUDIT
    PROCESSING --> AUDIT

    CONSENT --> REVOCATION
    REVOCATION -.-> PROCESSING
    REVOCATION -.-> STORAGE
    REVOCATION -.-> AUDIT
```

**This diagram represents a future research architecture, not the current deployed system.**

Potential research extensions include:

- Distributed consent enforcement.
- Cross-service revocation propagation.
- Standards-based consent interoperability.
- Privacy-preserving biometric references.
- Independent audit infrastructure.
- Stronger administrator-resistant security.
- Managed identity and secrets infrastructure.
- High availability and disaster recovery.

The class implementation provides the deterministic consent, authentication, persistence, and verification mechanisms upon which these extensions could be developed.

---

## 14. Architecture Summary

The implemented platform demonstrates the integration of:

- Cloudmesh-managed cloud infrastructure.
- Jetstream2 OpenStack virtual machines.
- Containerized application deployment.
- Authenticated FastAPI interfaces.
- Deterministic Python authorization rules.
- Transactional PostgreSQL persistence.
- Restricted database privileges.
- Reproducible DevOps verification.
- Responsible AI-assisted engineering.

The system demonstrates how biometric consent can become an operational authorization control within a cloud computing environment.

Its architecture preserves explicit distinctions between application security, infrastructure privileges, verified functionality, and future research objectives.

---

## Related Documentation

- [Complete Project Report](project/project.md)
- [Security and Privacy](security.md)
- [GitHub Repository](https://github.com/cloudmesh-ai-luc/AnieWall)

---

**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago  
December 2026
