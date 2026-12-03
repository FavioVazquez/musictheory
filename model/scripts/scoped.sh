#!/usr/bin/env bash
# Run one heavy command in a kernel-enforced systemd user scope (CLAUDE.md "Heavy jobs"): over MemoryMax the kernel
# kills only this scope, never the box. Needs the Bash sandbox off (the user bus is blocked inside it).
#   bash model/scripts/scoped.sh 32G 4 uv run mt-sample ...     # MEMORY CORES CMD...
# Defaults for our jobs: data builds 48G / 8 cores (build_all.sh, build_data.sh scope themselves); each GPU process
# (train, sample, score, bench) 32G / 4 cores.
set -euo pipefail
MEM="${1:?usage: scoped.sh MEMORY CORES CMD...}"; CORES="${2:?usage: scoped.sh MEMORY CORES CMD...}"; shift 2
exec systemd-run --user --scope -q -p MemoryMax="$MEM" -p CPUQuota="$((CORES * 100))%" nice -n 10 "$@"
