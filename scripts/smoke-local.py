"""Live HTTP smoke test with real Uvicorn process restarts."""

import argparse
import hashlib
import json
import os
import secrets
import re
import subprocess
import sys
import time

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import httpx
import psycopg

from biometric_consent.consent import Role


PURPOSE = "account-authentication"
HOST = "127.0.0.1"

parser = argparse.ArgumentParser()
parser.add_argument("--evidence", type=Path, required=True)
args = parser.parse_args()

EVIDENCE = args.evidence
EVIDENCE.mkdir(parents=True, exist_ok=True)

if not __debug__:
    raise RuntimeError("Assertions must remain enabled")

password = os.environ.get("BIOCONSENT_DB_PASSWORD")

if not password:
    raise RuntimeError("Database password required")

subject_id = f"synthetic-smoke-{uuid4().hex}"

tokens = {
    role: secrets.token_urlsafe(32)
    for role in ("SUBJECT", "CLIENT", "ADMIN", "AUDITOR")
}

env = os.environ.copy()

env.update({
    "BIOCONSENT_STORAGE": "postgres",
    "BIOCONSENT_DB_HOST": "127.0.0.1",
    "BIOCONSENT_DB_PORT": "5432",
    "BIOCONSENT_DB_NAME": "bioconsent_dev",
    "BIOCONSENT_DB_USER": "bioconsent_app",
    "BIOCONSENT_DB_PASSWORD": password,
    "BIOCONSENT_SUBJECT_ID": subject_id,
})

for role, token in tokens.items():
    env[f"BIOCONSENT_{role}_TOKEN"] = token


def check(message):
    print(f"PASS: {message}", flush=True)


def auth(role):
    return {
        "Authorization": f"Bearer {tokens[role]}"
    }


def request(api, method, path, expected, role=None, **kwargs):
    headers = auth(role) if role else {}

    response = api.request(
        method,
        path,
        headers=headers,
        **kwargs,
    )

    assert response.status_code == expected, (
        f"{method} {path}: expected HTTP {expected}, "
        f"received {response.status_code}"
    )

    return response


def verify(api, decision, reason, consent_id=None):
    result = request(
        api,
        "POST",
        "/verifications",
        200,
        "CLIENT",
        json={
            "subject_id": subject_id,
            "purpose": PURPOSE,
        },
    ).json()

    assert result["decision"] == decision
    assert result["reason"] == reason

    if consent_id is not None:
        assert result["consent_id"] == consent_id

    return result


@contextmanager
def running_server(stage):
    logfile = EVIDENCE / f"uvicorn-{stage}.log"

    with logfile.open("w", encoding="utf-8") as output:

        process = subprocess.Popen(
            [
                sys.executable,
                "-m", "uvicorn",
                "biometric_consent.api:create_demo_app",
                "--factory",
                "--host", HOST,
                "--port", "0",
                "--workers", "1",
                "--log-level", "info",
                "--no-use-colors",
            ],
            env=env,
            stdout=output,
            stderr=subprocess.STDOUT,
        )

        print(
            f"Started server {stage}; PID={process.pid}",
            flush=True,
        )

        try:
            # Discover the actual port assigned by the OS.
            deadline = time.monotonic() + 30

            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(
                        f"Server exited; inspect {logfile}"
                    )

                startup_log = logfile.read_text(
                    encoding="utf-8",
                    errors="replace",
                )

                match = re.search(
                    r"Uvicorn running on http://127\.0\.0\.1:(\d+)",
                    startup_log,
                )

                if match:
                    port = int(match.group(1))
                    break

                time.sleep(0.25)

            else:
                raise RuntimeError(
                    f"Server port discovery timed out: {logfile}"
                )

            base_url = f"http://{HOST}:{port}"

            print(
                f"Server {stage} listening at {base_url}",
                flush=True,
            )

            with httpx.Client(
                base_url=base_url,
                timeout=5,
                trust_env=False,
            ) as api:

                deadline = time.monotonic() + 30

                while time.monotonic() < deadline:
                    if process.poll() is not None:
                        raise RuntimeError(
                            f"Server exited; inspect {logfile}"
                        )

                    try:
                        health = api.get("/health")

                        if (
                            health.status_code == 200
                            and health.json() == {"status": "ok"}
                        ):
                            break

                    except httpx.RequestError:
                        pass

                    time.sleep(0.25)

                else:
                    raise RuntimeError("Server startup timed out")

                check(f"Server {stage} health endpoint")
                yield api

        finally:
            if process.poll() is None:
                process.terminate()

                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=10)

            print(
                f"Stopped server {stage}; PID={process.pid}",
                flush=True,
            )


print("LIVE LOCAL APPLICATION SMOKE TEST")
print("Timestamp:", datetime.now(timezone.utc).isoformat())
print("Python:", sys.version.split()[0])
print("Psycopg:", psycopg.__version__)
print("Synthetic subject:", subject_id)

print(
    "Git commit:",
    subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
)

for filename in (
    "src/biometric_consent/api.py",
    "src/biometric_consent/consent.py",
    "src/biometric_consent/config.py",
    "src/biometric_consent/postgres_store.py",
    "scripts/smoke-local.py",
):
    digest = hashlib.sha256(
        Path(filename).read_bytes()
    ).hexdigest()

    print(f"SHA256 {filename}: {digest}")


with psycopg.connect(
    host="127.0.0.1",
    port=5432,
    dbname="bioconsent_dev",
    user="bioconsent_app",
    password=password,
    connect_timeout=5,
) as conn:

    identity = conn.execute(
        "SELECT current_user, current_database(), session_user"
    ).fetchone()

    assert identity == (
        "bioconsent_app",
        "bioconsent_dev",
        "bioconsent_app",
    )

    db_started = conn.execute(
        "SELECT pg_postmaster_start_time()"
    ).fetchone()[0].isoformat()

check("Restricted development database connection")


# First real server process.
with running_server("1") as api:

    request(api, "GET", "/", 200)
    request(api, "GET", "/static/styles.css", 200)
    check("Web interface and stylesheet available")

    request(
        api, "POST", "/consents", 401,
        json={"purpose": PURPOSE},
    )

    check("Unauthenticated grant rejected")

    verify(api, "deny", "no-consent")
    check("Missing consent denied")

    record = request(
        api, "POST", "/consents", 201, "SUBJECT",
        json={"purpose": PURPOSE},
    ).json()

    consent_id = record["consent_id"]

    assert record["subject_id"] == subject_id

    check("Authenticated consent grant committed")

    verify(
        api, "allow",
        "active-purpose-matched", consent_id,
    )

    check("Authorized processing allowed")

    request(
        api, "POST", "/consents", 409, "SUBJECT",
        json={"purpose": PURPOSE},
    )

    check("Duplicate grant rejected")

    request(
        api,
        "POST",
        f"/consents/{consent_id}/revoke",
        403,
        "ADMIN",
    )

    check("Administrator override rejected")

    request(api, "GET", "/audit/events", 403, "ADMIN")
    check("Administrator audit access rejected")

    verify(
        api, "allow",
        "active-purpose-matched", consent_id,
    )

    check("Denied administrator action preserved consent")


# Second real server process.
with running_server("2") as api:

    verify(
        api, "allow",
        "active-purpose-matched", consent_id,
    )

    check("Active consent survived server restart")

    revoked = request(
        api,
        "POST",
        f"/consents/{consent_id}/revoke",
        200,
        "SUBJECT",
    ).json()

    assert revoked["revoked_at"] is not None

    check("Authorized revocation committed")

    verify(api, "deny", "revoked", consent_id)
    check("Revoked consent denied")


# Third real server process.
with running_server("3") as api:

    verify(api, "deny", "revoked", consent_id)
    check("Revocation survived second server restart")

    result = request(
        api, "GET", "/audit/events", 200, "AUDITOR"
    ).json()

    events = [
        event for event in result
        if event["consent_id"] == consent_id
    ]

    required_events = [
        (
            "grant", Role.SUBJECT.value,
            "allow", "explicit-consent-recorded",
        ),
        (
            "grant", Role.SUBJECT.value,
            "deny", "already-active",
        ),
        (
            "revoke", Role.ADMIN.value,
            "deny", "http-role-required",
        ),
        (
            "revoke", Role.SUBJECT.value,
            "allow", "consent-revoked",
        ),
        (
            "verify", Role.CLIENT.value,
            "deny", "revoked",
        ),
    ]

    for expected in required_events:
        assert any(
            (
                event["action"],
                event["actor_role"],
                event["outcome"],
                event["reason"],
            ) == expected
            for event in events
        ), f"Missing audit event: {expected}"

    check("Required audit history survived server restarts")


state = {
    "subject_id": subject_id,
    "consent_id": consent_id,
    "purpose": PURPOSE,
    "database": "bioconsent_dev",
    "database_started_at": db_started,
    "revoked_at": revoked["revoked_at"],
    "audit_events": events,
}

(EVIDENCE / "smoke-state.json").write_text(
    json.dumps(state, indent=2),
    encoding="utf-8",
)

print("\nALL LIVE APPLICATION SMOKE CHECKS PASSED")
print("Evidence directory:", EVIDENCE)
