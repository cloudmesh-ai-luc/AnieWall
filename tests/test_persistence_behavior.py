"""MVP 3 transactional storage and security regression tests."""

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
SUBJECT_ID = "synthetic-subject-001"

SUBJECT = Principal("subject-001", Role.SUBJECT, SUBJECT_ID)
CLIENT = Principal("client-001", Role.CLIENT)
ADMIN = Principal("admin-001", Role.ADMIN)
AUDITOR = Principal("auditor-001", Role.AUDITOR)


@pytest.fixture(params=[MemoryStorage], ids=["memory"])
def storage(request):
    return request.param()


def make_service(storage):
    return ConsentService(
        purposes={PURPOSE},
        client_purposes={"client-001": {PURPOSE}},
        storage=storage,
    )


@pytest.fixture
def service(storage):
    return make_service(storage)


def make_record():
    return ConsentRecord(
        consent_id=str(uuid4()),
        subject_id=SUBJECT_ID,
        purpose=PURPOSE,
        created_at=datetime.now(timezone.utc),
    )


def read_events(storage):
    with storage.transaction() as tx:
        return tx.list_audit_events()


def test_transaction_commit(storage):
    record = make_record()

    with storage.transaction() as tx:
        tx.create_consent(record)
        tx.commit()

    with storage.transaction() as tx:
        assert tx.get_consent_by_id(record.consent_id) == record


@pytest.mark.parametrize(
    "mode", ["no-commit", "explicit-rollback", "exception"]
)
def test_transaction_rollback(storage, mode):
    record = make_record()

    if mode == "exception":
        with pytest.raises(RuntimeError, match="simulated failure"):
            with storage.transaction() as tx:
                tx.create_consent(record)
                raise RuntimeError("simulated failure")
    else:
        with storage.transaction() as tx:
            tx.create_consent(record)
            if mode == "explicit-rollback":
                tx.rollback()

    with storage.transaction() as tx:
        assert tx.get_consent_by_id(record.consent_id) is None


@pytest.mark.parametrize("operation", ["commit", "rollback"])
def test_completed_transaction_rejects_operations(storage, operation):
    with storage.transaction() as tx:
        getattr(tx, operation)()

        with pytest.raises(RuntimeError):
            tx.list_audit_events()


def test_latest_consent_and_historical_records(storage, service):
    missing = service.verify(
        actor=CLIENT, subject_id=SUBJECT_ID, purpose=PURPOSE
    )
    assert missing.decision == "deny"
    assert missing.reason == "no-consent"

    first = service.grant(actor=SUBJECT, purpose=PURPOSE)
    service.revoke(actor=SUBJECT, consent_id=first.consent_id)

    revoked = service.verify(
        actor=CLIENT, subject_id=SUBJECT_ID, purpose=PURPOSE
    )
    assert revoked.decision == "deny"
    assert revoked.reason == "revoked"
    assert revoked.consent_id == first.consent_id

    second = service.grant(actor=SUBJECT, purpose=PURPOSE)
    assert second.consent_id != first.consent_id

    historical = service.get_consent(
        actor=SUBJECT, consent_id=first.consent_id
    )
    assert not historical.active

    with storage.transaction() as tx:
        assert tx.get_latest_consent(SUBJECT_ID, PURPOSE) == second


def test_shared_storage_across_service_instances(storage):
    first_service = make_service(storage)
    record = first_service.grant(actor=SUBJECT, purpose=PURPOSE)

    second_service = make_service(storage)
    decision = second_service.verify(
        actor=CLIENT, subject_id=SUBJECT_ID, purpose=PURPOSE
    )
    assert decision.decision == "allow"

    second_service.revoke(
        actor=SUBJECT, consent_id=record.consent_id
    )

    third_service = make_service(storage)
    decision = third_service.verify(
        actor=CLIENT, subject_id=SUBJECT_ID, purpose=PURPOSE
    )
    assert decision.decision == "deny"
    assert decision.reason == "revoked"


def test_denied_admin_revocation_is_audited(storage, service):
    record = service.grant(actor=SUBJECT, purpose=PURPOSE)

    with pytest.raises(NotAuthorized):
        service.revoke(
            actor=ADMIN, consent_id=record.consent_id
        )

    events = read_events(storage)
    denied = events[-1]

    assert denied.action == "revoke"
    assert denied.actor_id == ADMIN.actor_id
    assert denied.actor_role == Role.ADMIN.value
    assert denied.outcome == "deny"
    assert denied.reason == "subject-authorization-failed"
    assert denied.consent_id == record.consent_id

    with storage.transaction() as tx:
        assert tx.get_consent_by_id(record.consent_id).active


def test_duplicate_grant_is_audited(storage, service):
    original = service.grant(actor=SUBJECT, purpose=PURPOSE)

    with pytest.raises(ConsentConflict):
        service.grant(actor=SUBJECT, purpose=PURPOSE)

    event = read_events(storage)[-1]
    assert event.outcome == "deny"
    assert event.reason == "already-active"
    assert event.consent_id == original.consent_id


def test_unsupported_purpose_denial_is_retained(storage, service):
    with pytest.raises(ValueError):
        service.grant(actor=SUBJECT, purpose="unsupported")

    event = read_events(storage)[-1]
    assert event.action == "grant"
    assert event.outcome == "deny"
    assert event.reason == "unsupported-purpose"


def test_unknown_consent_denial_is_retained(storage, service):
    with pytest.raises(ConsentNotFound):
        service.revoke(
            actor=SUBJECT, consent_id="malformed-identifier"
        )

    event = read_events(storage)[-1]
    assert event.outcome == "deny"
    assert event.reason == "unknown-consent"
    assert event.consent_id == "malformed-identifier"


@pytest.mark.parametrize("action", ["grant", "revoke", "verify"])
def test_memory_audit_failure_rolls_back(monkeypatch, action):
    storage = MemoryStorage()
    service = make_service(storage)

    record = None
    if action != "grant":
        record = service.grant(actor=SUBJECT, purpose=PURPOSE)

    before = read_events(storage)

    def fail_audit(self, **kwargs):
        raise RuntimeError("simulated audit failure")

    with monkeypatch.context() as patch:
        patch.setattr(MemoryTransaction, "append_audit", fail_audit)

        with pytest.raises(RuntimeError, match="simulated audit failure"):
            if action == "grant":
                service.grant(actor=SUBJECT, purpose=PURPOSE)
            elif action == "revoke":
                service.revoke(
                    actor=SUBJECT, consent_id=record.consent_id
                )
            else:
                service.verify(
                    actor=CLIENT,
                    subject_id=SUBJECT_ID,
                    purpose=PURPOSE,
                )

    with storage.transaction() as tx:
        latest = tx.get_latest_consent(SUBJECT_ID, PURPOSE)

        if action == "grant":
            assert latest is None
        else:
            assert latest == record
            assert latest.active

        assert tx.list_audit_events() == before


def test_concurrent_duplicate_grants(storage):
    workers = 10
    barrier = Barrier(workers)

    def attempt_grant(_):
        service = make_service(storage)
        barrier.wait(timeout=10)

        try:
            service.grant(actor=SUBJECT, purpose=PURPOSE)
            return "allow"
        except ConsentConflict:
            return "conflict"

    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(
            executor.map(attempt_grant, range(workers), timeout=30)
        )

    assert results.count("allow") == 1
    assert results.count("conflict") == 9

    events = read_events(storage)

    assert len(events) == 10
    assert sum(e.outcome == "allow" for e in events) == 1
    assert sum(e.outcome == "deny" for e in events) == 9

    sequences = [e.sequence for e in events]
    assert sequences == sorted(set(sequences))


def test_concurrent_revocation_is_idempotent(storage, service):
    record = service.grant(actor=SUBJECT, purpose=PURPOSE)
    barrier = Barrier(2)

    def attempt_revoke(_):
        worker_service = make_service(storage)
        barrier.wait(timeout=10)
        return worker_service.revoke(
            actor=SUBJECT, consent_id=record.consent_id
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(attempt_revoke, range(2), timeout=30)
        )

    assert results[0] == results[1]
    assert not results[0].active

    revoke_events = [
        event for event in read_events(storage)
        if event.action == "revoke"
    ]

    assert len(revoke_events) == 2
    assert {e.reason for e in revoke_events} == {
        "consent-revoked", "already-revoked"
    }


def test_audit_snapshot_is_immutable(storage, service):
    service.grant(actor=SUBJECT, purpose=PURPOSE)

    snapshot = service.audit_events(actor=AUDITOR)

    assert isinstance(snapshot, tuple)
    assert snapshot[-1].action == "read-audit"
    assert snapshot[-1].reason == "auditor-access"

    service.verify(
        actor=CLIENT, subject_id=SUBJECT_ID, purpose=PURPOSE
    )

    assert len(snapshot) == 2
    assert len(read_events(storage)) == 3
