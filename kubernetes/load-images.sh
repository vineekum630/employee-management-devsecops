#!/bin/bash
set -euo pipefail

cluster="employee-management"
app_image="docker-app:latest"
postgres_image="postgres:17-alpine"

if ! command -v kind >/dev/null 2>&1; then
    printf '%s\n' 'kind was not found on PATH.' >&2
    exit 127
fi
if ! command -v docker >/dev/null 2>&1; then
    printf '%s\n' 'docker was not found on PATH.' >&2
    exit 127
fi

case "$(uname -m)" in
    arm64|aarch64)
        platform="linux/arm64"
        ;;
    x86_64|amd64)
        platform="linux/amd64"
        ;;
    *)
        printf 'Unsupported host architecture: %s\n' "$(uname -m)" >&2
        exit 1
        ;;
esac

kind load docker-image "$app_image" --name "$cluster"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT
docker image save --platform "$platform" \
    --output "$tmp_dir/postgres.tar" "$postgres_image"
kind load image-archive "$tmp_dir/postgres.tar" --name "$cluster"
