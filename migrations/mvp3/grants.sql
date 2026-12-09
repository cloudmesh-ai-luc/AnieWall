-- Execute separately in bioconsent_dev and bioconsent_test.

BEGIN;

DO $$
DECLARE
    app_role TEXT;
BEGIN
    CASE current_database()
        WHEN 'bioconsent_dev' THEN
            app_role := 'bioconsent_app';

        WHEN 'bioconsent_test' THEN
            app_role := 'bioconsent_test_app';

        ELSE
            RAISE EXCEPTION
                'Incorrect database: %', current_database();
    END CASE;

    EXECUTE format(
        'REVOKE ALL ON SCHEMA consent_mgmt FROM %I',
        app_role
    );

    EXECUTE format(
        'GRANT USAGE ON SCHEMA consent_mgmt TO %I',
        app_role
    );

    EXECUTE format(
        'REVOKE ALL ON ALL TABLES
         IN SCHEMA consent_mgmt FROM %I',
        app_role
    );

    EXECUTE format(
        'GRANT SELECT ON consent_mgmt.consents TO %I',
        app_role
    );

    EXECUTE format(
        'GRANT INSERT (
            consent_id,
            subject_id,
            purpose,
            created_at
         ) ON consent_mgmt.consents TO %I',
        app_role
    );

    EXECUTE format(
        'GRANT UPDATE (revoked_at)
         ON consent_mgmt.consents TO %I',
        app_role
    );

    EXECUTE format(
        'REVOKE DELETE, TRUNCATE
         ON consent_mgmt.consents FROM %I',
        app_role
    );

    EXECUTE format(
        'GRANT SELECT
         ON consent_mgmt.audit_events TO %I',
        app_role
    );

    EXECUTE format(
        'GRANT INSERT (
            occurred_at,
            action,
            actor_id,
            actor_role,
            subject_id,
            purpose,
            consent_id,
            outcome,
            reason
         ) ON consent_mgmt.audit_events TO %I',
        app_role
    );

    EXECUTE format(
        'REVOKE UPDATE, DELETE, TRUNCATE
         ON consent_mgmt.audit_events FROM %I',
        app_role
    );

    EXECUTE format(
        'REVOKE ALL ON ALL SEQUENCES
         IN SCHEMA consent_mgmt FROM %I',
        app_role
    );
END;
$$;

COMMIT;
