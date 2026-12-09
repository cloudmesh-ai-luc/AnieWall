#!/usr/bin/env bash
(
set +x
set -euo pipefail

: "${BIOCONSENT_DB_PASSWORD:?Development password required}"
: "${BIOCONSENT_TEST_PASSWORD:?Test password required}"

if [[ "$BIOCONSENT_DB_PASSWORD" == "$BIOCONSENT_TEST_PASSWORD" ]]; then
    echo "ERROR: Application passwords must be distinct"
    exit 1
fi

migration_dir="/opt/bioconsent/migrations"

echo "Creating isolated databases and restricted roles"

psql -X -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname postgres \
    --file "$migration_dir/roles.sql"

for database in bioconsent_dev bioconsent_test
do
    echo "Initializing $database"

    psql -X -v ON_ERROR_STOP=1 \
        --username "$POSTGRES_USER" \
        --dbname "$database" \
        --file "$migration_dir/schema.sql"

    psql -X -v ON_ERROR_STOP=1 \
        --username "$POSTGRES_USER" \
        --dbname "$database" \
        --file "$migration_dir/grants.sql"
done

echo "Configuring restricted application authentication"

psql -X -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname postgres <<'SQL'
\getenv dev_password BIOCONSENT_DB_PASSWORD
\getenv test_password BIOCONSENT_TEST_PASSWORD

SET password_encryption = 'scram-sha-256';

ALTER ROLE bioconsent_app
    LOGIN PASSWORD :'dev_password';

ALTER ROLE bioconsent_test_app
    LOGIN PASSWORD :'test_password';
SQL

touch "$PGDATA/.bioconsent-initialized"

echo "BIOCONSENT DATABASE INITIALIZATION COMPLETE"
)
