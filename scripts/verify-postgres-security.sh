#!/usr/bin/env bash
set +x
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

trap 'unset BIOCONSENT_TEST_PASSWORD' EXIT

base="assignments/reports/evidence"
mkdir -p "$base"

evidence=$(mktemp -d \
    "$base/$(date +%Y-%m-%d-%H%M%S)-postgres-security-XXXXXX")

{
    date '+%Y-%m-%d %H:%M:%S %Z'
    git branch --show-current
    git rev-parse HEAD
    python --version

    sha256sum \
        migrations/mvp3/roles.sql \
        migrations/mvp3/schema.sql \
        migrations/mvp3/grants.sql \
        scripts/verify-postgres-security.py \
        scripts/verify-postgres-security.sh

} | tee "$evidence/environment.txt"

read -r -s -p "Enter bioconsent_test_app password: " BIOCONSENT_TEST_PASSWORD
echo

if [[ -z "$BIOCONSENT_TEST_PASSWORD" ]]; then
    echo "ERROR: Test database password required"
    exit 1
fi

export BIOCONSENT_TEST_PASSWORD

if python scripts/verify-postgres-security.py \
    2>&1 | tee "$evidence/security-verification.txt"
then
    rc=0
else
    rc=$?
fi

echo "Exit code: $rc" | tee -a "$evidence/security-verification.txt"
echo "Evidence directory: $evidence"

exit "$rc"
