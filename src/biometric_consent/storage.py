"""Backend-independent transactional storage contracts.

Authorization policy belongs to ConsentService.
Storage backends manage consent records, audit events,
transaction boundaries and persistence.
"""

from __future__ import annotations

from contextlib import AbstractContextManager
from datetime import datetime
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from .consent import AuditEvent, ConsentRecord


class StorageTransaction(Protocol):
    """Operations within one synchronous unit of work.

    Changes become permanent only after explicit commit.
    Uncommitted changes must be rolled back on exit.
    Completed transactions must reject further operations.
    """

    def get_consent_by_id(
        self,
        consent_id: str,
    ) -> ConsentRecord | None:
        """Retrieve a consent record by its identifier."""
        ...

    def get_latest_consent(
        self,
        subject_id: str,
        purpose: str,
    ) -> ConsentRecord | None:
        """Retrieve the latest grant, including revoked records."""
        ...

    def create_consent(
        self,
        record: ConsentRecord,
    ) -> None:
        """Insert a new consent without overwriting history."""
        ...

    def revoke_consent(
        self,
        consent_id: str,
        revoked_at: datetime,
    ) -> ConsentRecord | None:
        """Revoke an active record and return the updated record.

        Return None if no active record was updated.
        """
        ...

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
        """Append an audit event with a backend-assigned sequence."""
        ...

    def list_audit_events(self) -> tuple[AuditEvent, ...]:
        """Return an immutable, ordered audit snapshot."""
        ...

    def commit(self) -> None:
        """Commit all pending changes atomically."""
        ...

    def rollback(self) -> None:
        """Discard all pending changes."""
        ...


class ConsentStorage(Protocol):
    """Storage provider supporting synchronous transactions."""

    def transaction(
        self,
    ) -> AbstractContextManager[StorageTransaction]:
        """Open a transaction and release resources on exit."""
        ...
