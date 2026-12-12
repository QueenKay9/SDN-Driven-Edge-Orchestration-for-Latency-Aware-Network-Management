#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

for command in mn ovs-vsctl; do
    if ! command -v "$command" >/dev/null 2>&1; then
        printf 'Required command not found: %s\n' "$command" >&2
        exit 1
    fi
done

printf 'Launching the three-site topology; use Ctrl-D to stop it.\n'
exec sudo mn --custom "$repo_root/topology/three_site.py" --topo three_site
