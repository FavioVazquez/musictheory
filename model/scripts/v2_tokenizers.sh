#!/usr/bin/env bash
# v2 BPE tokenizers (director 2026-11-24): bash runs/v2-tok/run.sh <manifest sha256>; main1909 then calib1890, one scope
# at a time (build_data.sh self-scopes: 8 cores, 48G). Every input checked against the manifest (sha256 + size) before
# and after. Needs the sandbox off (systemd-run). The log names files repo-relative (data/build/v2/..., runs/...): the
# two checkout roots are stripped from the build output, so a committed copy names no machine, user or worktree.
set -euo pipefail
WT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"  # this checkout (model/scripts/../..)
B="${BUILD:?set BUILD to the v2 data build dir (data/build/v2 of the data checkout)}"
DATA_ROOT="${B%/data/build/v2}"
rel() { sed -u -e "s#$DATA_ROOT/##g" -e "s#$WT/##g"; }
WANT="${1:?usage: run.sh MANIFEST_SHA256 (from the director)}"
FILES=(train.jsonl text_train.jsonl calib1890/train.jsonl calib1890/text_train.jsonl)
log() { echo "$(date -u '+%F %T') UTC v2-tok: $*"; }
cd "$WT"

verify() {
  local got; got="$(sha256sum "$B/manifest.json" | cut -d' ' -f1)"
  [[ "$got" == "$WANT" ]] || { log "manifest sha256 $got != $WANT"; return 1; }
  log "manifest.json sha256 $got OK"
  local f want_sha want_bytes size pids=() i=0
  for f in "${FILES[@]}"; do
    read -r want_sha want_bytes < <(python3 -I -c 'import json,sys; e=json.load(open(sys.argv[1]))["files"][sys.argv[2]]; print(e["sha256"], e["bytes"])' "$B/manifest.json" "$f")
    size="$(stat -c %s "$B/$f")"
    [[ "$size" == "$want_bytes" ]] || { log "$f size $size != manifest $want_bytes"; return 1; }
    ( s="$(sha256sum "$B/$f" | cut -d' ' -f1)"; [[ "$s" == "$want_sha" ]] && echo "OK $f $s $size" || { echo "BAD $f $s != $want_sha"; exit 1; } ) &
    pids+=($!)
  done
  local rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
  (( rc == 0 )) || { log "input sha256 mismatch"; return 1; }
  log "all ${#FILES[@]} inputs match the manifest (sha256 + bytes)"
}

no_build_scope() {
  if systemctl --user list-units --type=scope --no-pager | grep -q 'build_data'; then
    log "a build_data scope is still listed:"; systemctl --user list-units --type=scope --no-pager | grep 'build_data'; return 1
  fi
  log "no build_data scope listed"
}

log "start (pid $$)"
no_build_scope
verify
for e in main1909 calib1890; do
  [[ ! -e runs/data/v2-$e ]] || { log "runs/data/v2-$e already exists; stopping"; exit 1; }
  log "build $e (TOKENIZER_ONLY=1, THREADS=8)"
  TOKENIZER_ONLY=1 THREADS=8 bash model/scripts/build_data.sh "$B" "$e" 2>&1 | rel
  log "build $e exited 0"
  sleep 2; no_build_scope
done
verify
log "DONE"
