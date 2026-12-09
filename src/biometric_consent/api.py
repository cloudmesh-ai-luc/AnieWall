"""MVP 2: locally scoped, authenticated HTTP boundary for the consent engine.

This is an educational prototype using externally supplied bearer-token identities,
NOT a production identity provider. Bind only to loopback for demonstrations;
never expose this in a public cloud without production authentication, HTTPS,
rate limiting, durable storage, and protected audit infrastructure.
"""

from __future__ import annotations

import os
import hashlib
import secrets
from dataclasses import asdict
from typing import Mapping

from pathlib import Path
from fastapi.responses import FileResponse
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field
from fastapi.staticfiles import StaticFiles

from .config import create_storage

from .consent import (
    ConsentConflict,
    ConsentNotFound,
    ConsentService,
    NotAuthorized,
    Principal,
    Role,
)


class GrantRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    purpose: str = Field(min_length=1)


class VerifyRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject_id: str = Field(min_length=1)
    purpose: str = Field(min_length=1)


def create_app(*, service: ConsentService, token_principals: Mapping[str, Principal],
               storage_backend: str = "unspecified") -> FastAPI:
    """Build the API from trusted, server-side credentials (never request JSON).

    The token registry is copied at startup; clients cannot supply their role,
    identity, or purpose permissions through HTTP requests. Configuration
    and bearer tokens are intentionally not logged or returned by the service.
    """
    if not token_principals or any(
        not isinstance(token, str) or not token or not isinstance(actor, Principal)
        for token, actor in token_principals.items()
    ):
        raise ValueError("A nonempty, trusted token-to-principal mapping is required")

    registry = dict(token_principals)
    bearer = HTTPBearer(auto_error=False)
    app = FastAPI(
        title="Biometric Contracts | Consent and Audit API",
        description="Synthetic-data educational prototype; restricted access only. Not production authentication.",
        version="0.4.1",
    )
    
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "web"), name="static")

    @app.get("/", response_class=FileResponse, include_in_schema=False)
    def homepage() -> FileResponse:
        page = Path(__file__).parent / "web" / "index.html"
        return FileResponse(page)
    
    def get_principal(
        authorization: HTTPAuthorizationCredentials | None = Depends(bearer),
    ) -> Principal:
        if authorization is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
        # Avoid ordinary string comparison when checking bearer credentials.
        for expected_token, principal in registry.items():
            if secrets.compare_digest(authorization.credentials, expected_token):
                return principal
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")

    # A deterministic fingerprint of shipped source and web assets, not a Git SHA.
    package_dir = Path(__file__).parent
    digest = hashlib.sha256()
    for item in sorted(list(package_dir.glob("*.py")) + list((package_dir / "web").glob("*"))):
        if item.is_file():
            digest.update(item.relative_to(package_dir).as_posix().encode("utf-8") + b"\0")
            digest.update(item.read_bytes())
            digest.update(b"\0")
    build = digest.hexdigest()[:12]

    @app.get("/favicon.ico", include_in_schema=False)
    def favicon() -> FileResponse:
        return FileResponse(package_dir / "web" / "favicon.ico", media_type="image/x-icon")

    @app.get("/session", tags=["system"])
    def session(actor: Principal = Depends(get_principal)) -> dict:
        return {"actor_id": actor.actor_id, "role": actor.role.value,
                "subject_id": actor.subject_id}

    @app.get("/system/info", tags=["system"])
    def system_info() -> dict[str, str]:
        return {"storage": storage_backend, "build": build}

    def require_role(
        actor: Principal,
        role: Role,
        *,
        action: str,
        subject_id: str | None = None,
        purpose: str | None = None,
        consent_id: str | None = None,
    ) -> None:
        if actor.role is not role:
            service.record_denied_action(
                actor=actor,
                action=action,
                subject_id=subject_id,
                purpose=purpose,
                consent_id=consent_id,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden",
            )

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/consents", status_code=status.HTTP_201_CREATED, tags=["consent"])
    def grant(payload: GrantRequest, actor: Principal = Depends(get_principal)) -> dict:
        require_role(
            actor, Role.SUBJECT,
            action="grant",
            subject_id=actor.subject_id,
            purpose=payload.purpose,
        )
        try:
            return asdict(service.grant(actor=actor, purpose=payload.purpose))
        except ConsentConflict as exc:
            raise HTTPException(status_code=409, detail="Consent already active") from exc
        except (ValueError, NotAuthorized) as exc:
            raise HTTPException(status_code=422 if isinstance(exc, ValueError) else 403,
                                detail="Invalid consent request" if isinstance(exc, ValueError) else "Forbidden") from exc

    @app.get("/consents/{consent_id}", tags=["consent"])
    def get_consent(consent_id: str, actor: Principal = Depends(get_principal)) -> dict:
        require_role(
            actor, Role.SUBJECT,
            action="read-consent",
            consent_id=consent_id,
        )
        try:
            return asdict(service.get_consent(actor=actor, consent_id=consent_id))
        except ConsentNotFound as exc:
            raise HTTPException(status_code=404, detail="Consent not found") from exc
        except NotAuthorized as exc:
            raise HTTPException(status_code=403, detail="Forbidden") from exc

    @app.post("/consents/{consent_id}/revoke", tags=["consent"])
    def revoke(consent_id: str, actor: Principal = Depends(get_principal)) -> dict:
        require_role(
            actor, Role.SUBJECT,
            action="revoke",
            consent_id=consent_id,
        )
        try:
            return asdict(service.revoke(actor=actor, consent_id=consent_id))
        except ConsentNotFound as exc:
            raise HTTPException(status_code=404, detail="Consent not found") from exc
        except NotAuthorized as exc:
            raise HTTPException(status_code=403, detail="Forbidden") from exc

    @app.post("/verifications", tags=["consent"])
    def verify(payload: VerifyRequest, actor: Principal = Depends(get_principal)) -> dict:
        require_role(
            actor, Role.CLIENT,
            action="verify",
            subject_id=payload.subject_id,
            purpose=payload.purpose,
        )
        return asdict(service.verify(actor=actor, subject_id=payload.subject_id,
                                     purpose=payload.purpose))

    @app.get("/audit/events", tags=["audit"])
    def audit_events(actor: Principal = Depends(get_principal)) -> list[dict]:
        require_role(
            actor, Role.AUDITOR,
            action="read-audit",
        )
        return [asdict(event) for event in service.audit_events(actor=actor)]

    return app


def create_demo_app() -> FastAPI:
    """Make a loopback-only *demonstration* app from server-side environment keys.

    Required environment variables are not to be placed in source control.
    The app uses synthetic users and configurable storage; never expose it publicly.
    """
    names = (
        "BIOCONSENT_SUBJECT_TOKEN", "BIOCONSENT_CLIENT_TOKEN", "BIOCONSENT_AUDITOR_TOKEN"
    )
    values = [os.environ.get(name, "") for name in names]
    if any(len(value) < 32 for value in values) or len(set(values)) != len(values):
        raise RuntimeError("Set three distinct, random 32+-character demo tokens in the environment")
    admin_token = os.environ.get("BIOCONSENT_ADMIN_TOKEN")

    if admin_token is not None:
        if len(admin_token) < 32 or admin_token in values:
            raise RuntimeError(
                "Administrator token must be distinct and at least 32 characters"
            )

    subject_id = os.environ.get(
        "BIOCONSENT_SUBJECT_ID", "synthetic-subject-001"
    )

    if not subject_id.startswith("synthetic-"):
        raise RuntimeError("Only synthetic demonstration subjects are permitted")

    service = ConsentService(
        purposes={"account-authentication", "advertising"},
        client_purposes={"demo-client": {"account-authentication"}},
        storage=create_storage(),
    )

    principals = {
        values[0]: Principal("demo-subject", Role.SUBJECT, subject_id),
        values[1]: Principal("demo-client", Role.CLIENT),
        values[2]: Principal("demo-auditor", Role.AUDITOR),
    }

    if admin_token is not None:
        principals[admin_token] = Principal(
            "demo-admin", Role.ADMIN
        )

    return create_app(
        service=service,
        token_principals=principals,
        storage_backend=os.environ.get("BIOCONSENT_STORAGE", "memory"),
    )
