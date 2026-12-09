"""Deterministic consent lifecycle engine using synthetic identities.

MVP-1 is an in-memory educational prototype, NOT a production authorization
service. The caller supplies Principal objects; an authenticated boundary must
construct those principals before this can be exposed as a network API.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Callable, Iterable, Iterator, Mapping
from uuid import uuid4

from .storage import ConsentStorage, StorageTransaction


class Role(str, Enum):
    SUBJECT = "subject"
    CLIENT = "relying-client"
    ADMIN = "administrator"
    AUDITOR = "auditor"


class ConsentError(Exception):
    """Base class for lifecycle errors."""


class NotAuthorized(ConsentError):
    """The supplied principal is not authorized for this operation."""


class ConsentConflict(ConsentError):
    """An active consent already exists for the same subject and purpose."""


class ConsentNotFound(ConsentError):
    """A consent identifier does not exist."""


@dataclass(frozen=True)
class Principal:
    actor_id: str
    role: Role
    subject_id: str | None = None


@dataclass(frozen=True)
class ConsentRecord:
    consent_id: str
    subject_id: str
    purpose: str
    created_at: datetime
    revoked_at: datetime | None = None

    @property
    def active(self) -> bool:
        return self.revoked_at is None


@dataclass(frozen=True)
class Decision:
    decision: str
    reason: str
    subject_id: str
    purpose: str
    consent_id: str | None = None


@dataclass(frozen=True)
class AuditEvent:
    sequence: int
    occurred_at: datetime
    action: str
    actor_id: str
    actor_role: str
    subject_id: str | None
    purpose: str | None
    consent_id: str | None
    outcome: str
    reason: str


class _AuditedDenial(Exception):
    """Internal signal for an expected, already-audited denial."""

    def __init__(self, error: ConsentError | ValueError) -> None:
        super().__init__(str(error))
        self.error = error


class ConsentService:
    """Deterministic consent policy with transactional storage.

    Client-purpose assignments remain trusted configuration.
    The default memory backend is not durable across restarts.
    """

    def __init__(
        self,
        *,
        purposes: Iterable[str],
        client_purposes: Mapping[str, Iterable[str]],
        clock: Callable[[], datetime] | None = None,
        storage: ConsentStorage | None = None,
    ) -> None:
        self._purposes = frozenset(purposes)

        if not self._purposes or any(
            not p or not isinstance(p, str)
            for p in self._purposes
        ):
            raise ValueError(
                "At least one nonempty consent purpose is required"
            )

        self._client_purposes = {
            client: frozenset(allowed)
            for client, allowed in client_purposes.items()
        }

        for allowed in self._client_purposes.values():
            if not allowed <= self._purposes:
                raise ValueError(
                    "Client purpose permissions must be configured purposes"
                )

        self._clock = clock or (
            lambda: datetime.now(timezone.utc)
        )

        if storage is None:
            from .memory_store import MemoryStorage

            storage = MemoryStorage()

        self._storage = storage

    @contextmanager
    def _operation(self) -> Iterator[StorageTransaction]:
        """Commit success or an expected audited denial.

        Unexpected failures leave the transaction uncommitted.
        Expected domain exceptions are raised after transaction exit.
        """
        denial: ConsentError | ValueError | None = None

        with self._storage.transaction() as tx:
            try:
                yield tx
            except _AuditedDenial as exc:
                denial = exc.error
                tx.commit()
            else:
                tx.commit()

        if denial is not None:
            raise denial

    def _now(self) -> datetime:
        now = self._clock()

        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError(
                "Clock must return timezone-aware timestamps"
            )

        return now

    def _audit(
        self,
        tx: StorageTransaction,
        actor: Principal,
        action: str,
        outcome: str,
        reason: str,
        *,
        subject_id: str | None = None,
        purpose: str | None = None,
        consent_id: str | None = None,
    ) -> None:
        tx.append_audit(
            occurred_at=self._now(),
            action=action,
            actor_id=actor.actor_id,
            actor_role=actor.role.value,
            subject_id=subject_id,
            purpose=purpose,
            consent_id=consent_id,
            outcome=outcome,
            reason=reason,
        )

    def record_denied_action(
        self,
        *,
        actor: Principal,
        action: str,
        subject_id: str | None = None,
        purpose: str | None = None,
        consent_id: str | None = None,
    ) -> None:
        """Audit an authenticated request blocked by the API."""

        with self._operation() as tx:
            self._audit(
                tx,
                actor,
                action,
                "deny",
                "http-role-required",
                subject_id=subject_id,
                purpose=purpose,
                consent_id=consent_id,
            )

    def _require_subject(
        self,
        tx: StorageTransaction,
        actor: Principal,
        subject_id: str,
        *,
        action: str,
        purpose: str | None = None,
        consent_id: str | None = None,
    ) -> None:
        if (
            actor.role is not Role.SUBJECT
            or not actor.subject_id
            or actor.subject_id != subject_id
        ):
            self._audit(
                tx, actor, action, "deny",
                "subject-authorization-failed",
                subject_id=subject_id,
                purpose=purpose,
                consent_id=consent_id,
            )

            raise _AuditedDenial(
                NotAuthorized(
                    "Only the data subject can change their consent"
                )
            )

    def grant(
        self,
        *,
        actor: Principal,
        purpose: str,
    ) -> ConsentRecord:
        """Create explicit active consent for a configured purpose."""

        with self._operation() as tx:
            if actor.role is not Role.SUBJECT or not actor.subject_id:
                self._audit(
                    tx, actor, "grant", "deny",
                    "subject-authorization-failed",
                    purpose=purpose,
                )

                raise _AuditedDenial(
                    NotAuthorized(
                        "Only an identified subject may grant consent"
                    )
                )

            if purpose not in self._purposes:
                self._audit(
                    tx, actor, "grant", "deny",
                    "unsupported-purpose",
                    subject_id=actor.subject_id,
                    purpose=purpose,
                )

                raise _AuditedDenial(
                    ValueError("Purpose must be explicitly configured")
                )

            previous = tx.get_latest_consent(
                actor.subject_id,
                purpose,
            )

            if previous is not None and previous.active:
                self._audit(
                    tx, actor, "grant", "deny",
                    "already-active",
                    subject_id=actor.subject_id,
                    purpose=purpose,
                    consent_id=previous.consent_id,
                )

                raise _AuditedDenial(
                    ConsentConflict("Active consent already exists")
                )

            record = ConsentRecord(
                consent_id=str(uuid4()),
                subject_id=actor.subject_id,
                purpose=purpose,
                created_at=self._now(),
            )

            try:
                tx.create_consent(record)
            except ConsentConflict as exc:
                # The storage backend has recovered the failed
                # insert, allowing the denial to be audited.
                current = tx.get_latest_consent(
                    actor.subject_id,
                    purpose,
                )

                self._audit(
                    tx, actor, "grant", "deny",
                    "already-active",
                    subject_id=actor.subject_id,
                    purpose=purpose,
                    consent_id=(
                        current.consent_id
                        if current is not None and current.active
                        else None
                    ),
                )

                raise _AuditedDenial(exc) from exc

            self._audit(
                tx, actor, "grant", "allow",
                "explicit-consent-recorded",
                subject_id=record.subject_id,
                purpose=purpose,
                consent_id=record.consent_id,
            )

            return record

    def revoke(
        self,
        *,
        actor: Principal,
        consent_id: str,
    ) -> ConsentRecord:
        """Only the original subject may revoke consent."""

        with self._operation() as tx:
            record = tx.get_consent_by_id(consent_id)

            if record is None:
                self._audit(
                    tx, actor, "revoke", "deny",
                    "unknown-consent",
                    consent_id=consent_id,
                )

                raise _AuditedDenial(
                    ConsentNotFound("Consent identifier not found")
                )

            self._require_subject(
                tx,
                actor,
                record.subject_id,
                action="revoke",
                purpose=record.purpose,
                consent_id=consent_id,
            )

            if not record.active:
                self._audit(
                    tx, actor, "revoke", "allow",
                    "already-revoked",
                    subject_id=record.subject_id,
                    purpose=record.purpose,
                    consent_id=consent_id,
                )

                return record

            updated = tx.revoke_consent(
                consent_id,
                self._now(),
            )

            if updated is None:
                # Another transaction may have revoked it.
                current = tx.get_consent_by_id(consent_id)

                if current is None or current.active:
                    raise RuntimeError(
                        "Consent state changed unexpectedly"
                    )

                updated = current
                reason = "already-revoked"
            else:
                reason = "consent-revoked"

            self._audit(
                tx, actor, "revoke", "allow",
                reason,
                subject_id=updated.subject_id,
                purpose=updated.purpose,
                consent_id=consent_id,
            )

            return updated

    def verify(
        self,
        *,
        actor: Principal,
        subject_id: str,
        purpose: str,
    ) -> Decision:
        """Deny by default; no LLM output influences decisions."""

        with self._operation() as tx:
            consent_id = None

            if (
                actor.role is not Role.CLIENT
                or actor.actor_id not in self._client_purposes
            ):
                reason = "unregistered-client"

            elif purpose not in self._client_purposes[actor.actor_id]:
                reason = "client-purpose-not-permitted"

            elif not subject_id or purpose not in self._purposes:
                reason = "invalid-subject-or-purpose"

            else:
                record = tx.get_latest_consent(
                    subject_id,
                    purpose,
                )

                if record is None:
                    reason = "no-consent"
                else:
                    consent_id = record.consent_id

                    if not record.active:
                        reason = "revoked"
                    else:
                        reason = "active-purpose-matched"

            outcome = (
                "allow"
                if reason == "active-purpose-matched"
                else "deny"
            )

            self._audit(
                tx, actor, "verify", outcome, reason,
                subject_id=subject_id,
                purpose=purpose,
                consent_id=consent_id,
            )

            return Decision(
                outcome,
                reason,
                subject_id,
                purpose,
                consent_id,
            )

    def get_consent(
        self,
        *,
        actor: Principal,
        consent_id: str,
    ) -> ConsentRecord:
        with self._operation() as tx:
            record = tx.get_consent_by_id(consent_id)

            if record is None:
                self._audit(
                    tx, actor, "read-consent", "deny",
                    "unknown-consent",
                    consent_id=consent_id,
                )

                raise _AuditedDenial(
                    ConsentNotFound("Consent identifier not found")
                )

            self._require_subject(
                tx,
                actor,
                record.subject_id,
                action="read-consent",
                purpose=record.purpose,
                consent_id=consent_id,
            )

            self._audit(
                tx, actor, "read-consent", "allow",
                "subject-access",
                subject_id=record.subject_id,
                purpose=record.purpose,
                consent_id=consent_id,
            )

            return record

    def audit_events(
        self,
        *,
        actor: Principal,
    ) -> tuple[AuditEvent, ...]:
        """Return an immutable snapshot to authorized auditors."""

        with self._operation() as tx:
            if actor.role is not Role.AUDITOR:
                self._audit(
                    tx, actor, "read-audit", "deny",
                    "auditor-role-required",
                )

                raise _AuditedDenial(
                    NotAuthorized("Auditor role is required")
                )

            self._audit(
                tx, actor, "read-audit", "allow",
                "auditor-access",
            )

            return tx.list_audit_events()
