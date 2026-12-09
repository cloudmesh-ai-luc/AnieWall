#!/usr/bin/env bash
set +x
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

export OS_CLOUD=jetstream

cloudmesh_repo="$HOME/work/cloudmesh-ai-vm"
expected_commit="93efff4f9b57eb1ed0aba91d25a92ad464299b61"

actual_commit=$(git -C "$cloudmesh_repo" rev-parse HEAD)

if [[ "$actual_commit" != "$expected_commit" ]]; then
    echo "STOP: Unexpected Cloudmesh version"
    exit 1
fi

base="assignments/reports/evidence"
mkdir -p "$base"

evidence=$(mktemp -d \
    "$base/$(date +%Y-%m-%d-%H%M%S)-jetstream-provision-XXXXXX")

{
    echo "JETSTREAM2 VM PROVISIONING"
    date '+%Y-%m-%d %H:%M:%S %Z'

    echo "Application commit:"
    git rev-parse HEAD

    echo "Cloudmesh commit:"
    echo "$actual_commit"

    python --version

    sha256sum scripts/provision-jetstream.sh

} | tee "$evidence/environment.txt"

if python -u - <<'PY' 2>&1 | tee "$evidence/provisioning.txt"
from pathlib import Path

import openstack

from cloudmesh.ai.vm.providers import get_provider

name = "swallace6-bioconsent-mvp4"
image = "Featured-Ubuntu24"
flavor = "m3.small"

provider = get_provider("jetstream")
config = provider.get_cloud_config("jetstream")

for key in (
    "key_name",
    "key_path",
    "user",
    "network",
    "security_group",
):
    if not config.get(key):
        raise SystemExit(f"STOP: Missing configuration: {key}")

key_path = Path(config["key_path"]).expanduser()

if not key_path.is_file():
    raise SystemExit("STOP: Configured SSH key file not found")

conn = openstack.connect(cloud="jetstream")

existing = [
    server for server in conn.compute.servers(name=name)
    if server.name == name
]

if existing:
    raise SystemExit(
        "STOP: VM name already exists. Inspect before retrying."
    )

keypair = conn.compute.find_keypair(config["key_name"])

if keypair is None:
    raise SystemExit("STOP: Configured cloud SSH key not found")

print("PASS: VM name available")
print("PASS: Local SSH key file exists")
print("PASS: Cloud SSH key registered")

print("Provider: jetstream")
print("VM name:", name)
print("Requested image:", image)
print("Requested flavor:", flavor)
print("SSH username:", config["user"])
print("Security group:", config["security_group"])

print("Starting VM through Cloudmesh...")

result = provider.start(
    name=name,
    image=image,
    flavor=flavor,
    assign_ip=True,
)

if not result:
    raise RuntimeError("Cloudmesh reported provisioning failure")

servers = [
    server for server in conn.compute.servers(name=name)
    if server.name == name
]

if len(servers) != 1:
    raise RuntimeError("Expected exactly one matching VM")

server = conn.compute.get_server(servers[0].id)

print("VM identifier:", server.id)
print("VM status:", server.status)

if server.status.upper() != "ACTIVE":
    raise RuntimeError("VM is not ACTIVE")

print("PASS: Jetstream2 VM is ACTIVE")
print("PROVISIONING COMPLETED SUCCESSFULLY")
PY
then
    rc=0
else
    rc=$?
fi

echo "Exit code: $rc" | tee -a "$evidence/provisioning.txt"
echo "Evidence directory: $evidence"

exit "$rc"
