#!/usr/bin/env bash
set +x
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

unset BIOCONSENT_RUN_POSTGRES
unset BIOCONSENT_TEST_PASSWORD

trap 'unset BIOCONSENT_TEST_PASSWORD BIOCONSENT_RUN_POSTGRES' EXIT

evidence="assignments/reports/evidence/2026-12-08-biometric-mvp3d"

mkdir -p "$evidence"

{
    date '+%Y-%m-%d %H:%M:%S %Z'
    git branch --show-current
    git rev-parse HEAD
    git status --short
    python --version
    python -m pytest --version

    python -c "import psycopg; print('Psycopg:', psycopg.__version__)"

    python -m pip check

    sha256sum \
        src/biometric_consent/consent.py \
        src/biometric_consent/storage.py \
        src/biometric_consent/memory_store.py \
        src/biometric_consent/postgres_store.py \
        tests/test_persistence_behavior.py \
        scripts/verify-mvp3d.sh

} | tee "$evidence/environment.txt"

run_suite() {
    local logfile="$1"
    local rc

    if python -m pytest -v --tb=short 2>&1 | tee "$logfile"; then
        rc=0
    else
        rc=$?
    fi

    echo "Exit code: $rc" | tee -a "$logfile"

    return "$rc"
}

echo "Running database-independent regression suite"

run_suite "$evidence/memory-tests.txt"

read -r -s -p "Enter bioconsent_test_app password: " BIOCONSENT_TEST_PASSWORD
echo

if [[ -z "$BIOCONSENT_TEST_PASSWORD" ]]; then
    echo "ERROR: Test database password is required."
    exit 1
fi

export BIOCONSENT_TEST_PASSWORD
export BIOCONSENT_RUN_POSTGRES=1

echo "Running memory and live PostgreSQL integration tests"

run_suite "$evidence/postgres-integration-tests.txt"

echo "MVP 3D VERIFICATION COMPLETED SUCCESSFULLY"
