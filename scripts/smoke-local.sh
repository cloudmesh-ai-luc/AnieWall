#!/usr/bin/env bash
set +x
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

trap 'unset BIOCONSENT_DB_PASSWORD' EXIT

base="assignments/reports/evidence"
mkdir -p "$base"

evidence=$(mktemp -d \
    "$base/$(date +%Y-%m-%d-%H%M%S)-smoke-local-XXXXXX")

read -r -s -p "Enter bioconsent_app password: " BIOCONSENT_DB_PASSWORD
echo

if [[ -z "$BIOCONSENT_DB_PASSWORD" ]]; then
    echo "ERROR: Development database password required"
    exit 1
fi

export BIOCONSENT_DB_PASSWORD

if python scripts/smoke-local.py \
    --evidence "$evidence" \
    2>&1 | tee "$evidence/smoke-verification.txt"
then
    rc=0
else
    rc=$?
fi

echo "Exit code: $rc" | tee -a "$evidence/smoke-verification.txt"

echo "Evidence directory: $evidence"

exit "$rc"
