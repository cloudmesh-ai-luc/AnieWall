# Cloud Deployment and Infrastructure

## Cloud-Native Biometric Consent and Audit Platform

**Project:** Biometric Contracts  
**Author:** Stephanie Wallace  
**Course:** CS 388/488 — Cloud Computing, DevOps, and AI  
**Institution:** Loyola University Chicago  
**Last Updated:** December 9, 2026  
**Deployment Status:** Successfully deployed and technically verified

---

## 1. Cloud Deployment Overview

The Cloud-Native Biometric Consent and Audit Platform operates on a Jetstream2 OpenStack virtual machine provisioned using the Cloudmesh infrastructure-management framework.

The deployment demonstrates practical application of cloud computing concepts, including:

- Infrastructure as a Service.
- Cloud provider abstraction.
- Virtual machine provisioning.
- SSH authentication and remote administration.
- Virtual networking.
- Containerized application deployment.
- Persistent database storage.
- Service health monitoring.
- Independent infrastructure verification.
- Live cloud application smoke testing.

The final implementation operates on one verified non-local cloud environment.

The original multi-cloud proposal remains a potential direction for the broader Biometric Contracts research rather than an implemented deployment capability.

---

## 2. Cloud Provider Selection

### 2.1 Jetstream2

Jetstream2 provides cloud computing infrastructure supporting research and educational workloads.

The platform uses OpenStack to provide virtual computing resources, networking, storage, and infrastructure-management capabilities.

Jetstream2 was selected for the final application deployment because it provided a working non-local cloud environment in which the application could be provisioned, deployed, and independently verified.

### 2.2 Relationship to Course Infrastructure

The Cloud Computing and DevOps course introduced several infrastructure environments.

| Environment | Infrastructure Category | Relationship to Final Project |
| --- | --- | --- |
| Multipass | Local virtual machines | Separate course development and testing |
| Chameleon | Research cloud infrastructure | Considered during project planning |
| Jetstream2 | OpenStack research cloud | Final application deployment |
| Microsoft Azure | Public cloud | Considered but not used for final deployment |

The individual Biometric Contracts project is distinct from the separate Cloudmesh provider-development and provider-testing assignments.

### 2.3 Final Deployment Scope

Following the instructor's guidance, the project prioritized a working application on at least one non-local cloud.

The final architecture therefore demonstrates a verified Jetstream2 deployment rather than an incomplete multi-cloud implementation.

---

## 3. Cloud Infrastructure Architecture

```mermaid
flowchart TB

    subgraph LOCAL["Local Development Environment"]

        VSCODE["VS Code and Cline"]
        GIT["Git and GitHub"]
        CMX["Cloudmesh"]
        SDK["OpenStack SDK"]
        SSH["SSH Client"]

        VSCODE --> GIT
        CMX --> SDK

    end

    subgraph CLOUD["Jetstream2 Cloud"]

        OPENSTACK["OpenStack Infrastructure"]

        subgraph VM["Ubuntu Virtual Machine"]

            DOCKER["Docker Engine"]

            subgraph SERVICES["Docker Compose Services"]

                APP["FastAPI Application"]
                DB[("PostgreSQL Database")]

                APP --> DB

            end

            VOLUME[("Persistent Docker Volume")]

            DOCKER --> APP
            DOCKER --> DB
            DB --> VOLUME

        end

        OPENSTACK --> VM

    end

    SDK -->|"Provision infrastructure"| OPENSTACK
    SSH -->|"Remote administration"| VM
    GIT -.->|"Versioned application source"| VM

    classDef local fill:#e8eef5,stroke:#355779,color:#172d43
    classDef application fill:#dceaf5,stroke:#35658c,color:#172d43
    classDef storage fill:#e0eee7,stroke:#39765c,color:#173b2b

    class VSCODE,GIT,CMX,SDK,SSH local
    class DOCKER,APP application
    class DB,VOLUME storage
```

Cloudmesh manages infrastructure provisioning.

Docker Compose manages application and database services within the provisioned virtual machine.

These are distinct responsibilities.

---

## 4. Deployment Environment

### 4.1 Local Development Environment

| Component | Configuration |
| --- | --- |
| Host operating system | Windows 10 |
| Development environment | Visual Studio Code |
| Command-line interface | Git Bash |
| Source control | Git and GitHub |
| Python runtime | Python 3.15.2 |
| Environment management | Isolated Python virtual environments |
| AI engineering assistant | Cline with Gemma 4 |
| Infrastructure framework | Cloudmesh |

Separate Python virtual environments were maintained for Cloudmesh development and the Biometric Contracts application.

This reduced unnecessary coupling between the infrastructure-management dependencies and application-development dependencies.

### 4.2 Jetstream2 Virtual Machine

| Infrastructure Component | Configuration |
| --- | --- |
| Cloud provider | Jetstream2 |
| Infrastructure platform | OpenStack |
| Cloudmesh provider | jetstream |
| Requested instance image | Featured-Ubuntu24 |
| Instance flavor | m3.small |
| Guest operating system | Ubuntu 24.04.5 LTS |
| Virtual CPUs | 2 |
| Allocated memory | 6 GiB |
| Storage allocation | 20 GB |
| SSH user | ubuntu |
| Docker Engine | 29.1.3 |
| Docker Compose | 2.40.3 |
| Git | 2.43.0 |

The virtual machine environment was independently inspected before application deployment.

### 4.3 Application Runtime

| Application Component | Configuration |
| --- | --- |
| Application language | Python 3.15.2 |
| Web framework | FastAPI |
| ASGI server | Uvicorn |
| Database | PostgreSQL 17 |
| Database driver | Psycopg 3.3.10 |
| Application image | bioconsent-app:mvp4 |
| Database image | postgres:17-bookworm |
| Container management | Docker Compose |

---

## 5. Cloudmesh Infrastructure Provisioning

### 5.1 Cloudmesh Framework

Cloudmesh provides a unified infrastructure-management framework for working with different virtual machine providers.

The project uses the Cloudmesh Jetstream provider to interact with the OpenStack cloud infrastructure.

The infrastructure-management framework remains separate from the application-specific consent engine.

### 5.2 Verified Cloudmesh Revision

The provisioning procedure used the Cloudmesh `dev4` branch at the following source revision:

```text
93efff4f9b57eb1ed0aba91d25a92ad464299b61
```

The provisioning script verifies the expected Cloudmesh revision before attempting infrastructure creation.

This reduces the risk of silently executing against an incompatible or unverified provider implementation.

### 5.3 Provisioning Script

The executed infrastructure procedure is preserved in:

```text
scripts/provision-jetstream.sh
```

[View the provisioning script](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/scripts/provision-jetstream.sh)

The script performs the following preflight checks:

1. Verify the expected Cloudmesh source revision.
2. Select the Jetstream cloud configuration.
3. Verify required provider configuration values.
4. Confirm that the configured local SSH key exists.
5. Confirm that the VM name is not already in use.
6. Confirm that the configured SSH key is registered with the cloud provider.
7. Invoke the Cloudmesh Jetstream provider.
8. Attempt subsequent infrastructure-state verification.
9. Preserve timestamped provisioning evidence.

### 5.4 Provider Abstraction

The provisioning script uses the Cloudmesh provider interface:

```python
from cloudmesh.ai.vm.providers import get_provider

provider = get_provider("jetstream")

result = provider.start(
    name=name,
    image="Featured-Ubuntu24",
    flavor="m3.small",
    assign_ip=True,
)
```

This demonstrates provider abstraction through the Cloudmesh Python interface.

The direct provider interface was used because the inspected Cloudmesh CLI did not expose the required image and flavor overrides through its VM start command.

### 5.5 Infrastructure Provisioning Workflow

```mermaid
flowchart TD

    START["Infrastructure Provisioning Request"]

    VERSION{"Expected Cloudmesh Revision?"}

    CONFIG{"Required Cloud Configuration Available?"}

    KEY{"SSH Key Exists and Registered?"}

    NAME{"VM Name Available?"}

    CREATE["Cloudmesh Jetstream Provider.start"]

    OPENSTACK["OpenStack VM Creation"]

    INSPECT["Independent Infrastructure Inspection"]

    STATUS{"VM ACTIVE?"}

    SSH{"Direct SSH Successful?"}

    READY["VM Ready for Application Deployment"]

    STOP["Stop and Investigate"]

    START --> VERSION

    VERSION -->|"No"| STOP
    VERSION -->|"Yes"| CONFIG

    CONFIG -->|"No"| STOP
    CONFIG -->|"Yes"| KEY

    KEY -->|"No"| STOP
    KEY -->|"Yes"| NAME

    NAME -->|"No"| STOP
    NAME -->|"Yes"| CREATE

    CREATE --> OPENSTACK
    OPENSTACK --> INSPECT
    INSPECT --> STATUS

    STATUS -->|"No"| STOP
    STATUS -->|"Yes"| SSH

    SSH -->|"No"| STOP
    SSH -->|"Yes"| READY

    classDef ready fill:#e0eee7,stroke:#39765c,color:#173b2b
    classDef failed fill:#f8e3e3,stroke:#ae4747,color:#641f1f

    class READY ready
    class STOP failed
```

The diagram combines the provisioning script's preflight logic with the independent verification procedure actually used during deployment.

---

## 6. Infrastructure Verification and Troubleshooting

### 6.1 Provisioning Outcome

Cloudmesh successfully initiated the creation of the Jetstream2 virtual machine.

The virtual machine entered the ACTIVE state and received network access.

However, the automated SSH verification stage stalled.

The complete provisioning script did not produce a confirmed successful termination through its original execution path.

The project therefore used independent verification rather than claiming that the entire automated provisioning procedure completed successfully.

### 6.2 Independent Virtual Machine Inspection

The virtual machine was independently inspected using the Cloudmesh VM information command.

```bash
cmx vm info swallace6-bioconsent-mvp4
```

The inspection established that the intended virtual machine existed and was in the ACTIVE state.

### 6.3 Direct SSH Verification

Direct SSH connectivity was subsequently established.

The independent SSH connection confirmed that the guest operating system was accessible.

A generic connection command is:

```bash
ssh -o ConnectTimeout=10 \
    -o ConnectionAttempts=1 \
    -o IdentitiesOnly=yes \
    -i ~/.ssh/id_ed25519 \
    ubuntu@<JETSTREAM_VM_IP>
```

The actual cloud address is not required in this documentation.

The command requires an authorized cloud account, registered SSH key, and the address of the intended virtual machine.

SSH host-key verification should be performed through a trusted infrastructure channel before accepting an unfamiliar host identity.

### 6.4 Infrastructure Verification Results

| Verification | Result |
| --- | --- |
| Cloudmesh revision check | Passed |
| Required provider configuration | Passed |
| Local SSH key availability | Passed |
| Registered cloud SSH key | Passed |
| VM creation | Confirmed |
| Floating IP assignment | Confirmed |
| VM ACTIVE state | Confirmed |
| Automated Cloudmesh SSH completion | Not confirmed |
| Independent direct SSH | Successful |
| Guest environment inspection | Successful |
| Application deployment | Successful |

### 6.5 Engineering Lesson

A provider operation may create infrastructure successfully while its subsequent verification procedure stalls or fails.

Infrastructure creation, infrastructure availability, SSH connectivity, application deployment, and application correctness must therefore be verified separately.

The precise cause of the automated SSH verification stall was not conclusively established.

---

## 7. Virtual Machine Preflight

Before deploying the application, the virtual machine was inspected to confirm that the required runtime environment was available.

### 7.1 Environment Inspection

Representative inspection commands include:

```bash
cat /etc/os-release
```

```bash
free -h
```

```bash
nproc
```

```bash
df -h /
```

```bash
docker --version
docker compose version
git --version
```

```bash
cloud-init status
```

These checks establish whether the guest operating system, available resources, container tools, and infrastructure initialization are suitable for application deployment.

### 7.2 Recorded Environment

The inspection established that:

- Ubuntu 24.04.5 LTS was available.
- The virtual machine had two virtual CPUs.
- The allocated memory was approximately 6 GiB.
- Docker Engine was installed.
- Docker Compose was available.
- Git was installed.
- Cloud initialization had completed.
- Authorized administrative access was available.

### 7.3 Evidence

[Virtual machine preflight evidence](https://github.com/cloudmesh-ai-luc/AnieWall/blob/mvp4-verified/assignments/reports/evidence/2026-12-09-biometric-mvp4/bioconsent-vm-preflight.txt)

---

## 8. Containerized Application Deployment

### 8.1 Containerization Strategy

Docker packages the Python application, runtime dependencies, and browser assets into a deployable container image.

The application and database are managed as independent services.

```mermaid
flowchart TB

    SOURCE["Versioned GitHub Source"]

    DOCKERFILE["Dockerfile"]

    BUILD["Docker Image Build"]

    IMAGE["bioconsent-app:mvp4"]

    COMPOSE["Docker Compose"]

    subgraph VM["Jetstream2 Virtual Machine"]

        APP["Application Container"]

        DB[("PostgreSQL Container")]

        VOLUME[("Persistent Database Volume")]

        APP -->|"Internal service connection"| DB
        DB --> VOLUME

    end

    ENV["Private Environment Configuration"]

    SOURCE --> DOCKERFILE
    DOCKERFILE --> BUILD
    BUILD --> IMAGE
    IMAGE --> COMPOSE

    ENV --> COMPOSE

    COMPOSE --> APP
    COMPOSE --> DB
```

### 8.2 Application Dockerfile

The application container uses the Python base image:

```dockerfile
FROM python:3.15.2-slim-trixie
```

The application source and package configuration are copied into the container.

The Dockerfile installs application dependencies and performs a dependency consistency check.

A dedicated application account is created, and the container runs using:

```dockerfile
USER bioconsent
```

The application is started through Uvicorn using a FastAPI application factory.

### 8.3 PostgreSQL Container

The database service uses:

```yaml
image: postgres:17-bookworm
```

The database provides persistent storage for consent records and audit events.

The PostgreSQL container initializes the required schema, database roles, and permissions when a fresh database volume is created.

### 8.4 Docker Compose Configuration

The Compose configuration defines two principal services.

| Service | Function |
| --- | --- |
| app | FastAPI, deterministic consent engine, and browser interface |
| db | PostgreSQL consent and audit persistence |

The configuration also defines:

- Service dependencies.
- Health checks.
- Private environment variables.
- Internal service networking.
- Persistent database storage.
- Restricted application port publication.
- Additional application-container privilege restrictions.

### 8.5 Deployment Source

- [Application Dockerfile](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/Dockerfile)
- [Docker Compose configuration](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/compose.yaml)
- [Environment configuration template](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/.env.example)

---

## 9. Docker Build Troubleshooting

### 9.1 Initial Build Challenge

The initial application image build encountered an unavailable Docker Buildx component.

Attempts to obtain the missing component were affected by package mirror availability.

Replacing or upgrading the working Docker installation was not necessary for demonstrating the application's functionality.

### 9.2 Successful Build Fallback

The application image was successfully built using Docker's legacy builder.

```bash
sudo env DOCKER_BUILDKIT=0 \
    docker build -t bioconsent-app:mvp4 .
```

This fallback was used in the actual deployment environment.

The successful build included installation of the application package and its runtime dependencies.

### 9.3 Independent Build Verification

The resulting image was subsequently validated through:

- Successful container startup.
- Application health checks.
- Database connectivity.
- PostgreSQL security verification.
- Authenticated consent operations.
- Live cloud application smoke testing.

Successful image creation alone was not treated as proof of application correctness.

### 9.4 Remaining Build Environment Limitation

The legacy Docker builder resolved the immediate deployment requirement.

A maintained BuildKit and Buildx environment remains preferable for future deployment pipelines.

The project does not claim that the missing Buildx component was repaired.

---

## 10. PostgreSQL Initialization

### 10.1 Database Initialization Script

The database container uses:

```text
deploy/postgres/10-bioconsent-init.sh
```

[View PostgreSQL initialization script](https://github.com/cloudmesh-ai-luc/AnieWall/blob/65b2f20/deploy/postgres/10-bioconsent-init.sh)

The initialization script applies the required SQL migration files during fresh database initialization.

### 10.2 Database Migration Structure

| Migration | Responsibility |
| --- | --- |
| roles.sql | Create dedicated databases and restricted roles |
| schema.sql | Create tables, constraints, indexes, and triggers |
| grants.sql | Configure application database privileges |

The initialization procedure creates separate application and verification databases.

| Database | Restricted Role | Purpose |
| --- | --- | --- |
| bioconsent_dev | bioconsent_app | Running application |
| bioconsent_test | bioconsent_test_app | Independent database verification |

### 10.3 Initialization Workflow

```mermaid
flowchart TD

    START["Fresh PostgreSQL Volume"]

    ROLES["Execute roles.sql"]

    DATABASES["Create Application and Test Databases"]

    SCHEMA["Execute schema.sql for Each Database"]

    GRANTS["Execute grants.sql for Each Database"]

    AUTH["Configure Restricted Role Authentication"]

    MARKER["Create Initialization Completion Marker"]

    HEALTH["Database Health Check"]

    APP["Application Service Starts"]

    START --> ROLES
    ROLES --> DATABASES
    DATABASES --> SCHEMA
    SCHEMA --> GRANTS
    GRANTS --> AUTH
    AUTH --> MARKER
    MARKER --> HEALTH
    HEALTH --> APP
```

The application service depends on the database service reaching a healthy state.

### 10.4 Persistent Database Volume

The PostgreSQL service uses:

```yaml
volumes:
  - postgres_data:/var/lib/postgresql/data
```

The Compose-managed volume is named:

```text
bioconsent_postgres_data
```

The volume allows the application and database containers to be restarted without intentionally deleting the existing database contents.

Database initialization scripts are designed for fresh database initialization. They are not intended to be repeatedly executed against an existing initialized database.

---

## 11. Environment Configuration and Secrets

The application uses externalized configuration rather than hardcoded credentials.

### 11.1 Required Environment Variables

| Variable | Purpose |
| --- | --- |
| POSTGRES_PASSWORD | PostgreSQL administrative authentication |
| BIOCONSENT_DB_PASSWORD | Restricted application database password |
| BIOCONSENT_TEST_PASSWORD | Restricted verification database password |
| BIOCONSENT_SUBJECT_TOKEN | Demonstration subject authentication |
| BIOCONSENT_CLIENT_TOKEN | Demonstration relying-client authentication |
| BIOCONSENT_AUDITOR_TOKEN | Demonstration auditor authentication |
| BIOCONSENT_ADMIN_TOKEN | Demonstration administrator authentication |
| BIOCONSENT_SUBJECT_ID | Synthetic demonstration identity |

The environment template is available in the repository.

Actual credentials must be generated and maintained privately.

### 11.2 Configuration Security

The deployment excludes the actual `.env` file from source control.

Private SSH keys, cloud credentials, passwords, and bearer tokens must not appear in published documentation or verification logs.

The initial credential rotation was independently verified.

A subsequent credential-handling incident means the replacement credentials must not be assumed to remain confidential. Further rotation or invalidation is required before broader access or reuse.

### 11.3 Production Limitations

Environment-based configuration is suitable for this restricted educational demonstration.

A production deployment would require stronger secrets-management infrastructure, automated credential rotation, appropriately scoped credentials, and production identity management.

---

## 12. Cloud Networking and SSH Tunneling

### 12.1 Application Access Architecture

```mermaid
flowchart LR

    BROWSER["Local Browser<br/>127.0.0.1:18000"]

    SSH["Encrypted SSH Tunnel"]

    subgraph VM["Jetstream2 Virtual Machine"]

        LOOPBACK["Host Loopback<br/>127.0.0.1:8000"]

        APP["Application Container<br/>Port 8000"]

        DB[("PostgreSQL<br/>Internal Port 5432")]

        LOOPBACK --> APP
        APP --> DB

    end

    BROWSER --> SSH
    SSH --> LOOPBACK
```

### 12.2 Application Port Binding

The Compose configuration publishes the application using:

```yaml
ports:
  - "127.0.0.1:8000:8000"
```

The application is not configured for direct public HTTP access.

### 12.3 SSH Local Port Forwarding

The browser connects to the remote application through SSH local port forwarding.

A reproducible command template is:

```bash
ssh -N \
    -o ExitOnForwardFailure=yes \
    -L 127.0.0.1:18000:127.0.0.1:8000 \
    -i ~/.ssh/id_ed25519 \
    ubuntu@<JETSTREAM_VM_IP>
```

The local browser then accesses:

```text
http://127.0.0.1:18000
```

The SSH connection forwards browser requests to the remote virtual machine's loopback-bound application port.

The forwarding session must remain active while the browser accesses the deployed application.

### 12.4 Database Network Isolation

The database container does not publish PostgreSQL port 5432 to an external host port.

The application connects using the internal Compose service name:

```text
db
```

The restricted database role remains responsible for enforcing authorized database operations.

### 12.5 Security Boundary

Network isolation and SSH tunneling reduce external exposure.

They do not independently establish protection against every privileged infrastructure administrator, comprehensive firewall security, or production end-to-end TLS.

Further discussion is available in the [Security and Privacy Architecture](security.md).

---

## 13. Deployment and Service Health

### 13.1 Service Inspection

Running services can be inspected using:

```bash
sudo docker compose ps
```

This command provides container status, health information, and published port configuration.

### 13.2 Application Health Endpoint

The application exposes a liveness endpoint:

```bash
curl --fail --silent --show-error \
    http://127.0.0.1:8000/health
```

The verified response was:

```json
{"status":"ok"}
```

### 13.3 Deployment Information Endpoint

The application also exposes deployment information:

```bash
curl --fail --silent --show-error \
    http://127.0.0.1:8000/system/info
```

The verified response was:

```json
{"storage":"postgres","build":"738373f0efd7"}
```

The storage value confirms that the deployed application reports PostgreSQL as its configured storage backend.

The build value is an application source fingerprint rather than a Git commit hash.

### 13.4 Verified Service Status

The archived health inspection recorded:

| Service | Recorded Status |
| --- | --- |
| bioconsent-app-1 | Healthy |
| bioconsent-db-1 | Healthy |
| Application liveness | OK |
| Storage backend | PostgreSQL |
| Application host port | Loopback-only port 8000 |
| Database host port | Not published |

The verification was recorded on December 9, 2026, at 13:51:21 UTC.

These are archived verification results rather than a continuous availability guarantee.

---

## 14. Controlled Application Redeployment

The redesigned operational browser interface was deployed after completing the local regression and integration verification.

### 14.1 Tested Application Revision

```text
65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1
```

The cloud virtual machine was updated to this exact application source revision before rebuilding the application image.

### 14.2 Updated Container Image

The updated application image was built and subsequently verified as the image running in the application container.

### 14.3 Application-Only Replacement

The application service was recreated independently of PostgreSQL.

The executed service replacement command was:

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

This procedure used the previously built application image.

The database container was intentionally preserved during the application replacement.

### 14.4 Redeployment Verification

The archived deployment verification established:

```text
PASS: Original database container preserved
PASS: PostgreSQL was not restarted
PASS: Updated application image is running
Exit code: 0
```

### 14.5 Redeployment Architecture

```mermaid
flowchart LR

    subgraph BEFORE["Before Application Update"]

        OLD["Original Application Container"]

        DB1[("Running PostgreSQL")]

        OLD --> DB1

    end

    BUILD["Build Updated Application Image"]

    subgraph AFTER["After Application Update"]

        NEW["Updated Application Container"]

        DB2[("Same PostgreSQL Container")]

        NEW --> DB2

    end

    OLD -.-> BUILD
    BUILD --> NEW

    DB1 -.->|"Preserved during update"| DB2
```

The diagram represents controlled application replacement without restarting the database.

A separate subsequent smoke test deliberately restarted the application and PostgreSQL containers to verify persistence.

---

## 15. Live Cloud Application Verification

### 15.1 Verification Objective

The live cloud smoke test verifies that essential application behavior operates correctly in the deployed Jetstream2 environment.

It is distinct from local unit testing and the separate Cloudmesh VM-provider smoke tests performed for course assignments.

### 15.2 Verified Cloud Operations

The final application smoke test verified:

- Restricted database connectivity.
- Application availability.
- Browser resource availability.
- Unauthenticated request rejection.
- Default-deny consent behavior.
- Authenticated consent creation.
- Authorized processing verification.
- Unauthorized purpose rejection.
- Duplicate consent rejection.
- Administrator override rejection.
- Restricted audit access.
- Consent persistence after application restart.
- Consent revocation.
- Post-revocation processing denial.
- Database restart persistence.
- Original audit history preservation.
- Original revocation timestamp preservation.

### 15.3 Recorded Results

```text
Total checks passed: 21
Elapsed seconds: 5.77
ALL LIVE CLOUD APPLICATION SMOKE CHECKS PASSED
Exit code: 0
```

The recorded duration describes the smoke verification procedure.

It is not a production performance benchmark.

### 15.4 Persistence Verification

```mermaid
sequenceDiagram

    participant TEST as Smoke Test
    participant APP as Application
    participant DB as PostgreSQL
    participant VOL as Persistent Volume

    TEST->>APP: Grant synthetic consent
    APP->>DB: Commit consent and audit
    DB->>VOL: Persist records

    TEST->>APP: Restart application
    TEST->>APP: Verify active consent
    APP->>DB: Retrieve consent
    APP-->>TEST: ALLOW

    TEST->>APP: Revoke consent
    APP->>DB: Commit revocation and audit
    DB->>VOL: Persist changes

    TEST->>DB: Restart PostgreSQL
    DB->>VOL: Recover persistent data

    TEST->>APP: Verify revoked consent
    APP->>DB: Retrieve revoked consent
    APP-->>TEST: DENY

    TEST->>APP: Retrieve audit history
    APP-->>TEST: Original records preserved
```

The verified behavior establishes persistence across service restarts.

It does not establish recovery following destruction of the virtual machine or database volume.

---

## 16. Deployment Evidence and Reproducibility

### 16.1 Verified Checkpoints

| Checkpoint | Reference |
| --- | --- |
| Cloudmesh infrastructure revision | 93efff4 |
| Original verified MVP 4 implementation | mvp4-verified |
| Final tested application revision | 65b2f20 |
| Final deployment evidence commit | 285203a |
| Application source fingerprint | 738373f0efd7 |

Source revisions and evidence commits serve different purposes.

The application revision identifies the deployed and tested implementation.

The evidence commit records subsequently collected verification artifacts.

Documentation changes do not require application redeployment unless they affect the packaged runtime.

### 16.2 Archived Deployment Evidence

The final deployment evidence is maintained under:

```text
assignments/reports/evidence/2026-12-09-biometric-final/
```

The archive includes:

| File | Purpose |
| --- | --- |
| commit.txt | Exact deployed application revision |
| docker-build.txt | Application image build evidence |
| startup.txt | Controlled application replacement verification |
| smoke-cloud.txt | Final live cloud smoke-test results |
| final-health-verification.txt | Container health and deployment information |
| token-rotation-verification.txt | Initial credential invalidation verification |
| SHA256SUMS | Evidence integrity manifest |
| .gitattributes | Consistent evidence line-ending configuration |

### 16.3 Evidence Integrity Verification

From within the evidence directory:

```bash
sha256sum -c SHA256SUMS
```

This checks whether the archived evidence files match their recorded hashes.

The hashes support archive consistency verification but do not independently prove the authenticity of the original test execution.

### 16.4 Evidence References

- [Original verified MVP 4 checkpoint](https://github.com/cloudmesh-ai-luc/AnieWall/tree/mvp4-verified)
- [Final tested application revision](https://github.com/cloudmesh-ai-luc/AnieWall/tree/65b2f20d3eec2fd29f418b4c52fe77ab84ae50e1)
- [Final deployment evidence archive](https://github.com/cloudmesh-ai-luc/AnieWall/tree/285203a/assignments/reports/evidence/2026-12-09-biometric-final)
- [Final cloud smoke-test output](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/smoke-cloud.txt)
- [Application redeployment verification](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/startup.txt)
- [Final service health verification](https://github.com/cloudmesh-ai-luc/AnieWall/blob/285203a/assignments/reports/evidence/2026-12-09-biometric-final/final-health-verification.txt)

---

## 17. Cloud Resource Management

Cloud infrastructure resources must be managed responsibly throughout the deployment lifecycle.

### 17.1 Resource Usage

The project uses a single Jetstream2 virtual machine for the application and database services.

The architecture avoids unnecessary infrastructure duplication.

The provisioning script explicitly checks for an existing virtual machine with the intended name before attempting creation.

### 17.2 Safe Service Management

Application service management must be distinguished from database destruction.

Restarting or replacing an application container does not require deleting the persistent database volume.

The command:

```bash
docker compose down -v
```

must not be used against the active demonstration environment because the volume-removal option can destroy stored database contents.

### 17.3 Infrastructure Cleanup

Following completion of the classroom demonstration, resource cleanup should include:

- Confirm that required evidence has been archived.
- Invalidate demonstration credentials.
- Determine whether retained database state is needed.
- Stop application services when no longer required.
- Identify the exact project virtual machine.
- Release project-specific cloud resources when authorized.
- Confirm that unrelated shared-project resources remain unaffected.

Final infrastructure cleanup has not been reported as completed.

The virtual machine is retained for the scheduled classroom demonstration.

---

## 18. Deployment Challenges and Engineering Decisions

| Challenge | Engineering Response | Outcome |
| --- | --- | --- |
| Required VM image and flavor overrides | Direct Cloudmesh provider interface | VM provisioned |
| Automated SSH verification stalled | Independent VM inspection and direct SSH | Connectivity confirmed |
| Docker Buildx unavailable | Legacy Docker builder fallback | Application image built |
| Package mirror errors | Preserve existing working Docker environment | Deployment continued |
| Database persistence during application update | Recreate only application service | Database preserved |
| Credential-handling incident | Initial rotation and invalidation checks | Initial rotation verified |
| Need for live application verification | Dedicated cloud smoke-test script | 21 checks passed |
| Windows and Linux evidence formatting differences | Normalize line endings and regenerate hashes | Evidence archive verified |

The engineering approach emphasizes independent validation rather than assuming that every intermediate tool operation completed successfully.

---

## 19. Implemented Deployment and Future Work

### 19.1 Implemented Capabilities

| Capability | Status |
| --- | --- |
| Jetstream2 virtual machine deployment | Verified |
| Cloudmesh infrastructure provisioning | VM creation confirmed |
| Independent SSH connectivity | Verified |
| Docker application image | Built and deployed |
| Docker Compose service orchestration | Verified |
| PostgreSQL database initialization | Verified |
| Restricted database connectivity | Verified |
| SSH-tunneled browser access | Demonstrated |
| Application-only redeployment | Verified |
| Application restart persistence | Verified |
| Database restart persistence | Verified |
| Live application smoke testing | 21 checks passed |
| Archived technical evidence | Committed |

### 19.2 Future Deployment Capabilities

The following are not part of the verified final deployment:

- Multi-cloud application distribution.
- Kubernetes orchestration.
- OpenStack Heat-based application orchestration.
- Automatic scaling.
- High availability.
- Multi-region replication.
- Production load balancing.
- Public HTTPS deployment.
- Managed secrets infrastructure.
- Continuous deployment pipeline.
- Verified backup restoration.
- Complete disaster recovery.

These capabilities may support the broader Biometric Contracts research as the architecture develops.

---

## 20. Conclusion

The final Jetstream2 deployment demonstrates the practical integration of Cloud Computing and DevOps within the Biometric Contracts project.

Cloudmesh provided the infrastructure-management framework, OpenStack supplied the virtual machine environment, Docker packaged the application, and Docker Compose coordinated the application and database services.

PostgreSQL provided persistent transactional storage, while SSH tunneling and restricted network exposure supported controlled access to the educational prototype.

Independent technical verification established successful application deployment, authenticated consent enforcement, administrator restrictions, persistent audit history, and restart-persistence behavior.

The deployment also demonstrates the importance of distinguishing infrastructure creation from application readiness and application correctness.

Through versioned source code, reproducible configuration, independent verification, and archived evidence, the project establishes a working foundation for continued research into secure and distributed biometric consent governance.

---

## Related Documentation

- [Complete Project Report](project/project.md)
- [System Architecture](architecture.md)
- [Security and Privacy Architecture](security.md)
- [Cloud Security and Shared Responsibility](cloud-security-shared-responsibility.md)

## Technical References

- [Cloudmesh VM Framework](https://github.com/cloudmesh-ai/cloudmesh-ai-vm)
- [Cloud Computing Course Resources](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/)
- [Jetstream2 Documentation](https://docs.jetstream-cloud.org/)
- [OpenStack Documentation](https://docs.openstack.org/)
- [Docker Documentation](https://docs.docker.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Stephanie Wallace**  
M.S. Computer Science  
Loyola University Chicago  
December 2026
