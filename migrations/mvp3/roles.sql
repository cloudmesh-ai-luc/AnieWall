-- Initial bootstrap for a fresh PostgreSQL installation.
-- Execute as postgres, connected to the postgres database.
-- Do not run inside a single enclosing transaction.

DO $$
BEGIN
    IF current_database() <> 'postgres' THEN
        RAISE EXCEPTION 'Incorrect administrative database';
    END IF;

    IF EXISTS (
        SELECT 1 FROM pg_roles
        WHERE rolname IN (
            'bioconsent_owner',
            'bioconsent_app',
            'bioconsent_test_app'
        )
    ) OR EXISTS (
        SELECT 1 FROM pg_database
        WHERE datname IN (
            'bioconsent_dev',
            'bioconsent_test'
        )
    ) THEN
        RAISE EXCEPTION
            'Project roles or databases already exist';
    END IF;
END;
$$;

BEGIN;

CREATE ROLE bioconsent_owner
    NOLOGIN NOSUPERUSER NOCREATEDB
    NOCREATEROLE NOREPLICATION
    NOBYPASSRLS NOINHERIT;

CREATE ROLE bioconsent_app
    NOLOGIN NOSUPERUSER NOCREATEDB
    NOCREATEROLE NOREPLICATION
    NOBYPASSRLS NOINHERIT;

CREATE ROLE bioconsent_test_app
    NOLOGIN NOSUPERUSER NOCREATEDB
    NOCREATEROLE NOREPLICATION
    NOBYPASSRLS NOINHERIT;

COMMIT;

CREATE DATABASE bioconsent_dev
    OWNER bioconsent_owner;

CREATE DATABASE bioconsent_test
    OWNER bioconsent_owner;

BEGIN;

REVOKE ALL PRIVILEGES
ON DATABASE bioconsent_dev FROM PUBLIC;

REVOKE ALL PRIVILEGES
ON DATABASE bioconsent_test FROM PUBLIC;

GRANT CONNECT
ON DATABASE bioconsent_dev TO bioconsent_app;

GRANT CONNECT
ON DATABASE bioconsent_test TO bioconsent_test_app;

COMMIT;
