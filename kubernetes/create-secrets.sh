#!/bin/bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
repo_root="$(cd -- "$script_dir/.." && pwd)"
env_file="$repo_root/.env.postgres"
namespace="employee-management"

if ! command -v kubectl >/dev/null 2>&1; then
    printf '%s\n' 'kubectl was not found on PATH.' >&2
    exit 127
fi

if [ ! -f "$env_file" ]; then
    printf '%s\n' 'Missing .env.postgres; create it from .env.postgres.example first.' >&2
    exit 1
fi

tmp_dir="$(mktemp -d)"
chmod 700 "$tmp_dir"
trap 'rm -rf "$tmp_dir"' EXIT

python3 - "$env_file" "$tmp_dir/api.env" <<'PY'
from pathlib import Path
from urllib.parse import quote
import os
import sys

source = Path(sys.argv[1])
target = Path(sys.argv[2])
required = {"POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB"}
values = {}

for line in source.read_text(encoding="utf-8").splitlines():
    if not line or line.lstrip().startswith("#"):
        continue
    key, separator, value = line.partition("=")
    if separator and key in required:
        if key in values:
            raise SystemExit(f"Duplicate key in .env.postgres: {key}")
        values[key] = value

missing = required - values.keys()
if missing:
    raise SystemExit(
        f"Missing required keys in .env.postgres: {', '.join(sorted(missing))}"
    )
if any(not values[key] for key in required):
    raise SystemExit("A required PostgreSQL value is empty.")

database_url = (
    f"postgresql+psycopg://{quote(values['POSTGRES_USER'], safe='')}:"
    f"{quote(values['POSTGRES_PASSWORD'], safe='')}@postgres:5432/"
    f"{quote(values['POSTGRES_DB'], safe='')}"
)
target.write_text(f"DATABASE_URL={database_url}\n", encoding="utf-8")
os.chmod(target, 0o600)
PY

kubectl create secret generic employee-management-postgres \
    --namespace "$namespace" \
    --from-env-file="$env_file" --dry-run=client -o yaml |
    kubectl apply -f -
kubectl create secret generic employee-management-api \
    --namespace "$namespace" \
    --from-env-file="$tmp_dir/api.env" --dry-run=client -o yaml |
    kubectl apply -f -
