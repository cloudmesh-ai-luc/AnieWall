"""Transactional in-memory storage for the consent prototype."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime
from threading import RLock
from typing import Iterator

from .consent import AuditEvent, ConsentConflict, ConsentRecord


class MemoryStorage:
    """Thread-safe, non-durable transactional storage."""

    def __init__(self) -> None:
        self._records: dict[str, ConsentRecord] = {}
        self._latest: dict[tuple[str, str], str] = {}
        self._events: list[AuditEvent] = []
        self._lock = RLock()
        self._transaction_open = False

    @contextmanager
    def transaction(self) -> Iterator[MemoryTransaction]:
        """Hold the shared lock for the complete transaction."""
        with self._lock:
            if self._transaction_open:
                raise RuntimeError("Nested transactions are not supported")

            self._transaction_open = True

            try:
                tx = MemoryTransaction(self)
                try:
                    yield tx
                finally:
                    tx._close()
            finally:
                self._transaction_open = False


class MemoryTransaction:
    """Private working state published only by explicit commit."""

    def __init__(self, storage: MemoryStorage) -> None:
        self._storage = storage
        self._records = storage._records.copy()
        self._latest = storage._latest.copy()
        self._events = storage._events.copy()
        self._active = True

    def _ensure_active(self) -> None:
        if not self._active:
            raise RuntimeError("Transaction is no longer active")

    def _close(self) -> None:
        self._active = False

    def get_consent_by_id(
        self,
        consent_id: str,
    ) -> ConsentRecord | None:
        self._ensure_active()
        return self._records.get(consent_id)

    def get_latest_consent(
        self,
        subject_id: str,
        purpose: str,
    ) -> ConsentRecord | None:
        self._ensure_active()
        consent_id = self._latest.get((subject_id, purpose))
        if consent_id is None:
            return None
        return self._records.get(consent_id)

    def create_consent(
        self,
        record: ConsentRecord,
    ) -> None:
        self._ensure_active()

        if record.consent_id in self._records:
            raise ValueError("Duplicate consent identifier")

        previous = self.get_latest_consent(
            record.subject_id,
            record.purpose,
        )

        if previous is not None and previous.active:
            raise ConsentConflict("Active consent already exists")

        self._records[record.consent_id] = record
        self._latest[
            (record.subject_id, record.purpose)
        ] = record.consent_id

    def revoke_consent(
        self,
        consent_id: str,
        revoked_at: datetime,
    ) -> ConsentRecord | None:
        self._ensure_active()

        record = self._records.get(consent_id)

        if record is None or not record.active:
            return None

        updated = replace(
            record,
            revoked_at=revoked_at,
        )

        self._records[consent_id] = updated
        return updated

    def append_audit(
        self,
        *,
        occurred_at: datetime,
        action: str,
        actor_id: str,
        actor_role: str,
        subject_id: str | None,
        purpose: str | None,
        consent_id: str | None,
        outcome: str,
        reason: str,
    ) -> AuditEvent:
        self._ensure_active()

        sequence = (
            self._events[-1].sequence + 1
            if self._events else 1
        )

        event = AuditEvent(
            sequence=sequence,
            occurred_at=occurred_at,
            action=action,
            actor_id=actor_id,
            actor_role=actor_role,
            subject_id=subject_id,
            purpose=purpose,
            consent_id=consent_id,
            outcome=outcome,
            reason=reason,
        )

        self._events.append(event)
        return event

    def list_audit_events(self) -> tuple[AuditEvent, ...]:
        self._ensure_active()
        return tuple(self._events)

    def commit(self) -> None:
        self._ensure_active()

        self._storage._records = self._records
        self._storage._latest = self._latest
        self._storage._events = self._events

        self._active = False

    def rollback(self) -> None:
        self._ensure_active()
        self._active = False
