#!/usr/bin/env bash
set -Eeuo pipefail

export COLUMNS=200
export NO_COLOR=1
unset OS_CLOUD

VM="swallace6-js2-smoke-$(date +%m%d-%H%M%S)-$$"
LOGDIR="$HOME/work/cmx-dec03-evidence/$VM"
mkdir -p "$LOGDIR"

cleanup_needed=0

cleanup() {
    if [ "$cleanup_needed" -eq 1 ]; then
        echo "Attempting cleanup of test VM: $VM"
        cmx vm delete "$VM" --cloud jetstream || true
        cmx vm list vms --cloud jetstream || true
    fi
}

trap cleanup EXIT

echo "Jetstream2 Live Lifecycle Smoke Test"
date
git branch --show-current
git rev-parse HEAD
python --version
echo "Test VM: $VM"

echo "=== Provider inventory ==="
cmx vm list vms --cloud jetstream

echo "=== Start VM ==="
cleanup_needed=1
cmx vm start "$VM" --cloud jetstream

echo "=== Verify active VM ==="
cmx vm info "$VM" --cloud jetstream |
    tee "$LOGDIR/active.txt"

grep -q "State: ACTIVE" "$LOGDIR/active.txt"

echo "=== Verify inventory ==="
cmx vm list vms --cloud jetstream |
    tee "$LOGDIR/inventory.txt"

grep -Fq "$VM" "$LOGDIR/inventory.txt"

echo "=== Guest execution ==="
cmx vm run "$VM" "hostname" --cloud jetstream |
    tee "$LOGDIR/hostname.txt"

grep -Fxq "$VM" "$LOGDIR/hostname.txt"

echo "=== Stop VM ==="
cmx vm stop "$VM" --cloud jetstream

echo "=== Verify stopped state ==="
for attempt in {1..12}; do
    cmx vm info "$VM" --cloud jetstream |
        tee "$LOGDIR/stopped.txt"

    if grep -q "State: SHUTOFF" "$LOGDIR/stopped.txt"; then
        break
    fi

    echo "Waiting for VM to reach SHUTOFF state (attempt $attempt/12)..."
    sleep 5
done

grep -q "State: SHUTOFF" "$LOGDIR/stopped.txt"

echo "=== Delete VM ==="
cmx vm delete "$VM" --cloud jetstream

echo "=== Verify cleanup ==="
for attempt in {1..12}; do
    cmx vm list vms --cloud jetstream |
        tee "$LOGDIR/cleanup.txt"

    if ! grep -Fq "$VM" "$LOGDIR/cleanup.txt"; then
        break
    fi

    echo "Waiting for deletion to complete..."
    sleep 5
done

if grep -Fq "$VM" "$LOGDIR/cleanup.txt"; then
    echo "FAIL: Final VM removal not confirmed."
    exit 1
fi

cleanup_needed=0

echo "PASS: Jetstream2 lifecycle smoke test"
date
