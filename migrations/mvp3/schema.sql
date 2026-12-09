-- Execute separately in bioconsent_dev and bioconsent_test.

BEGIN;

DO $$
BEGIN
    IF current_database() NOT IN (
        'bioconsent_dev',
        'bioconsent_test'
    ) THEN
        RAISE EXCEPTION
            'Incorrect database: %', current_database();
    END IF;
END;
$$;

REVOKE ALL ON SCHEMA public FROM PUBLIC;

SET LOCAL ROLE bioconsent_owner;

CREATE SCHEMA consent_mgmt
    AUTHORIZATION bioconsent_owner;

REVOKE ALL ON SCHEMA consent_mgmt FROM PUBLIC;

CREATE TABLE consent_mgmt.consents (
    consent_id UUID PRIMARY KEY,

    grant_order BIGINT
        GENERATED ALWAYS AS IDENTITY UNIQUE,

    subject_id TEXT NOT NULL
        CHECK (length(subject_id) > 0),

    purpose TEXT NOT NULL
        CHECK (length(purpose) > 0),

    created_at TIMESTAMPTZ NOT NULL,

    revoked_at TIMESTAMPTZ,

    CONSTRAINT valid_revocation_timestamp
        CHECK (
            revoked_at IS NULL
            OR revoked_at >= created_at
        )
);

CREATE UNIQUE INDEX one_active_consent
ON consent_mgmt.consents (subject_id, purpose)
WHERE revoked_at IS NULL;

CREATE INDEX idx_latest_consent
ON consent_mgmt.consents (
    subject_id,
    purpose,
    grant_order DESC
);

CREATE TABLE consent_mgmt.audit_events (
    sequence BIGINT
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    occurred_at TIMESTAMPTZ NOT NULL,

    action TEXT NOT NULL,

    actor_id TEXT NOT NULL,

    actor_role TEXT NOT NULL,

    subject_id TEXT,

    purpose TEXT,

    consent_id TEXT,

    outcome TEXT NOT NULL
        CHECK (outcome IN ('allow', 'deny')),

    reason TEXT NOT NULL
);

CREATE INDEX idx_audit_subject
ON consent_mgmt.audit_events (
    subject_id,
    sequence
);

CREATE FUNCTION consent_mgmt.protect_revocation()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    IF OLD.revoked_at IS NOT NULL
       AND NEW.revoked_at IS DISTINCT FROM OLD.revoked_at
    THEN
        RAISE EXCEPTION
            'An existing revocation timestamp cannot be changed'
            USING ERRCODE = '23514';
    END IF;

    RETURN NEW;
END;
$$;

CREATE TRIGGER prevent_revocation_modification
BEFORE UPDATE OF revoked_at
ON consent_mgmt.consents
FOR EACH ROW
EXECUTE FUNCTION consent_mgmt.protect_revocation();

REVOKE ALL ON ALL TABLES
IN SCHEMA consent_mgmt FROM PUBLIC;

REVOKE ALL ON ALL SEQUENCES
IN SCHEMA consent_mgmt FROM PUBLIC;

REVOKE ALL ON FUNCTION
consent_mgmt.protect_revocation() FROM PUBLIC;

ALTER DEFAULT PRIVILEGES
REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;

COMMIT;
