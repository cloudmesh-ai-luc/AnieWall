"""Shared transactional and PostgreSQL integration tests.

PostgreSQL tests are explicitly enabled through environment variables.
All committed records use synthetic, unique test identities.
"""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from threading import Barrier
from uuid import uuid4

import pytest

from biometric_consent.consent import (
    ConsentConflict,
    ConsentNotFound,
    ConsentRecord,
    ConsentService,
    NotAuthorized,
    Principal,
    Role,
)
from biometric_consent.memory_store import (
    MemoryStorage,
    MemoryTransaction,
)


PURPOSE = "account-authentication"
OTHER_PURPOSE = "advertising"

RUN_POSTGRES = (
    os.environ.get("BIOCONSENT_RUN_POSTGRES") == "1"
)

BACKENDS = (
    ["memory", "postgres"]
    if RUN_POSTGRES else ["memory"]
)


def now():
    return datetime.now(timezone.utc)


class TestContext:
    """Isolated synthetic identities for each test case."""

    __test__ = False

    def __init__(self, backend):
        self.backend = backend
        self.run_id = uuid4().hex

        self.subject_id = f"synthetic-test-{self.run_id}"

        self.subject = Principal(
            f"subject-{self.run_id}",
            Role.SUBJECT,
            self.subject_id,
        )

        self.client = Principal(
            f"client-{self.run_id}", Role.CLIENT
        )

        self.admin = Principal(
            f"admin-{self.run_id}", Role.ADMIN
        )

        self.auditor = Principal(
            f"auditor-{self.run_id}", Role.AUDITOR
        )

        self.actor_ids = {
            self.subject.actor_id,
            self.client.actor_id,
            self.admin.actor_id,
            self.auditor.actor_id,
        }

        if backend == "memory":
            self.transaction_class = MemoryTransaction
        else:
            from biometric_consent.postgres_store import (
                PostgresTransaction,
            )
            self.transaction_class = PostgresTransaction

        self.storage = self.new_storage()

    def new_storage(self):
        if self.backend == "memory":
            return MemoryStorage()

        from biometric_consent.postgres_store import PostgresStorage

        password = os.environ.get("BIOCONSENT_TEST_PASSWORD")

        if not password:
            pytest.fail(
                "PostgreSQL tests enabled without test password"
            )

        return PostgresStorage(
            host="127.0.0.1",
            port=5432,
            dbname="bioconsent_test",
            user="bioconsent_test_app",
            password=password,
        )

    def service(self):
        storage = (
            self.storage
            if self.backend == "memory"
            else self.new_storage()
        )

        return ConsentService(
            purposes={PURPOSE, OTHER_PURPOSE},
            client_purposes={
                self.client.actor_id: {
                    PURPOSE, OTHER_PURPOSE
                }
            },
            storage=storage,
        )

    def record(self):
        return ConsentRecord(
            consent_id=str(uuid4()),
            subject_id=self.subject_id,
            purpose=PURPOSE,
            created_at=now(),
        )

    def grant(self, service):
        return service.grant(
            actor=self.subject,
            purpose=PURPOSE,
        )

    def revoke(self, service, record):
        return service.revoke(
            actor=self.subject,
            consent_id=record.consent_id,
        )

    def verify(self, service, purpose=PURPOSE):
        return service.verify(
            actor=self.client,
            subject_id=self.subject_id,
            purpose=purpose,
        )

    def scoped_events(self, events):
        return tuple(
            event for event in events
            if event.actor_id in self.actor_ids
        )

    def events(self):
        with self.storage.transaction() as tx:
            return self.scoped_events(
                tx.list_audit_events()
            )

    def latest(self):
        with self.storage.transaction() as tx:
            return tx.get_latest_consent(
                self.subject_id, PURPOSE
            )

    def append_test_audit(self, tx, record):
        return tx.append_audit(
            occurred_at=now(),
            action="grant",
            actor_id=self.subject.actor_id,
            actor_role=Role.SUBJECT.value,
            subject_id=self.subject_id,
            purpose=PURPOSE,
            consent_id=record.consent_id,
            outcome="allow",
            reason="explicit-consent-recorded",
        )


@pytest.fixture(params=BACKENDS)
def case(request):
    return TestContext(request.param)


@pytest.fixture
def pg_case():
    if not RUN_POSTGRES:
        pytest.skip("Live PostgreSQL tests not enabled")

    return TestContext("postgres")


def test_transaction_commit(case):
    record = case.record()

    with case.storage.transaction() as tx:
        tx.create_consent(record)
        case.append_test_audit(tx, record)
        tx.commit()

    with case.storage.transaction() as tx:
        assert tx.get_consent_by_id(record.consent_id) == record

    events = case.events()
    assert len(events) == 1
    assert events[0].consent_id == record.consent_id


@pytest.mark.parametrize(
    "mode", ["no-commit", "explicit-rollback", "exception"]
)
def test_transaction_rollback(case, mode):
    record = case.record()

    if mode == "exception":
        with pytest.raises(RuntimeError, match="simulated failure"):
            with case.storage.transaction() as tx:
                tx.create_consent(record)
                case.append_test_audit(tx, record)
                raise RuntimeError("simulated failure")
    else:
        with case.storage.transaction() as tx:
            tx.create_consent(record)
            case.append_test_audit(tx, record)

            if mode == "explicit-rollback":
                tx.rollback()

    with case.storage.transaction() as tx:
        assert tx.get_consent_by_id(record.consent_id) is None

    assert case.events() == ()


@pytest.mark.parametrize("operation", ["commit", "rollback"])
def test_completed_transaction_rejects_operations(case, operation):
    with case.storage.transaction() as tx:
        getattr(tx, operation)()

        with pytest.raises(RuntimeError):
            tx.list_audit_events()

    with pytest.raises(RuntimeError):
        tx.list_audit_events()


def test_latest_consent_and_historical_records(case):
    service = case.service()

    missing = case.verify(service)
    assert missing.decision == "deny"
    assert missing.reason == "no-consent"

    first = case.grant(service)
    case.revoke(service, first)

    revoked = case.verify(service)
    assert revoked.decision == "deny"
    assert revoked.reason == "revoked"
    assert revoked.consent_id == first.consent_id

    second = case.grant(service)
    assert second.consent_id != first.consent_id

    historical = service.get_consent(
        actor=case.subject,
        consent_id=first.consent_id,
    )

    assert not historical.active
    assert case.latest() == second


def test_shared_storage_across_service_instances(case):
    first_service = case.service()
    record = case.grant(first_service)

    second_service = case.service()
    decision = case.verify(second_service)

    assert decision.decision == "allow"
    assert decision.consent_id == record.consent_id

    case.revoke(second_service, record)

    third_service = case.service()
    decision = case.verify(third_service)

    assert decision.decision == "deny"
    assert decision.reason == "revoked"


def test_denied_admin_revocation_is_audited(case):
    service = case.service()
    record = case.grant(service)

    with pytest.raises(NotAuthorized):
        service.revoke(
            actor=case.admin,
            consent_id=record.consent_id,
        )

    denied = case.events()[-1]

    assert denied.action == "revoke"
    assert denied.actor_id == case.admin.actor_id
    assert denied.actor_role == Role.ADMIN.value
    assert denied.outcome == "deny"
    assert denied.reason == "subject-authorization-failed"
    assert denied.consent_id == record.consent_id

    assert case.latest().active


def test_duplicate_grant_is_audited(case):
    service = case.service()
    record = case.grant(service)

    with pytest.raises(ConsentConflict):
        case.grant(service)

    event = case.events()[-1]

    assert event.outcome == "deny"
    assert event.reason == "already-active"
    assert event.consent_id == record.consent_id


def test_unsupported_purpose_denial_is_retained(case):
    service = case.service()

    with pytest.raises(ValueError):
        service.grant(
            actor=case.subject,
            purpose="unsupported",
        )

    event = case.events()[-1]

    assert event.action == "grant"
    assert event.outcome == "deny"
    assert event.reason == "unsupported-purpose"


def test_unknown_consent_denial_is_retained(case):
    service = case.service()

    malformed_id = f"malformed-{case.run_id}"

    with pytest.raises(ConsentNotFound):
        service.revoke(
            actor=case.subject,
            consent_id=malformed_id,
        )

    event = case.events()[-1]

    assert event.outcome == "deny"
    assert event.reason == "unknown-consent"
    assert event.consent_id == malformed_id


def invoke_operation(case, service, action, record):
    if action == "grant":
        return case.grant(service)

    if action == "revoke":
        return case.revoke(service, record)

    if action == "verify":
        return case.verify(service)

    raise AssertionError("Unknown test operation")


@pytest.mark.parametrize("action", ["grant", "revoke", "verify"])
@pytest.mark.parametrize("failure_point", ["before", "after"])
def test_audit_failure_rolls_back(
    case, monkeypatch, action, failure_point
):
    service = case.service()

    record = (
        case.grant(service)
        if action != "grant" else None
    )

    before = case.events()

    original_append = case.transaction_class.append_audit

    def fail_audit(self, **kwargs):
        if failure_point == "after":
            original_append(self, **kwargs)

        raise RuntimeError("simulated audit failure")

    with monkeypatch.context() as patch:
        patch.setattr(
            case.transaction_class,
            "append_audit",
            fail_audit,
        )

        with pytest.raises(
            RuntimeError,
            match="simulated audit failure",
        ):
            invoke_operation(case, service, action, record)

    assert case.latest() == record
    assert case.events() == before

    if record is not None:
        assert case.latest().active


def test_concurrent_duplicate_grants(case):
    workers = 10
    barrier = Barrier(workers)

    def attempt_grant(_):
        service = case.service()

        barrier.wait(timeout=10)

        try:
            case.grant(service)
            return "allow"
        except ConsentConflict:
            return "conflict"

    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(
            executor.map(
                attempt_grant,
                range(workers),
                timeout=30,
            )
        )

    assert results.count("allow") == 1
    assert results.count("conflict") == 9

    events = case.events()

    assert len(events) == 10
    assert sum(e.outcome == "allow" for e in events) == 1
    assert sum(e.outcome == "deny" for e in events) == 9

    active = case.latest()
    assert active is not None
    assert active.active

    assert all(
        e.consent_id == active.consent_id
        for e in events
    )

    sequences = [e.sequence for e in events]

    assert sequences == sorted(set(sequences))


def test_concurrent_revocation_is_idempotent(case):
    service = case.service()
    record = case.grant(service)
    barrier = Barrier(2)

    def attempt_revoke(_):
        worker_service = case.service()
        barrier.wait(timeout=10)

        return case.revoke(worker_service, record)

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(
                attempt_revoke,
                range(2),
                timeout=30,
            )
        )

    assert results[0] == results[1]
    assert not results[0].active

    revoke_events = [
        e for e in case.events()
        if e.action == "revoke"
    ]

    assert len(revoke_events) == 2

    assert {e.reason for e in revoke_events} == {
        "consent-revoked",
        "already-revoked",
    }

    decision = case.verify(service)

    assert decision.decision == "deny"
    assert decision.reason == "revoked"


def test_audit_snapshot_is_immutable(case):
    service = case.service()
    case.grant(service)

    snapshot = service.audit_events(actor=case.auditor)

    assert isinstance(snapshot, tuple)

    scoped = case.scoped_events(snapshot)

    assert len(scoped) == 2
    assert scoped[-1].action == "read-audit"
    assert scoped[-1].reason == "auditor-access"

    case.verify(service)

    assert case.scoped_events(snapshot) == scoped
    assert len(case.events()) == 3


def test_full_consent_lifecycle(case):
    """Single-run reproduction of the committed lifecycle."""

    service = case.service()

    missing = case.verify(service)

    assert missing.decision == "deny"
    assert missing.reason == "no-consent"

    original = case.grant(service)

    service = case.service()

    allowed = case.verify(service)

    assert allowed.decision == "allow"
    assert allowed.consent_id == original.consent_id

    other = case.verify(service, OTHER_PURPOSE)

    assert other.decision == "deny"
    assert other.reason == "no-consent"

    with pytest.raises(ConsentConflict):
        case.grant(service)

    with pytest.raises(NotAuthorized):
        service.revoke(
            actor=case.admin,
            consent_id=original.consent_id,
        )

    assert case.verify(service).decision == "allow"

    revoked = case.revoke(service, original)
    assert not revoked.active

    service = case.service()
    decision = case.verify(service)

    assert decision.decision == "deny"
    assert decision.reason == "revoked"
    assert decision.consent_id == original.consent_id

    assert case.revoke(service, original) == revoked

    audit = case.scoped_events(
        service.audit_events(actor=case.auditor)
    )

    assert any(
        e.actor_role == Role.ADMIN.value
        and e.action == "revoke"
        and e.outcome == "deny"
        and e.reason == "subject-authorization-failed"
        and e.consent_id == original.consent_id
        for e in audit
    )

    assert any(
        e.action == "grant"
        and e.outcome == "deny"
        and e.reason == "already-active"
        and e.consent_id == original.consent_id
        for e in audit
    )

    new_record = case.grant(service)

    assert new_record.consent_id != original.consent_id
    assert new_record.active

    historical = service.get_consent(
        actor=case.subject,
        consent_id=original.consent_id,
    )

    assert historical == revoked
    assert not historical.active

    decision = case.verify(service)

    assert decision.decision == "allow"
    assert decision.consent_id == new_record.consent_id


@pytest.mark.parametrize("action", ["grant", "revoke", "verify"])
def test_postgres_real_audit_constraint_failure(
    pg_case, monkeypatch, action
):
    """Prove rollback on a real PostgreSQL constraint error."""

    from psycopg.errors import CheckViolation
    from biometric_consent.postgres_store import PostgresTransaction

    case = pg_case
    service = case.service()

    record = (
        case.grant(service)
        if action != "grant" else None
    )

    before = case.events()
    original_append = PostgresTransaction.append_audit

    def invalid_audit(self, **kwargs):
        kwargs["outcome"] = "invalid-test-outcome"
        return original_append(self, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(
            PostgresTransaction,
            "append_audit",
            invalid_audit,
        )

        with pytest.raises(CheckViolation) as error:
            invoke_operation(case, service, action, record)

        assert error.value.sqlstate == "23514"

    assert case.latest() == record
    assert case.events() == before


def test_postgres_storage_conflict_recovery(
    pg_case, monkeypatch
):
    """Force a missed precheck and exercise real SQL conflict recovery."""

    from biometric_consent.postgres_store import PostgresTransaction

    case = pg_case
    service = case.service()
    record = case.grant(service)

    original_latest = PostgresTransaction.get_latest_consent
    calls = 0

    def miss_first_lookup(self, subject_id, purpose):
        nonlocal calls
        calls += 1

        if calls == 1:
            return None

        return original_latest(
            self, subject_id, purpose
        )

    with monkeypatch.context() as patch:
        patch.setattr(
            PostgresTransaction,
            "get_latest_consent",
            miss_first_lookup,
        )

        with pytest.raises(ConsentConflict):
            case.grant(service)

    assert calls >= 2

    events = case.events()

    assert len(events) == 2
    assert events[-1].outcome == "deny"
    assert events[-1].reason == "already-active"
    assert events[-1].consent_id == record.consent_id

    assert case.latest() == record
