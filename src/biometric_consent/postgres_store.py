"""PostgreSQL transactional storage for biometric consent."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
from typing import Iterator
from uuid import UUID

import psycopg
from psycopg import IsolationLevel
from psycopg.errors import UniqueViolation

from .consent import (
    AuditEvent,
    ConsentConflict,
    ConsentRecord,
)


CONSENT_COLUMNS = (
    "consent_id, subject_id, purpose, created_at, revoked_at"
)


class PostgresStorage:
    """Durable storage using restricted database credentials."""

    def __init__(
        self,
        *,
        host: str,
        dbname: str,
        user: str,
        password: str,
        port: int = 5432,
    ) -> None:

        allowed_accounts = {
            "bioconsent_dev": "bioconsent_app",
            "bioconsent_test": "bioconsent_test_app",
        }

        if allowed_accounts.get(dbname) != user:
            raise ValueError(
                "Incorrect project database or application role"
            )

        if not password:
            raise ValueError("Database password is required")

        self._connection_parameters = {
            "host": host,
            "port": port,
            "dbname": dbname,
            "user": user,
            "password": password,
            "connect_timeout": 5,
            "autocommit": False,
        }

        self._expected_database = dbname
        self._expected_user = user

    @contextmanager
    def transaction(self) -> Iterator[PostgresTransaction]:
        """Open one connection and explicit transaction."""

        conn = psycopg.connect(
            **self._connection_parameters
        )

        tx = None

        try:
            conn.isolation_level = IsolationLevel.READ_COMMITTED

            identity = conn.execute(
                """
                SELECT current_user,
                       current_database(),
                       session_user
                """
            ).fetchone()

            if identity != (
                self._expected_user,
                self._expected_database,
                self._expected_user,
            ):
                raise RuntimeError(
                    "Unexpected database connection identity"
                )

            # Serialize cooperating consent transactions.
            # Released automatically on commit or rollback.
            conn.execute("SET LOCAL lock_timeout = '10s'")
            conn.execute(
                "SELECT pg_advisory_xact_lock(%s, %s)",
                (0x42494F43, 1),
            )

            tx = PostgresTransaction(conn)

            yield tx

        finally:
            try:
                if tx is None or tx._active:
                    conn.rollback()
            finally:
                if tx is not None:
                    tx._close()
                conn.close()


class PostgresTransaction:
    """Storage operations sharing one database transaction."""

    def __init__(self, conn: psycopg.Connection) -> None:
        self._conn = conn
        self._active = True

    def _ensure_active(self) -> None:
        if not self._active:
            raise RuntimeError(
                "Transaction is no longer active"
            )

    def _close(self) -> None:
        self._active = False

    @staticmethod
    def _parse_id(consent_id: str) -> UUID | None:
        try:
            parsed = UUID(consent_id)
        except (ValueError, TypeError, AttributeError):
            return None

        # Preserve exact identifier matching from MVP 2.
        if str(parsed) != consent_id:
            return None

        return parsed

    @staticmethod
    def _consent_from_row(row) -> ConsentRecord | None:
        if row is None:
            return None

        return ConsentRecord(
            consent_id=str(row[0]),
            subject_id=row[1],
            purpose=row[2],
            created_at=row[3],
            revoked_at=row[4],
        )

    @staticmethod
    def _audit_from_row(row) -> AuditEvent:
        return AuditEvent(
            sequence=row[0],
            occurred_at=row[1],
            action=row[2],
            actor_id=row[3],
            actor_role=row[4],
            subject_id=row[5],
            purpose=row[6],
            consent_id=row[7],
            outcome=row[8],
            reason=row[9],
        )

    def get_consent_by_id(
        self,
        consent_id: str,
    ) -> ConsentRecord | None:

        self._ensure_active()

        parsed = self._parse_id(consent_id)

        if parsed is None:
            return None

        row = self._conn.execute(
            f"""
            SELECT {CONSENT_COLUMNS}
            FROM consent_mgmt.consents
            WHERE consent_id = %s
            """,
            (parsed,),
        ).fetchone()

        return self._consent_from_row(row)

    def get_latest_consent(
        self,
        subject_id: str,
        purpose: str,
    ) -> ConsentRecord | None:

        self._ensure_active()

        row = self._conn.execute(
            f"""
            SELECT {CONSENT_COLUMNS}
            FROM consent_mgmt.consents
            WHERE subject_id = %s
              AND purpose = %s
            ORDER BY grant_order DESC
            LIMIT 1
            """,
            (subject_id, purpose),
        ).fetchone()

        return self._consent_from_row(row)

    def create_consent(
        self,
        record: ConsentRecord,
    ) -> None:

        self._ensure_active()

        if not record.active:
            raise ValueError(
                "New consent records must be active"
            )

        try:
            # The outer transaction already exists.
            # This nested block creates a savepoint.
            with self._conn.transaction():
                self._conn.execute(
                    """
                    INSERT INTO consent_mgmt.consents (
                        consent_id,
                        subject_id,
                        purpose,
                        created_at
                    )
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        UUID(record.consent_id),
                        record.subject_id,
                        record.purpose,
                        record.created_at,
                    ),
                )

        except UniqueViolation as exc:
            if (
                exc.diag.constraint_name
                == "one_active_consent"
            ):
                raise ConsentConflict(
                    "Active consent already exists"
                ) from exc

            # Other uniqueness failures are unexpected.
            raise

    def revoke_consent(
        self,
        consent_id: str,
        revoked_at: datetime,
    ) -> ConsentRecord | None:

        self._ensure_active()

        parsed = self._parse_id(consent_id)

        if parsed is None:
            return None

        row = self._conn.execute(
            f"""
            UPDATE consent_mgmt.consents
            SET revoked_at = %s
            WHERE consent_id = %s
              AND revoked_at IS NULL
            RETURNING {CONSENT_COLUMNS}
            """,
            (revoked_at, parsed),
        ).fetchone()

        return self._consent_from_row(row)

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

        row = self._conn.execute(
            """
            INSERT INTO consent_mgmt.audit_events (
                occurred_at,
                action,
                actor_id,
                actor_role,
                subject_id,
                purpose,
                consent_id,
                outcome,
                reason
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s
            )
            RETURNING
                sequence,
                occurred_at,
                action,
                actor_id,
                actor_role,
                subject_id,
                purpose,
                consent_id,
                outcome,
                reason
            """,
            (
                occurred_at,
                action,
                actor_id,
                actor_role,
                subject_id,
                purpose,
                consent_id,
                outcome,
                reason,
            ),
        ).fetchone()

        return self._audit_from_row(row)

    def list_audit_events(self) -> tuple[AuditEvent, ...]:

        self._ensure_active()

        rows = self._conn.execute(
            """
            SELECT
                sequence,
                occurred_at,
                action,
                actor_id,
                actor_role,
                subject_id,
                purpose,
                consent_id,
                outcome,
                reason
            FROM consent_mgmt.audit_events
            ORDER BY sequence
            """
        ).fetchall()

        return tuple(
            self._audit_from_row(row)
            for row in rows
        )

    def commit(self) -> None:
        self._ensure_active()
        self._conn.commit()
        self._active = False

    def rollback(self) -> None:
        self._ensure_active()
        self._conn.rollback()
        self._active = False
