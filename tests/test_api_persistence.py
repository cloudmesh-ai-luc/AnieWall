"""MVP 3 API configuration and PostgreSQL integration tests."""

import os
import secrets
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from biometric_consent.api import create_demo_app
from biometric_consent.config import create_storage
from biometric_consent.consent import Role
from biometric_consent.memory_store import MemoryStorage


PURPOSE = "account-authentication"


@pytest.fixture
def demo_env(monkeypatch):
    tokens = {
        role: secrets.token_urlsafe(32)
        for role in (
            "SUBJECT", "CLIENT", "AUDITOR", "ADMIN"
        )
    }

    for role, token in tokens.items():
        monkeypatch.setenv(
            f"BIOCONSENT_{role}_TOKEN", token
        )

    subject_id = f"synthetic-api-test-{uuid4().hex}"

    monkeypatch.setenv(
        "BIOCONSENT_SUBJECT_ID", subject_id
    )

    monkeypatch.setenv(
        "BIOCONSENT_STORAGE", "memory"
    )

    return tokens, subject_id


def auth(tokens, role):
    return {
        "Authorization": f"Bearer {tokens[role]}"
    }


def configure_postgres(monkeypatch, password):
    settings = {
        "BIOCONSENT_STORAGE": "postgres",
        "BIOCONSENT_DB_HOST": "127.0.0.1",
        "BIOCONSENT_DB_PORT": "5432",
        "BIOCONSENT_DB_NAME": "bioconsent_test",
        "BIOCONSENT_DB_USER": "bioconsent_test_app",
        "BIOCONSENT_DB_PASSWORD": password,
    }

    for name, value in settings.items():
        monkeypatch.setenv(name, value)


def test_default_storage_is_memory(monkeypatch):
    monkeypatch.delenv(
        "BIOCONSENT_STORAGE", raising=False
    )

    assert isinstance(
        create_storage(), MemoryStorage
    )


def test_unknown_storage_backend_rejected(monkeypatch):
    monkeypatch.setenv(
        "BIOCONSENT_STORAGE", "unsupported"
    )

    with pytest.raises(
        RuntimeError, match="Unsupported"
    ):
        create_storage()


def test_missing_database_password_rejected(monkeypatch):
    monkeypatch.setenv(
        "BIOCONSENT_STORAGE", "postgres"
    )

    monkeypatch.delenv(
        "BIOCONSENT_DB_PASSWORD", raising=False
    )

    with pytest.raises(
        RuntimeError, match="database password"
    ):
        create_storage()


def test_database_startup_failure_does_not_fallback(
    monkeypatch, demo_env
):
    import psycopg

    configure_postgres(
        monkeypatch, "fake-test-password"
    )

    def unavailable(*args, **kwargs):
        raise psycopg.OperationalError(
            "simulated database unavailable"
        )

    monkeypatch.setattr(
        psycopg, "connect", unavailable
    )

    with pytest.raises(
        psycopg.OperationalError,
        match="simulated database unavailable",
    ):
        create_demo_app()


def test_duplicate_admin_token_rejected(
    monkeypatch, demo_env
):
    tokens, _ = demo_env

    monkeypatch.setenv(
        "BIOCONSENT_ADMIN_TOKEN",
        tokens["SUBJECT"],
    )

    with pytest.raises(
        RuntimeError, match="Administrator token"
    ):
        create_demo_app()


@pytest.mark.skipif(
    os.environ.get("BIOCONSENT_RUN_POSTGRES") != "1",
    reason="Live PostgreSQL tests not enabled",
)
def test_postgres_http_lifecycle(
    monkeypatch, demo_env
):
    password = os.environ.get(
        "BIOCONSENT_TEST_PASSWORD"
    )

    if not password:
        pytest.fail("Test database password required")

    configure_postgres(monkeypatch, password)

    tokens, subject_id = demo_env

    def verify(api, purpose=PURPOSE):
        response = api.post(
            "/verifications",
            headers=auth(tokens, "CLIENT"),
            json={
                "subject_id": subject_id,
                "purpose": purpose,
            },
        )

        assert response.status_code == 200
        return response.json()

    # First application instance.
    with TestClient(create_demo_app()) as api:
        assert api.get("/health").json() == {
            "status": "ok"
        }

        missing = verify(api)
        assert missing["decision"] == "deny"
        assert missing["reason"] == "no-consent"

        response = api.post(
            "/consents",
            json={"purpose": PURPOSE},
        )

        assert response.status_code == 401

        response = api.post(
            "/consents",
            headers=auth(tokens, "SUBJECT"),
            json={"purpose": PURPOSE},
        )

        assert response.status_code == 201

        record = response.json()
        consent_id = record["consent_id"]

        assert record["subject_id"] == subject_id

        allowed = verify(api)
        assert allowed["decision"] == "allow"
        assert allowed["consent_id"] == consent_id

        other = verify(api, "advertising")
        assert other["decision"] == "deny"
        assert other["reason"] == (
            "client-purpose-not-permitted"
        )

        denied = api.post(
            f"/consents/{consent_id}/revoke",
            headers=auth(tokens, "ADMIN"),
        )

        assert denied.status_code == 403
        assert verify(api)["decision"] == "allow"

        denied = api.get(
            "/audit/events",
            headers=auth(tokens, "ADMIN"),
        )

        assert denied.status_code == 403

    # Reconstruct application and database storage.
    with TestClient(create_demo_app()) as api:
        decision = verify(api)

        assert decision["decision"] == "allow"
        assert decision["consent_id"] == consent_id

        revoked = api.post(
            f"/consents/{consent_id}/revoke",
            headers=auth(tokens, "SUBJECT"),
        )

        assert revoked.status_code == 200
        assert revoked.json()["revoked_at"] is not None

        decision = verify(api)

        assert decision["decision"] == "deny"
        assert decision["reason"] == "revoked"

    # Reconstruct the application after revocation.
    with TestClient(create_demo_app()) as api:
        decision = verify(api)

        assert decision["decision"] == "deny"
        assert decision["reason"] == "revoked"
        assert decision["consent_id"] == consent_id

        response = api.get(
            "/audit/events",
            headers=auth(tokens, "AUDITOR"),
        )

        assert response.status_code == 200

        events = [
            event for event in response.json()
            if event["consent_id"] == consent_id
        ]

        assert any(
            event["action"] == "grant"
            and event["outcome"] == "allow"
            for event in events
        )

        assert any(
            event["action"] == "revoke"
            and event["actor_role"] == Role.ADMIN.value
            and event["outcome"] == "deny"
            and event["reason"] == "http-role-required"
            for event in events
        )

        assert any(
            event["action"] == "revoke"
            and event["actor_role"] == Role.SUBJECT.value
            and event["outcome"] == "allow"
            and event["reason"] == "consent-revoked"
            for event in events
        )

        assert any(
            event["action"] == "verify"
            and event["outcome"] == "deny"
            and event["reason"] == "revoked"
            for event in events
        )
