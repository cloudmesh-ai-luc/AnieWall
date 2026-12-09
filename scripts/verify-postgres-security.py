"""Live PostgreSQL security verification using synthetic records."""

import os
from datetime import datetime, timezone
from uuid import uuid4

import psycopg


if not __debug__:
    raise RuntimeError("Assertions must remain enabled")

password = os.environ.get("BIOCONSENT_TEST_PASSWORD")

if not password:
    raise RuntimeError("Test database password required")

consent_id = uuid4()
subject_id = f"synthetic-security-{uuid4()}"
purpose = "account-authentication"

passed = 0


def check(label):
    global passed
    passed += 1
    print(f"PASS: {label}", flush=True)


print("LIVE POSTGRESQL SECURITY VERIFICATION")
print("Timestamp:", datetime.now(timezone.utc).isoformat())
print("Psycopg:", psycopg.__version__)


with psycopg.connect(
    host=os.environ.get(
        "BIOCONSENT_TEST_DB_HOST", "127.0.0.1"
    ),
    port=int(os.environ.get(
        "BIOCONSENT_TEST_DB_PORT", "5432"
    )),
    dbname="bioconsent_test",
    user="bioconsent_test_app",
    password=password,
    connect_timeout=5,
    autocommit=True,
) as conn:

    identity = conn.execute(
        "SELECT current_user, current_database(), session_user"
    ).fetchone()

    assert identity == (
        "bioconsent_test_app",
        "bioconsent_test",
        "bioconsent_test_app",
    ), "STOP: Incorrect database or role"

    check("Restricted Psycopg connection")

    print("Database:", identity[1])
    print("Role:", identity[0])

    def expect_denied(
        label, statement, params=(), code="42501"
    ):
        try:
            with conn.transaction():
                conn.execute(statement, params)

        except psycopg.Error as exc:
            if exc.sqlstate != code:
                raise

            check(f"{label} (SQLSTATE {code})")

        else:
            raise AssertionError(
                f"SECURITY FAILURE: {label} was not blocked"
            )

    with conn.transaction(force_rollback=True):

        row = conn.execute(
            """
            INSERT INTO consent_mgmt.consents (
                consent_id, subject_id, purpose, created_at
            )
            VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
            RETURNING consent_id, grant_order
            """,
            (consent_id, subject_id, purpose),
        ).fetchone()

        assert row[0] == consent_id
        assert row[1] > 0

        check("Consent insertion with generated identity")

        audit = conn.execute(
            """
            INSERT INTO consent_mgmt.audit_events (
                occurred_at, action, actor_id,
                actor_role, subject_id, purpose,
                consent_id, outcome, reason
            )
            VALUES (
                CURRENT_TIMESTAMP,
                'grant',
                'synthetic-actor',
                'subject',
                %s, %s, %s,
                'allow',
                'explicit-consent-recorded'
            )
            RETURNING sequence
            """,
            (subject_id, purpose, str(consent_id)),
        ).fetchone()

        sequence = audit[0]

        assert sequence > 0

        check("Audit insertion with generated sequence")

        expect_denied(
            "Duplicate active consent blocked",
            """
            INSERT INTO consent_mgmt.consents (
                consent_id, subject_id, purpose, created_at
            )
            VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
            """,
            (uuid4(), subject_id, purpose),
            code="23505",
        )

        expect_denied(
            "Subject identity modification blocked",
            """
            UPDATE consent_mgmt.consents
            SET subject_id = 'unauthorized-change'
            WHERE consent_id = %s
            """,
            (consent_id,),
        )

        expect_denied(
            "Consent deletion blocked",
            """
            DELETE FROM consent_mgmt.consents
            WHERE consent_id = %s
            """,
            (consent_id,),
        )

        expect_denied(
            "Consent truncation blocked",
            "TRUNCATE consent_mgmt.consents",
        )

        expect_denied(
            "Audit modification blocked",
            """
            UPDATE consent_mgmt.audit_events
            SET reason = 'tampered'
            WHERE sequence = %s
            """,
            (sequence,),
        )

        expect_denied(
            "Audit deletion blocked",
            """
            DELETE FROM consent_mgmt.audit_events
            WHERE sequence = %s
            """,
            (sequence,),
        )

        expect_denied(
            "Audit truncation blocked",
            "TRUNCATE consent_mgmt.audit_events",
        )

        revoked = conn.execute(
            """
            UPDATE consent_mgmt.consents
            SET revoked_at = CURRENT_TIMESTAMP
            WHERE consent_id = %s
              AND revoked_at IS NULL
            RETURNING revoked_at
            """,
            (consent_id,),
        ).fetchone()

        assert revoked is not None
        assert revoked[0] is not None

        check("Authorized database revocation update")

        expect_denied(
            "Unauthorized reactivation blocked",
            """
            UPDATE consent_mgmt.consents
            SET revoked_at = NULL
            WHERE consent_id = %s
            """,
            (consent_id,),
            code="23514",
        )

        expect_denied(
            "Revocation timestamp modification blocked",
            """
            UPDATE consent_mgmt.consents
            SET revoked_at =
                revoked_at + INTERVAL '1 second'
            WHERE consent_id = %s
            """,
            (consent_id,),
            code="23514",
        )

        expect_denied(
            "Database owner role assumption blocked",
            "SET ROLE bioconsent_owner",
        )

        expect_denied(
            "Unauthorized schema creation blocked",
            "CREATE SCHEMA unauthorized_security_test",
        )

    remaining_consents = conn.execute(
        """
        SELECT count(*)
        FROM consent_mgmt.consents
        WHERE consent_id = %s
        """,
        (consent_id,),
    ).fetchone()[0]

    remaining_events = conn.execute(
        """
        SELECT count(*)
        FROM consent_mgmt.audit_events
        WHERE consent_id = %s
        """,
        (str(consent_id),),
    ).fetchone()[0]

    assert remaining_consents == 0
    assert remaining_events == 0

    check("Synthetic test records rolled back")


assert passed == 16

print(f"\nALL {passed} DATABASE SECURITY CHECKS PASSED")
