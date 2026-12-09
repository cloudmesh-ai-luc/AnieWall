# Security and Privacy Architecture

## Cloud-Native Biometric Consent and Audit Platform

**Project:** Biometric Contracts  
**Author:** Stephanie Wallace  
**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Institution:** Loyola University Chicago  
**Last Updated:** December 9, 2026

---

## 1. Security Overview

Security and privacy are fundamental architectural requirements of the Cloud-Native Biometric Consent and Audit Platform.

Biometric characteristics are particularly sensitive because, unlike passwords, compromised physiological characteristics cannot readily be replaced.

The platform investigates how biometric consent can be translated into enforceable technical controls while preserving accountability throughout the consent lifecycle.

The implemented prototype combines:

- Authentication and trusted identity assignment.
- Role-based access control.
- Purpose-specific authorization.
- Deterministic consent enforcement.
- Transactional database operations.
- Least-privilege database access.
- Restricted audit modification.
- Network exposure reduction.
- Credential management.
- Synthetic data minimization.
- Independent security verification.

The system operates on a Jetstream2 OpenStack virtual machine using separate application and PostgreSQL containers.

No actual biometric images, fingerprints, facial templates, iris templates, or other biometric samples are stored.

### 1.1 Security Objectives

| Objective | Implementation |
| --- | --- |
| Confidentiality | Restricted application and database access |
| Integrity | Transactional operations, database constraints, and restricted modification privileges |
| Availability | Container health checks and persistent storage |
| Accountability | Structured audit events and authenticated actor identities |
| Purpose limitation | Exact-purpose authorization |
| Revocation enforcement | Verification against current consent state |
| Administrative separation | Distinction between application and infrastructure privileges |
| Data minimization | Synthetic identifiers and limited consent metadata |
| Reproducibility | Automated security tests and archived verification evidence |

Availability controls in the current prototype do not constitute high availability, automatic failover, or disaster recovery.

---

## 2. Defense-in-Depth Architecture

The platform applies multiple security controls across different architectural layers.

```mermaid
flowchart TB

    USER["Authenticated Subject / Client / Auditor"]

    NETWORK["Network Boundary<br/>SSH Tunnel and Loopback Binding"]

    AUTH["Authentication Boundary<br/>Trusted Bearer Credentials"]

    RBAC["Authorization Boundary<br/>Role and Ownership Checks"]

    POLICY["Policy Boundary<br/>Deterministic Consent Engine"]

    TRANSACTION["Consistency Boundary<br/>Transactional Storage"]

    PRIVILEGES["Database Boundary<br/>Restricted PostgreSQL Role"]

    DATA[("Consent Records and Audit Events")]

    USER --> NETWORK
    NETWORK --> AUTH
    AUTH --> RBAC
    RBAC --> POLICY
    POLICY --> TRANSACTION
    TRANSACTION --> PRIVILEGES
    PRIVILEGES --> DATA

    classDef security fill:#dceaf5,stroke:#35658c,color:#172d43
    classDef storage fill:#e0eee7,stroke:#39765c,color:#173b2b

    class NETWORK,AUTH,RBAC,POLICY,TRANSACTION,PRIVILEGES security
    class DATA storage
```

Each layer addresses a different security concern.

The architecture does not rely exclusively on the browser interface or a single authorization mechanism.

For example, hiding an operation in the browser does not prevent someone from attempting the corresponding API request. The application must independently enforce authorization at the server boundary.

---

## 3. Threat Model

The threat model considers unauthorized users, relying applications, application administrators, compromised credentials, and privileged infrastructure actors.

### 3.1 Threats and Mitigations

| Threat | Implemented Mitigation | Residual Risk |
| --- | --- | --- |
| Unauthorized consent creation | Trusted subject authentication | Compromised subject credentials |
| Cross-subject consent modification | Subject ownership checks | Privileged infrastructure access |
| Unauthorized processing purpose | Registered client-purpose restrictions | External clients may disregard decisions |
| Processing after consent withdrawal | Current-state verification | No distributed revocation propagation |
| Duplicate active consent | Partial unique database index | No distributed database coordination |
| Unauthorized consent reactivation | Database revocation trigger | Superuser bypass |
| Audit modification | Restricted database privileges | Privileged database administration |
| Administrator consent override | Application role restrictions | Infrastructure administrators remain trusted |
| Credential exposure | Externalized configuration and rotation procedures | No production secrets manager |
| Public application exposure | SSH tunneling and loopback binding | Compromised host or SSH access |
| LLM-generated authorization errors | LLM excluded from authorization decisions | AI-generated development errors |
| Application restart | Persistent PostgreSQL storage | Temporary service interruption |
| Complete infrastructure loss | Named persistent database volume | Disaster recovery not demonstrated |

### 3.2 Trust Assumptions

The prototype assumes that:

- The cloud virtual machine is under authorized project administration.
- The PostgreSQL superuser and database owner are trusted for infrastructure maintenance.
- Demonstration credentials are controlled by authorized operators.
- The application source and deployment configuration correspond to the verified implementation.
- Relying applications respect the authorization decision returned by the consent service.
- All demonstration data is synthetic.

The platform does not claim protection against every possible action by a fully privileged or compromised infrastructure administrator.

---

## 4. Authentication and Identity Management

### 4.1 Trusted Principal Model

The application represents authenticated identities using a trusted principal model.

A principal contains:

- Actor identifier.
- Application role.
- Subject identifier, where applicable.

The server maps demonstration bearer credentials to predefined trusted principals.

The client cannot create an administrative or auditor identity by supplying a different role in an HTTP request.

### 4.2 Authentication Workflow

```mermaid
flowchart TD

    REQUEST["Incoming HTTP Request"]

    TOKEN{"Valid Bearer Credential?"}

    DENY["HTTP 401 Unauthorized"]

    IDENTITY["Resolve Server-Side Principal"]

    ROLE["Determine Trusted Application Role"]

    SESSION["Return Identity or Evaluate Requested Operation"]

    REQUEST --> TOKEN
    TOKEN -->|"No"| DENY
    TOKEN -->|"Yes"| IDENTITY
    IDENTITY --> ROLE
    ROLE --> SESSION

    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f
    classDef trusted fill:#e0eee7,stroke:#39765c,color:#173b2b

    class DENY denied
    class IDENTITY,ROLE,SESSION trusted
```

The API compares supplied credentials against the configured trusted registry using `secrets.compare_digest()`.

This avoids ordinary string comparison when checking bearer credentials.

The token registry is established during application startup.

Changing the configured demonstration credentials therefore requires recreating or restarting the application with the updated configuration.

### 4.3 Authentication Status Codes

| Status | Meaning |
| --- | --- |
| HTTP 200 | Successful authenticated operation |
| HTTP 201 | Consent successfully created |
| HTTP 401 | Missing or invalid authentication credential |
| HTTP 403 | Authenticated identity lacks required authorization |
| HTTP 404 | Requested consent record not found |
| HTTP 409 | Conflicting active consent |
| HTTP 422 | Invalid request or unsupported input |

An authentication failure is distinct from an authorization failure.

A valid credential establishes identity but does not automatically grant permission to perform every application operation.

### 4.4 Browser Session Management

The operational browser interface maintains authenticated demonstration sessions in JavaScript memory.

Users may switch between authenticated subject, relying-client, and auditor sessions.

The interface does not intentionally persist bearer credentials in browser local storage.

Refreshing the application clears its in-memory session state.

The browser's role-based navigation improves usability, while the API independently enforces the actual authorization restrictions.

### 4.5 Authentication Limitations

The current authentication mechanism is suitable for a restricted educational demonstration.

It does not implement:

- A production identity provider.
- OAuth 2.0 or OpenID Connect integration.
- Multi-factor authentication.
- Automatic token expiration.
- Enterprise identity federation.
- Production account recovery.
- Comprehensive session revocation management.

These mechanisms remain relevant requirements for a production deployment.

---

## 5. Role-Based Access Control

The application distinguishes four principal roles.

### 5.1 Role Responsibilities

| Role | Responsibility |
| --- | --- |
| Subject | Manage their own consent |
| Relying client | Verify authorization for registered processing purposes |
| Auditor | Retrieve authorized audit history |
| Application administrator | Represent an administrative identity without consent-override privileges |

### 5.2 Authorization Matrix

| Operation | Subject | Relying Client | Auditor | Application Administrator |
| --- | --- | --- | --- | --- |
| Authenticate | Allowed | Allowed | Allowed | Allowed |
| Grant own consent | Allowed | Denied | Denied | Denied |
| Read own consent | Allowed | Denied | Denied | Denied |
| Revoke own consent | Allowed | Denied | Denied | Denied |
| Verify processing authorization | Denied | Allowed | Denied | Denied |
| Retrieve audit records | Denied | Denied | Allowed | Denied |
| Modify audit records through API | Denied | Denied | Denied | Denied |
| Override another subject's consent | Denied | Denied | Denied | Denied |

Subject operations remain subject to ownership and input validation.

Relying-client verification remains subject to registered processing purposes and current consent state.

### 5.3 Server-Side Enforcement

Authorization is enforced through the FastAPI interface and the deterministic consent engine.

The application evaluates:

1. Whether the supplied credential is valid.
2. Whether the authenticated actor has the required role.
3. Whether the actor is permitted to access the specified consent.
4. Whether the processing purpose is supported.
5. Whether the requested operation satisfies current consent policy.

Authenticated requests rejected by API role restrictions generate denial audit events.

Unauthenticated requests are rejected before a trusted principal is established and are not represented as authenticated consent-lifecycle audit events.

### 5.4 Relevant Source Code

- [FastAPI authentication and authorization](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/api.py)
- [Deterministic consent engine](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/consent.py)
- [Browser workspace](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/web/workspace.js)

---

## 6. Deterministic Consent Enforcement

The authorization mechanism evaluates explicit policy rules rather than probabilistic LLM-generated judgments.

The consent engine follows a default-deny approach.

A request is permitted only when the registered relying client, requested purpose, subject identifier, and current consent state satisfy the applicable rules.

### 6.1 Authorization Decision Flow

```mermaid
flowchart TD

    REQUEST["Authenticated Verification Request"]

    CLIENT{"Registered Client?"}

    PURPOSE{"Client Permitted for Purpose?"}

    VALID{"Valid Subject and Supported Purpose?"}

    RECORD{"Matching Consent Exists?"}

    ACTIVE{"Consent Active?"}

    DENY["DENY"]

    ALLOW["ALLOW"]

    AUDIT["Record Outcome and Reason"]

    RETURN["Commit Transaction and Return Decision"]

    REQUEST --> CLIENT

    CLIENT -->|"No"| DENY
    CLIENT -->|"Yes"| PURPOSE

    PURPOSE -->|"No"| DENY
    PURPOSE -->|"Yes"| VALID

    VALID -->|"No"| DENY
    VALID -->|"Yes"| RECORD

    RECORD -->|"No"| DENY
    RECORD -->|"Yes"| ACTIVE

    ACTIVE -->|"No"| DENY
    ACTIVE -->|"Yes"| ALLOW

    ALLOW --> AUDIT
    DENY --> AUDIT
    AUDIT --> RETURN

    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f
    classDef allowed fill:#e0eee7,stroke:#39765c,color:#173b2b

    class DENY denied
    class ALLOW allowed
```

### 6.2 Authorization Reasons

| Decision Reason | Outcome | Explanation |
| --- | --- | --- |
| `unregistered-client` | DENY | Actor is not a registered relying client |
| `client-purpose-not-permitted` | DENY | Client lacks permission for the requested purpose |
| `invalid-subject-or-purpose` | DENY | Subject or supported purpose validation fails |
| `no-consent` | DENY | No matching consent record exists |
| `revoked` | DENY | Matching consent has been withdrawn |
| `active-purpose-matched` | ALLOW | Current consent is active and applicable |

### 6.3 Purpose Limitation

Consent for one processing purpose does not automatically authorize unrelated processing.

For example:

| Processing Request | Decision |
| --- | --- |
| Account authentication with active consent | ALLOW |
| Advertising requested by the demonstration client | DENY |
| Account authentication following revocation | DENY |

The advertising denial demonstrates the relying-client purpose restriction independently of the existence of an active account-authentication consent.

### 6.4 Revocation Enforcement

A subject may revoke an existing consent record.

The consent engine evaluates the current consent state during subsequent verification.

Previously revoked consent cannot be reactivated by modifying its original revocation timestamp.

If a subject grants consent again, a new consent record is created.

### 6.5 Enforcement Boundary

The prototype evaluates and returns authorization decisions for simulated biometric-processing requests.

It does not perform actual biometric recognition or directly control an external biometric-processing engine.

A production relying application must integrate the authorization check into its processing workflow and respect the returned decision.

---

## 7. Database Security and Least Privilege

The PostgreSQL architecture separates schema ownership, application access, and test access.

### 7.1 Database Roles

| Database Role | Responsibility |
| --- | --- |
| `postgres` | Privileged database initialization and maintenance |
| `bioconsent_owner` | Non-login schema and database ownership |
| `bioconsent_app` | Restricted application access |
| `bioconsent_test_app` | Restricted test database access |

The normal application does not connect using the PostgreSQL superuser account.

The storage adapter validates the expected database and role before proceeding with transactional operations.

### 7.2 Database Separation

```mermaid
flowchart TB

    OWNER["bioconsent_owner<br/>Non-login Owner Role"]

    subgraph DEVELOPMENT["Application Database"]
        DEVDB[("bioconsent_dev")]
        DEVROLE["bioconsent_app"]
        DEVROLE -->|"Restricted access"| DEVDB
    end

    subgraph TESTING["Verification Database"]
        TESTDB[("bioconsent_test")]
        TESTROLE["bioconsent_test_app"]
        TESTROLE -->|"Restricted access"| TESTDB
    end

    OWNER -.->|"Ownership"| DEVDB
    OWNER -.->|"Ownership"| TESTDB

    APP["Running Application"]
    TEST["Database Security Verification"]

    APP --> DEVROLE
    TEST --> TESTROLE

    classDef storage fill:#e0eee7,stroke:#39765c,color:#173b2b
    class DEVDB,TESTDB storage
```

Separate application and test databases prevent verification procedures from unnecessarily modifying the application's existing consent history.

### 7.3 Database Permission Matrix

| Operation | Consent Records | Audit Events |
| --- | --- | --- |
| SELECT | Allowed | Allowed |
| INSERT | Restricted columns | Restricted columns |
| UPDATE | Revocation timestamp only | Denied |
| DELETE | Denied | Denied |
| TRUNCATE | Denied | Denied |
| Modify existing subject identity | Denied | Denied |
| Modify existing revocation timestamp | Blocked by trigger | Not applicable |

The application role is not permitted to assume the database owner role or create unauthorized schemas.

### 7.4 Restricted Consent Modification

The application database role receives column-specific privileges.

```sql
GRANT UPDATE (revoked_at)
ON consent_mgmt.consents
TO bioconsent_app;
```

The role cannot directly update the subject identifier, processing purpose, consent identifier, or original creation timestamp.

Database permissions are therefore more restrictive than general table-level update privileges.

### 7.5 Restricted Audit Modification

The application database role can read audit events and insert permitted audit fields.

It cannot modify or remove existing audit records.

```sql
REVOKE UPDATE, DELETE, TRUNCATE
ON consent_mgmt.audit_events
FROM bioconsent_app;
```

These restrictions protect existing audit records against unauthorized modification by the application database role.

They do not establish cryptographic immutability or protection against every database superuser action.

### 7.6 Database Authentication

The containerized PostgreSQL deployment configures password-based host authentication using SCRAM-SHA-256 during initialization.

Database credentials are supplied through externalized environment configuration.

The PostgreSQL connection remains restricted to the application database role during normal service operation.

SCRAM authentication protects the password-authentication exchange but does not, by itself, establish encryption of all database traffic.

### 7.7 Database Security Implementation

- [Database role definitions](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/migrations/mvp3/roles.sql)
- [Database schema and constraints](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/migrations/mvp3/schema.sql)
- [Database grants and restrictions](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/migrations/mvp3/grants.sql)
- [PostgreSQL storage adapter](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/src/biometric_consent/postgres_store.py)

---

## 8. Transactional Integrity and Concurrency

Database transactions protect consistency between consent state and associated audit records.

A successful state-changing operation should not leave the consent record updated while its required audit event is missing.

### 8.1 Transactional Workflow

```mermaid
flowchart TD

    START["Begin Transaction"]

    LOCK["Acquire Advisory Transaction Lock"]

    OPERATION["Evaluate Consent Operation"]

    AUDIT["Append Required Audit Event"]

    RESULT{"Transaction Valid?"}

    COMMIT["Commit Changes"]

    ROLLBACK["Roll Back Changes"]

    RESPONSE["Return Committed Result"]

    FAILURE["Report Failure"]

    START --> LOCK
    LOCK --> OPERATION
    OPERATION --> AUDIT
    AUDIT --> RESULT

    RESULT -->|"Yes"| COMMIT
    RESULT -->|"No"| ROLLBACK

    COMMIT --> RESPONSE
    ROLLBACK --> FAILURE

    classDef success fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef failed fill:#f8e3e3,stroke:#ae4747,color:#641f1f

    class COMMIT,RESPONSE success
    class ROLLBACK,FAILURE failed
```

Unexpected failures cause uncommitted changes to be rolled back.

Expected authorization denials are handled differently: the application can commit the corresponding denial audit event without authorizing the requested operation.

### 8.2 Duplicate Consent Protection

The database uses a partial unique index:

```sql
CREATE UNIQUE INDEX one_active_consent
ON consent_mgmt.consents (subject_id, purpose)
WHERE revoked_at IS NULL;
```

This prevents multiple active consent records for the same subject and purpose.

The database constraint provides an independent safeguard alongside application-level conflict detection.

### 8.3 Revocation Integrity

A database trigger prevents modification of an existing revocation timestamp.

```sql
IF OLD.revoked_at IS NOT NULL
   AND NEW.revoked_at IS DISTINCT FROM OLD.revoked_at
THEN
    RAISE EXCEPTION
        'An existing revocation timestamp cannot be changed'
        USING ERRCODE = '23514';
END IF;
```

The trigger prevents a previously revoked consent record from being reactivated by setting its revocation timestamp back to NULL.

It also prevents rewriting the original revocation timestamp through ordinary restricted database operations.

### 8.4 Concurrency Controls

The PostgreSQL storage adapter uses:

- Explicit database transactions.
- READ COMMITTED isolation.
- Advisory transaction locks.
- Parameterized SQL.
- Database uniqueness constraints.
- Savepoints for recoverable insertion conflicts.

The advisory transaction lock serializes cooperating consent transactions.

This prioritizes consistent behavior and reproducibility over maximum concurrent throughput.

### 8.5 Verified Integrity Behavior

The automated integration suite demonstrated:

- Concurrent duplicate-grant protection.
- Idempotent concurrent revocation.
- Rollback when audit recording fails.
- PostgreSQL conflict recovery.
- Shared storage across application service instances.

Production-scale transaction throughput has not been benchmarked.

---

## 9. Administrator Misuse and Separation of Duties

An important security concern raised by Professor Gregor was whether an administrator could exploit privileged access to override consent or obtain sensitive biometric information.

The project addresses this by distinguishing three administrative boundaries.

### 9.1 Administrative Trust Boundaries

```mermaid
flowchart TB

    ADMIN["Application Administrator"]

    API["Authenticated Application API"]

    RBAC{"Authorized Consent Role?"}

    BLOCK["Consent Override Denied"]

    AUDIT["Denial Event Recorded"]

    INFRA["Privileged VM Administrator"]

    SUPERUSER["PostgreSQL Superuser"]

    HOST["Host / Docker / Application Configuration"]

    DATABASE[("Database and Persistent Volume")]

    ADMIN --> API
    API --> RBAC
    RBAC -->|"No"| BLOCK
    BLOCK --> AUDIT

    INFRA -.->|"Infrastructure privileges"| HOST
    HOST -.-> DATABASE

    SUPERUSER -.->|"Privileged database access"| DATABASE

    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f
    classDef warning fill:#fff0d9,stroke:#a47735,color:#5d411b

    class BLOCK denied
    class INFRA,SUPERUSER,HOST warning
```

### 9.2 Application Administrator

An application administrator is an authenticated principal.

However, that role does not grant permission to:

- Create consent on behalf of a subject.
- Revoke another subject's consent.
- Override an authorization denial.
- Retrieve restricted audit history.

The live cloud smoke test verified administrator override rejection and administrator audit-access rejection.

It also verified that the denied administrative action did not alter the existing consent state.

### 9.3 Restricted Database Account

The restricted application database account is constrained through explicit SQL grants and database safeguards.

Its permissions do not include:

- Deleting consent records.
- Modifying existing audit records.
- Truncating consent or audit tables.
- Assuming the database owner role.
- Creating unauthorized schemas.
- Changing protected consent identity fields.

### 9.4 Privileged Infrastructure Administrator

A fully privileged VM administrator may possess access to:

- The guest operating system.
- Docker administration.
- Application environment configuration.
- Container filesystems.
- Database volumes.
- Application source and deployment configuration.

A PostgreSQL superuser may also possess capabilities beyond those available to restricted application accounts.

Consequently, application-level authorization and database grants do not eliminate the broader infrastructure trust requirement.

### 9.5 Future Administrator-Resistant Architecture

Stronger protection against privileged administrator misuse could involve:

- Independent key management.
- External protected audit infrastructure.
- Separation of infrastructure administration and data ownership.
- Cryptographic integrity verification.
- Hardware-backed trust mechanisms.
- Restricted privileged-access workflows.
- Independently monitored infrastructure changes.
- Privacy-preserving biometric processing.

These are future research directions rather than implemented capabilities of the current prototype.

---

## 10. Auditability and Accountability

Auditability allows relevant consent operations and authorization decisions to be reconstructed.

### 10.1 Audit Event Structure

| Field | Purpose |
| --- | --- |
| Sequence | Database-generated event identifier |
| Timestamp | Time of the recorded operation |
| Action | Type of consent or authorization operation |
| Actor identifier | Authenticated identity associated with the operation |
| Actor role | Trusted application role |
| Subject identifier | Associated synthetic subject, where applicable |
| Purpose | Requested or approved processing purpose |
| Consent identifier | Related consent record, where applicable |
| Outcome | Allow or deny |
| Reason | Explanation of the recorded outcome |

### 10.2 Example Audit History

The following is an illustrative sequence of synthetic audit events.

| Action | Actor | Purpose | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Grant | Subject | Account authentication | ALLOW | Consent recorded |
| Verify | Relying client | Account authentication | ALLOW | `active-purpose-matched` |
| Verify | Relying client | Advertising | DENY | `client-purpose-not-permitted` |
| Revoke | Subject | Account authentication | ALLOW | Consent withdrawn |
| Verify | Relying client | Account authentication | DENY | `revoked` |
| Read audit | Auditor | Not applicable | ALLOW | Authorized audit access |

The descriptive grant, revoke, and audit-read explanations in this table are illustrative labels. The application records its own structured reason values.

### 10.3 Audit Protection

Audit records are protected through restricted database privileges.

Authorized application operations may append audit records.

Existing audit records cannot be updated, deleted, or truncated by the restricted application database account.

### 10.4 Audit Persistence

The final live cloud smoke test verified that:

- Required consent and denial events were recorded.
- Original audit history survived a PostgreSQL restart.
- Original revocation timestamps remained unchanged.

### 10.5 Audit Limitations

The audit system does not currently implement:

- Cryptographic hash chaining.
- Digital signatures for individual audit records.
- Independent external audit replication.
- Write-once storage.
- Comprehensive infrastructure-level activity monitoring.

A compromised application database credential could potentially permit the insertion of fabricated audit events within its granted insertion privileges.

The existing controls restrict modification and removal of stored events but do not independently establish the authenticity of every inserted event.

---

## 11. Cloud Network and Container Security

The application is deployed on Jetstream2 using Docker Compose.

Network exposure is deliberately restricted because the prototype uses demonstration authentication rather than a production identity system.

### 11.1 Network Security Architecture

```mermaid
flowchart TB

    BROWSER["Local Browser<br/>127.0.0.1:18000"]

    TUNNEL["Encrypted SSH Tunnel"]

    subgraph VM["Jetstream2 Ubuntu VM"]

        SSH["SSH Service"]

        LOOPBACK["Host Loopback<br/>127.0.0.1:8000"]

        subgraph DOCKER["Docker Compose Network"]

            APP["Application Container<br/>Non-root Execution"]

            DB[("PostgreSQL Container<br/>Internal Port 5432")]

        end

        VOLUME[("Persistent Database Volume")]

        SSH --> LOOPBACK
        LOOPBACK --> APP
        APP -->|"Restricted Database Role"| DB
        DB --> VOLUME

    end

    BROWSER --> TUNNEL
    TUNNEL --> SSH

    INTERNET["External Application Traffic"]
    BLOCK["No Public Application Port"]

    INTERNET --> BLOCK

    classDef protected fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef denied fill:#f8e3e3,stroke:#ae4747,color:#641f1f

    class TUNNEL,APP,DB protected
    class BLOCK denied
```

### 11.2 Restricted Application Exposure

Docker Compose publishes the application only on the VM loopback interface.

```yaml
ports:
  - "127.0.0.1:8000:8000"
```

The browser accesses the application using SSH local port forwarding.

The application is not configured as a publicly exposed HTTP service.

### 11.3 Database Network Isolation

The PostgreSQL container does not publish its database port to the external host network.

Application-to-database communication occurs through the Docker Compose network.

This reduces external database exposure.

It does not protect the database against all privileged host-level access.

### 11.4 Non-Root Application Execution

The Dockerfile creates a dedicated application user.

```dockerfile
USER bioconsent
```

The application process therefore does not normally execute with root privileges inside its container.

Docker Compose also includes:

```yaml
security_opt:
  - no-new-privileges:true
```

These settings reduce unnecessary application-container privileges.

They do not constitute complete container hardening or protection against a compromised Docker host.

### 11.5 Encryption in Transit

The SSH tunnel encrypts communication between the local SSH client and the remote SSH service.

The browser-to-local-loopback connection and internal application-to-database connection are not configured as separately verified TLS channels.

The prototype does not claim end-to-end TLS across every component.

Production deployment would require comprehensive transport security, including HTTPS and appropriately protected database communication.

### 11.6 Encryption at Rest

The PostgreSQL database uses a persistent Docker volume.

Persistence does not automatically establish encryption at rest.

The current deployment has not independently verified comprehensive storage encryption or application-controlled encryption-key management.

These remain production security requirements.

---

## 12. Credential and Secrets Management

Sensitive configuration values must not be committed to GitHub or included in published demonstration evidence.

### 12.1 Externalized Credentials

The deployment supplies credentials through environment configuration rather than hardcoding them into application source.

Relevant credential categories include:

- Demonstration subject tokens.
- Relying-client tokens.
- Auditor tokens.
- Application administrator tokens.
- PostgreSQL administrative credentials.
- Restricted application database credentials.
- Restricted test database credentials.
- Cloud and SSH authentication credentials.

The repository includes an `.env.example` configuration template.

Actual credential values remain outside source control.

### 12.2 Repository Exclusion Rules

The project uses `.gitignore` rules to exclude sensitive local configuration.

```gitignore
.env
.env.*
!.env.example
*.pem
*.key
clouds.yaml
credentials*
secrets*
```

These rules reduce accidental credential publication but do not guarantee that every sensitive file or value will be excluded.

Manual review and secret scanning remain necessary.

### 12.3 Verified Credential Rotation

During development, an accidental disclosure of demonstration credentials was identified.

The initial corrective procedure included:

1. Generating replacement credentials.
2. Updating the private environment configuration.
3. Recreating only the application container.
4. Preserving the running PostgreSQL container.
5. Verifying rejection of the old credentials.
6. Verifying authentication using the replacement credentials.
7. Confirming the correct role for each replacement credential.
8. Preserving sanitized verification evidence.

The initial verification produced:

| Credential | Old Credential | Replacement Credential |
| --- | --- | --- |
| Subject | HTTP 401 | HTTP 200 |
| Relying client | HTTP 401 | HTTP 200 |
| Auditor | HTTP 401 | HTTP 200 |

```text
ALL CREDENTIAL ROTATION CHECKS PASSED
```

The archived evidence documents this initial rotation only.

A subsequent credential-handling incident was identified, and further rotation was deferred. The earlier verification must not be interpreted as establishing the continued confidentiality of the replacement credentials.

Demonstration credentials should be invalidated or rotated before reuse in any broader-access environment.

### 12.4 Secure Evidence Handling

The project separates private raw evidence from reviewed public verification files.

Published evidence is reviewed for:

- Actual credential values.
- Bearer tokens.
- Passwords.
- Private SSH keys.
- Sensitive configuration.
- Unnecessary personal information.
- Actual biometric information.

Evidence files are normalized where necessary, and SHA-256 manifests support verification of archived file integrity.

### 12.5 Production Secrets Management

Future deployment would benefit from:

- Managed secrets infrastructure.
- Short-lived credentials.
- Automated rotation.
- Centralized identity management.
- Restricted secret-access policies.
- Security monitoring.
- Documented incident-response procedures.

---

## 13. Privacy by Design and Data Minimization

The project applies data minimization by restricting the educational prototype to synthetic identifiers and simulated biometric-processing requests.

### 13.1 Data Collected

The application stores limited information required to demonstrate consent enforcement and accountability.

| Data Category | Stored? |
| --- | --- |
| Synthetic subject identifiers | Yes |
| Consent identifiers | Yes |
| Processing purposes | Yes |
| Grant timestamps | Yes |
| Revocation timestamps | Yes |
| Authorization decisions | Yes |
| Audit metadata | Yes |
| Actual facial images | No |
| Fingerprints | No |
| Iris images | No |
| Biometric templates | No |
| Actual biometric recognition results | No |

### 13.2 Purpose Limitation

Consent is associated with a specific processing purpose.

The application does not treat the existence of a consent record as unrestricted authorization for all biometric-processing operations.

### 13.3 Revocation and Data Retention

Revocation prevents further authorization under the withdrawn consent record.

The system retains consent and audit metadata to support reconstruction of historical authorization decisions.

Revoking authorization must be distinguished from deleting previously collected biometric information.

Because the educational prototype does not store actual biometric samples, it does not demonstrate biometric-template deletion or complete retention-policy enforcement.

A production implementation would require a legally and technically defined retention and deletion policy.

### 13.4 Regulatory and Standards Context

The broader Biometric Contracts research considers:

- General Data Protection Regulation (GDPR).
- Illinois Biometric Information Privacy Act (BIPA).
- Ghana Data Protection Act, 2012 (Act 843).
- ISO/IEC 27560 — Consent record information structure.
- ISO/IEC 24745 — Biometric information protection.
- ISO/IEC 23894 — Artificial intelligence risk management.

These frameworks provide research and design context.

The prototype does not claim formal compliance, certification, or complete implementation of the requirements contained in these laws and standards.

---

## 14. Cloud Shared Responsibility

The project incorporates the shared-responsibility concepts introduced in the Computer Security and Cloud Computing courses.

Jetstream2 provides the underlying cloud infrastructure.

The application developer remains responsible for the security of the guest environment, application implementation, database configuration, and consent-management logic.

### 14.1 Shared-Responsibility Matrix

| Security Responsibility | Cloud Infrastructure Provider | Application Developer |
| --- | --- | --- |
| Physical data-center security | Primary responsibility | No direct control |
| Physical hardware | Primary responsibility | Infrastructure consumer |
| Virtualization infrastructure | Primary responsibility | Uses provided capabilities |
| Guest operating system | Infrastructure support | Configuration and maintenance |
| Application source code | Not responsible | Primary responsibility |
| Application authentication | Not responsible for custom identities | Primary responsibility |
| Consent authorization | Not responsible | Primary responsibility |
| Database access restrictions | Provides underlying infrastructure | Configuration and enforcement |
| Network security | Provides networking mechanisms | Configures application exposure |
| Container configuration | Provides computing resources | Configuration and maintenance |
| Audit protection | Infrastructure capabilities | Application-level implementation |
| Credential management | Provides possible supporting mechanisms | Responsible for project credentials |
| Backup and recovery | Provides possible storage capabilities | Responsible for application recovery design |

The matrix represents the project's architectural division of responsibilities rather than a contractual statement of all Jetstream2 service obligations.

### 14.2 Application of Classroom Security Concepts

| Cloud Security Concept | Project Application |
| --- | --- |
| Defense in depth | Multiple authentication, policy, storage, and network boundaries |
| Least privilege | Restricted PostgreSQL accounts and non-root container execution |
| Separation of duties | Subject, relying client, auditor, and administrator roles |
| Access control | Server-side role and ownership enforcement |
| Data integrity | Transactions, constraints, and protected revocation timestamps |
| Confidentiality | Restricted network exposure and authenticated operations |
| Accountability | Structured audit records and denial events |
| Availability | Container health checks and persistent storage |
| Risk management | Explicit threat model, limitations, and residual risks |

The implementation demonstrates that using cloud infrastructure does not remove the application developer's responsibility for securing application behavior and stored data.

---

## 15. Artificial Intelligence and Security

Artificial intelligence supported software engineering, debugging, testing, and documentation.

It does not operate as an authorization authority within the deployed application.

### 15.1 Separation of AI and Authorization

```mermaid
flowchart LR

    subgraph DEV["Development Environment"]

        LLM["Cline / Gemma 4 / ChatGPT"]

        REVIEW["Student Review"]

        TEST["Independent Verification"]

        CODE["Verified Application Code"]

        LLM --> REVIEW
        REVIEW --> TEST
        TEST --> CODE

    end

    subgraph RUNTIME["Security-Sensitive Runtime"]

        REQUEST["Authenticated Request"]

        ENGINE["Deterministic Consent Engine"]

        DB[("PostgreSQL")]

        DECISION["ALLOW / DENY"]

        REQUEST --> ENGINE
        ENGINE <--> DB
        ENGINE --> DECISION

    end

    CODE -.->|"Versioned implementation"| ENGINE
```

No runtime LLM output influences the consent authorization decision.

### 15.2 AI-Related Engineering Risks

| Risk | Project Response |
| --- | --- |
| Incorrect generated architecture | Compare suggestions against technical requirements |
| Insecure generated code | Review implementation and execute negative tests |
| Incorrect assumptions about persistence | Verify actual database-backed behavior |
| Hallucinated successful deployment | Preserve real terminal and application evidence |
| Incorrect security claims | Distinguish implemented controls from proposed capabilities |
| Probabilistic authorization behavior | Exclude LLMs from the runtime decision path |

### 15.3 Independent Validation

An earlier LLM-generated storage implementation used SQLite rather than satisfying the intended PostgreSQL architecture.

The discrepancy was identified and corrected.

The resulting PostgreSQL implementation was independently tested through integration tests, database security verification, and live cloud application smoke testing.

The project therefore treats AI-generated output as an engineering suggestion requiring validation.

### 15.4 Future Advisory AI Integration

A future consent-language interpretation component could help identify possible processing purposes or ambiguous consent descriptions.

Any such component would require:

- Structured output validation.
- Human review.
- Restricted access to sensitive information.
- Prompt-injection evaluation.
- Predictable mock-service testing.
- Explicit separation from authorization decisions.

This advisory component has not been implemented in the final class prototype.

---

## 16. Security Testing and Verification

Security controls were evaluated through automated tests and live cloud verification.

### 16.1 Automated Security Coverage

The complete local automated regression and integration suite contained 101 successful tests.

Relevant security coverage included:

- Invalid authentication rejection.
- Unauthorized role rejection.
- Subject ownership enforcement.
- Client-purpose restrictions.
- Duplicate consent protection.
- Revocation enforcement.
- Audit-event consistency.
- Concurrent consent operations.
- Transaction rollback.
- PostgreSQL integration.

The 101 tests represent the complete regression and integration suite, not exclusively security-specific tests.

### 16.2 Live PostgreSQL Security Verification

Sixteen database security checks passed against the restricted PostgreSQL test environment deployed on Jetstream2.

| No. | Security Verification | Result |
| --- | --- | --- |
| 1 | Restricted Psycopg connection | PASS |
| 2 | Consent insertion with generated identity | PASS |
| 3 | Audit insertion with generated sequence | PASS |
| 4 | Duplicate active consent blocked | PASS |
| 5 | Subject identity modification blocked | PASS |
| 6 | Consent deletion blocked | PASS |
| 7 | Consent truncation blocked | PASS |
| 8 | Audit modification blocked | PASS |
| 9 | Audit deletion blocked | PASS |
| 10 | Audit truncation blocked | PASS |
| 11 | Authorized database revocation update | PASS |
| 12 | Unauthorized consent reactivation blocked | PASS |
| 13 | Revocation timestamp modification blocked | PASS |
| 14 | Database owner role assumption blocked | PASS |
| 15 | Unauthorized schema creation blocked | PASS |
| 16 | Synthetic test records rolled back | PASS |

```text
ALL 16 DATABASE SECURITY CHECKS PASSED
Exit code: 0
```

### 16.3 PostgreSQL Error Codes

The database security verification recorded specific PostgreSQL error codes.

| SQLSTATE | Meaning in Verification |
| --- | --- |
| 23505 | Duplicate active consent rejected by uniqueness enforcement |
| 42501 | Operation rejected because of insufficient privileges |
| 23514 | Revocation integrity safeguard rejected the modification |

These responses provide evidence of database-level enforcement rather than relying exclusively on application-interface restrictions.

### 16.4 Live Application Security Verification

The final Jetstream2 application smoke test completed 21 successful checks.

Security-related results included:

| Operation | Verified Result |
| --- | --- |
| Restricted application database connection | PASS |
| Unauthenticated grant rejection | PASS |
| Default or revoked consent denial | PASS |
| Authenticated consent creation | PASS |
| Authorized processing | PASS |
| Unauthorized processing purpose denial | PASS |
| Duplicate active consent rejection | PASS |
| Administrator override rejection | PASS |
| Administrator audit-access rejection | PASS |
| Consent preservation after denied administrator action | PASS |
| Authorized revocation | PASS |
| Revoked consent denial | PASS |
| Required denial audit events | PASS |
| Audit history persistence | PASS |
| Revocation timestamp preservation | PASS |

These checks form part of the complete 21-check cloud smoke procedure.

```text
Total checks passed: 21
Elapsed seconds: 5.77
ALL LIVE CLOUD APPLICATION SMOKE CHECKS PASSED
Exit code: 0
```

### 16.5 Security Evidence

- [Complete automated regression results](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-063535-mvp3e-nWFY7y)
- [Live PostgreSQL security verification](https://github.com/cloudmesh-ai-luc/AnieWall/blob/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4/bioconsent-evidence/cloud-postgres-security.txt)
- [Final cloud smoke-test results](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/smoke-cloud.txt)
- [Initial credential rotation verification](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/token-rotation-verification.txt)
- [Final deployment evidence archive](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)

---

## 17. Implemented Controls and Remaining Limitations

The following table distinguishes verified implementation from future production requirements.

| Security Capability | Status |
| --- | --- |
| Demonstration bearer authentication | Implemented |
| Server-side role enforcement | Implemented and tested |
| Subject ownership checks | Implemented and tested |
| Purpose-specific authorization | Implemented and tested |
| Default-deny consent verification | Implemented and tested |
| Consent revocation | Implemented and tested |
| Restricted database privileges | Implemented and tested |
| Transactional consent and audit recording | Implemented and tested |
| Duplicate active consent prevention | Implemented and tested |
| Revocation timestamp protection | Implemented and tested |
| Restricted audit modification | Implemented and tested |
| Administrator override rejection | Implemented and tested |
| SSH-tunneled browser access | Demonstrated |
| Loopback-only application publication | Implemented |
| Non-root application container | Configured |
| Persistent database volume | Implemented and tested |
| Initial credential invalidation | Verified |
| Production identity provider | Not implemented |
| Public HTTPS deployment | Not implemented |
| Comprehensive database transport encryption | Not verified |
| Comprehensive encryption at rest | Not verified |
| Managed secrets infrastructure | Not implemented |
| Cryptographic audit immutability | Not implemented |
| Full infrastructure administrator resistance | Not implemented |
| Distributed revocation propagation | Not implemented |
| Disaster recovery | Not verified |
| Independent penetration testing | Not performed |
| Comprehensive legal compliance | Not established |

The current security evaluation supports the project's educational and research objectives.

It does not establish production readiness.

---

## 18. Security Summary

The Cloud-Native Biometric Consent and Audit Platform demonstrates how security and privacy controls can be integrated into a working cloud application.

The implementation combines authentication, role-based authorization, deterministic policy enforcement, least-privilege database access, transactional integrity, restricted audit modification, and controlled cloud network exposure.

The security architecture explicitly addresses administrative misuse while recognizing the continued trust placed in privileged infrastructure administrators.

Independent verification established that the application rejects unauthorized consent operations, enforces processing-purpose restrictions, preserves revocation integrity, restricts database privileges, and maintains audit history across container restarts.

The use of synthetic data reduces the privacy risks associated with demonstrating biometric consent-management concepts.

The platform establishes a technical foundation for future Biometric Contracts research into distributed consent enforcement, stronger audit integrity, privacy-preserving biometric processing, and administrator-resistant cloud architectures.

---

## Related Documentation

- [Complete Project Report](project/project.md)
- [System Architecture](architecture.md)
- [Cloud Security and Shared Responsibility](cloud-security-shared-responsibility.md)
- [GitHub Repository](https://github.com/cloudmesh-ai-luc/AnieWall)

---

**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago  
December 2026
