"""Live Jetstream2 HTTP lifecycle and restart smoke test."""

import hashlib
import json
import subprocess
import time
import urllib.request
import urllib.error

from datetime import datetime, timezone
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions must remain enabled")

BASE = "http://127.0.0.1:8000"
PURPOSE = "account-authentication"

config = {}

for line in Path(".env").read_text().splitlines():
    if line.strip() and not line.startswith("#"):
        key, value = line.split("=", 1)
        config[key] = value

subject_id = config["BIOCONSENT_SUBJECT_ID"]

assert subject_id.startswith("synthetic-")

tokens = {
    role: config[f"BIOCONSENT_{role}_TOKEN"]
    for role in ("SUBJECT", "CLIENT", "ADMIN", "AUDITOR")
}

assert len(set(tokens.values())) == 4

passed = 0
started = time.monotonic()

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({})
)


def check(label):
    global passed
    passed += 1
    print(f"PASS: {label}", flush=True)


def docker(*args):
    return subprocess.check_output(
        ["sudo", "-n", "docker", *args],
        text=True,
        timeout=120,
    ).strip()


def request(method, path, expected, role=None, payload=None):
    headers = {}

    if role:
        headers["Authorization"] = f"Bearer {tokens[role]}"

    data = None

    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()

    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with opener.open(req, timeout=5) as response:
            status = response.status
            body = response.read()

    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read()

    assert status == expected, (
        f"{method} {path}: expected {expected}, got {status}"
    )

    try:
        return json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return body


def verify(purpose=PURPOSE):
    return request(
        "POST",
        "/verifications",
        200,
        "CLIENT",
        {
            "subject_id": subject_id,
            "purpose": purpose,
        },
    )


def expect_decision(decision, reason, consent_id=None):
    result = verify()

    assert result["decision"] == decision
    assert result["reason"] == reason

    if consent_id is not None:
        assert result["consent_id"] == consent_id

    return result


def container_started(service):
    container_id = docker("compose", "ps", "-q", service)

    assert container_id

    return docker(
        "inspect",
        "--format",
        "{{.State.StartedAt}}",
        container_id,
    )


def database_info():
    code = """
import os
import json
import psycopg

with psycopg.connect(
    host=os.environ["BIOCONSENT_DB_HOST"],
    port=os.environ["BIOCONSENT_DB_PORT"],
    dbname=os.environ["BIOCONSENT_DB_NAME"],
    user=os.environ["BIOCONSENT_DB_USER"],
    password=os.environ["BIOCONSENT_DB_PASSWORD"],
    connect_timeout=3,
) as conn:
    row = conn.execute(
        "SELECT current_user, current_database(), "
        "pg_postmaster_start_time()"
    ).fetchone()

    print(json.dumps({
        "role": row[0],
        "database": row[1],
        "started_at": row[2].isoformat(),
    }))
"""

    return json.loads(
        docker(
            "compose", "exec", "-T",
            "app", "python", "-c", code,
        )
    )


def wait_ready(timeout=120):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        try:
            health = request("GET", "/health", 200)

            if health == {"status": "ok"}:
                return

        except (OSError, AssertionError):
            pass

        time.sleep(2)

    raise RuntimeError("Application readiness timed out")


print("LIVE JETSTREAM2 APPLICATION SMOKE TEST")
print("Timestamp:", datetime.now(timezone.utc).isoformat())
print("Synthetic subject:", subject_id)

print(
    "Git commit:",
    subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True,
    ).strip(),
)

for filename in (
    "Dockerfile",
    "compose.yaml",
    "scripts/smoke-cloud.py",
    "src/biometric_consent/consent.py",
    "src/biometric_consent/postgres_store.py",
):
    print(
        "SHA256", filename,
        hashlib.sha256(Path(filename).read_bytes()).hexdigest(),
    )

print(docker("compose", "ps"))

db_before = database_info()

assert db_before["role"] == "bioconsent_app"
assert db_before["database"] == "bioconsent_dev"

print("Database before restart:", db_before)
check("Restricted development database connection")

wait_ready()
check("Live cloud application health")

request("GET", "/", 200)
request("GET", "/static/styles.css", 200)
check("Homepage and stylesheet available")

request(
    "POST", "/consents", 401,
    payload={"purpose": PURPOSE},
)
check("Unauthenticated grant rejected")

initial = verify()

assert initial["decision"] == "deny", (
    "Existing active consent detected; "
    "stop without modifying it"
)

assert initial["reason"] in ("no-consent", "revoked")

print("Initial consent reason:", initial["reason"])
check("Default or previously revoked consent denied")

record = request(
    "POST", "/consents", 201,
    "SUBJECT", {"purpose": PURPOSE},
)

consent_id = record["consent_id"]

assert record["subject_id"] == subject_id

print("Consent identifier:", consent_id)
check("Authenticated consent grant committed")

expect_decision(
    "allow", "active-purpose-matched", consent_id
)
check("Authorized processing allowed")

assert verify("advertising")["decision"] == "deny"
check("Unauthorized processing purpose denied")

request(
    "POST", "/consents", 409,
    "SUBJECT", {"purpose": PURPOSE},
)
check("Duplicate active consent rejected")

request(
    "POST",
    f"/consents/{consent_id}/revoke",
    403, "ADMIN",
)
check("Administrator override rejected")

request("GET", "/audit/events", 403, "ADMIN")
check("Administrator audit access rejected")

expect_decision(
    "allow", "active-purpose-matched", consent_id
)
check("Denied administrator action preserved consent")


# Restart the actual application container.

app_before = container_started("app")

print("Application started before:", app_before)
print(docker("compose", "restart", "app"))

wait_ready()

app_after = container_started("app")

print("Application started after:", app_after)

assert app_before != app_after
check("Application container restart confirmed")

expect_decision(
    "allow", "active-purpose-matched", consent_id
)
check("Active consent survived application restart")


# Revoke through the authenticated HTTP API.

revoked = request(
    "POST",
    f"/consents/{consent_id}/revoke",
    200, "SUBJECT",
)

assert revoked["revoked_at"] is not None

check("Authorized revocation committed")

expect_decision("deny", "revoked", consent_id)
check("Revoked consent denied")


# Capture committed audit history before database restart.

events_before = [
    event for event in request(
        "GET", "/audit/events", 200, "AUDITOR"
    )
    if event["consent_id"] == consent_id
]

required = {
    ("grant", "subject", "allow", "explicit-consent-recorded"),
    ("grant", "subject", "deny", "already-active"),
    ("revoke", "administrator", "deny", "http-role-required"),
    ("revoke", "subject", "allow", "consent-revoked"),
    ("verify", "relying-client", "deny", "revoked"),
}

actual = {
    (
        e["action"],
        e["actor_role"],
        e["outcome"],
        e["reason"],
    )
    for e in events_before
}

assert required.issubset(actual), (
    f"Missing audit events: {required - actual}"
)

check("Required consent and denial audit events committed")


# Restart PostgreSQL without removing its volume.

db_container_before = container_started("db")

print(docker("compose", "restart", "db"))

deadline = time.monotonic() + 120

while time.monotonic() < deadline:
    try:
        db_after = database_info()

        if db_after["started_at"] != db_before["started_at"]:
            break

    except (
        subprocess.SubprocessError,
        OSError,
        ValueError,
    ):
        pass

    time.sleep(2)

else:
    raise RuntimeError("Database restart verification timed out")

assert db_after["role"] == "bioconsent_app"
assert db_after["database"] == "bioconsent_dev"

assert container_started("db") != db_container_before

print("Database after restart:", db_after)
check("PostgreSQL process and container restart confirmed")

wait_ready()

expect_decision("deny", "revoked", consent_id)
check("Revocation survived PostgreSQL restart")


# Verify the original audit history remains unchanged.

events_after = request(
    "GET", "/audit/events", 200, "AUDITOR"
)

by_sequence = {
    event["sequence"]: event
    for event in events_after
}

assert all(
    by_sequence.get(event["sequence"]) == event
    for event in events_before
)

check("Original audit history survived database restart")

record_after = request(
    "GET",
    f"/consents/{consent_id}",
    200, "SUBJECT",
)

assert record_after["revoked_at"] == revoked["revoked_at"]
check("Original revocation timestamp preserved")

print(docker("compose", "ps"))

print("Total checks passed:", passed)
print("Elapsed seconds:", round(time.monotonic() - started, 2))
print("ALL LIVE CLOUD APPLICATION SMOKE CHECKS PASSED")
