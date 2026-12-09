"""Environment-based storage configuration."""

import os

from .memory_store import MemoryStorage


def create_storage():
    backend = os.environ.get(
        "BIOCONSENT_STORAGE", "memory"
    )

    if backend == "memory":
        return MemoryStorage()

    if backend != "postgres":
        raise RuntimeError("Unsupported consent storage backend")

    from .postgres_store import PostgresStorage

    password = os.environ.get("BIOCONSENT_DB_PASSWORD")

    if not password:
        raise RuntimeError(
            "PostgreSQL storage requires a database password"
        )

    storage = PostgresStorage(
        host=os.environ.get(
            "BIOCONSENT_DB_HOST", "127.0.0.1"
        ),
        port=int(os.environ.get(
            "BIOCONSENT_DB_PORT", "5432"
        )),
        dbname=os.environ.get(
            "BIOCONSENT_DB_NAME", "bioconsent_dev"
        ),
        user=os.environ.get(
            "BIOCONSENT_DB_USER", "bioconsent_app"
        ),
        password=password,
    )

    # Fail during startup if the database is unavailable
    # or the expected tables cannot be accessed.
    with storage.transaction() as tx:
        tx.get_latest_consent(
            "synthetic-startup-probe",
            "account-authentication",
        )
        tx.list_audit_events()

    return storage
