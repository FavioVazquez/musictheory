#!/usr/bin/env bash
# Experiment C selection (docs/expc/PREREGISTRATION.md section 5.2, frozen on main a208dc7), one training seed s:
#   population R (arm C, primary)      runs/sel/c1750-Csel-s<s>              <- runs/gen/c1750-C-s<s>, keep 2,000
#     selection-aware null             runs/sel/c1750-null-<kind>-sel-s<s>   <- runs/null/c1750-null-<kind>-s<s>
#                                      (kind: ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random) and
#                                      runs/gen/c1750-{ckpt10C,ckpt30C}-s<s>, keep 2,000
#     heldout_sel                      runs/sel/c1750-heldout_sel-s<s>       <- runs/null/c1750-null-heldout_pool-s<s>,
#                                      keep fraction 0.2
#   population N (arm C-N, exploratory) the same 10 with --population N: c1750-CN-s<s>, c1750-null-<kind>-selN-s<s>,
#                                      c1750-heldout_selN-s<s>
# Names as told to the release lane on 2026-11-27, except arm C: c1750-Csel-s<s> (2026-12-01), since freeze manifests are
# named by the run dir's basename and runs/gen/c1750-C-s<s> already has frozen/c1750-C-s<s>.json. The N nulls add "selN".
# POPS (default "R N"): the populations to run, R first (the verdict path). Each pool's NLL is its own seed's
# best.pt (runs/nll/s<s>-<what>.jsonl, from c1750_gen.sh score) and the floor is that model's c_val NLL
# (runs/nll/s<s>-val.jsonl). Before anything, scripts/frozen_gate.py must pass for the seed (all 13 input pools frozen)
# and every NLL file must exist. A finished selection (selection.json present) is skipped; a partial one is removed
# and redone. The kept runs are frozen by eval before analysis. select_c prints only counts and thresholds; they go to
# runs/logs/select/, never to the terminal.
# CPU only. Launch scoped, sandbox off (director 2026-12-01): project-room.sh 4 24 && scope-room.sh 4 30 &&
#   scoped.sh 24G 4 bash experiment_c/scripts/c1750_select.sh SEED
set -euo pipefail
S="${1:?usage: c1750_select.sh SEED}"
[[ "$S" =~ ^[0-9]+$ ]] || { echo "bad seed $S" >&2; exit 2; }
EXPC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNS="${RUNS_ROOT:-$EXPC/runs}"
PY="${PY:-python3}"
GATE_PY="${GATE_PY:-$EXPC/vendor/model/.venv/bin/python}"
SEL="$RUNS/sel"; NLL="$RUNS/nll"; LOG="$RUNS/logs/select"
NULL_KINDS=(ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random)
log() { echo "$(date -u '+%F %T') select s$S: $*"; }

[[ -n "${SKIP_GATE:-}" ]] || "$GATE_PY" -I "$EXPC/scripts/frozen_gate.py" "$S" >/dev/null \
  || { log "frozen gate failed; refusing" >&2; exit 3; }
jobs=()  # "<out name>|<pool dir>|<nll file>|<keep args>"
for pop in ${POPS:-R N}; do
  if [[ $pop == R ]]; then arm=Csel; tag=sel; else arm=CN; tag=selN; fi
  jobs+=("$pop|c1750-$arm-s$S|$RUNS/gen/c1750-C-s$S|$NLL/s$S-C.jsonl|--keep 2000")
  for k in "${NULL_KINDS[@]}"; do
    jobs+=("$pop|c1750-null-$k-$tag-s$S|$RUNS/null/c1750-null-$k-s$S|$NLL/s$S-null-$k.jsonl|--keep 2000")
  done
  for k in ckpt10C ckpt30C; do
    jobs+=("$pop|c1750-null-$k-$tag-s$S|$RUNS/gen/c1750-$k-s$S|$NLL/s$S-$k.jsonl|--keep 2000")
  done
  h=heldout_sel; [[ $pop == N ]] && h=heldout_selN
  jobs+=("$pop|c1750-$h-s$S|$RUNS/null/c1750-null-heldout_pool-s$S|$NLL/s$S-null-heldout_pool.jsonl|--keep-fraction 0.2")
done
val="$NLL/s$S-val.jsonl"
missing=0
for j in "${jobs[@]}"; do IFS='|' read -r _ _ pool nll _ <<<"$j"
  [[ -d "$pool" && -s "$nll" ]] || { log "missing input for $(basename "$pool")"; missing=1; }
done
[[ -s "$val" ]] || { log "missing $val"; missing=1; }
(( missing == 0 )) || { log "inputs incomplete; refusing" >&2; exit 3; }
mkdir -p "$SEL" "$LOG"
# One writer per (seed, population): a second chain that reaches a busy pair skips it (exit 0) instead of racing on
# the same output dirs (2026-12-01, two chains in parallel). The final check is that all 60 selections exist.
exec 8>"$SEL/.lock-s$S-${POPS:-R N}"
flock -n 8 || { log "busy (another chain holds s$S ${POPS:-R N}); skipping"; exit 0; }
n=0
for j in "${jobs[@]}"; do
  IFS='|' read -r pop name pool nll keep <<<"$j"
  out="$SEL/$name"
  if [[ -f "$out/selection.json" ]]; then log "keep $name (done)"; continue; fi
  [[ -e "$out" ]] && rm -rf -- "${out:?}"  # a partial run from an interrupted selection
  log "start $name (population $pop)"
  rc=0; "$PY" -I "$EXPC/src/expc/select_c.py" --pool "$pool" --nll "$nll" --val-nll "$val" --population "$pop" \
    $keep --out "$out" > "$LOG/$name.json" 2> "$LOG/$name.err" || rc=$?
  (( rc == 0 )) || { log "$name: select_c exited $rc (see $LOG/$name.err)" >&2; exit "$rc"; }
  n=$(( n + 1 ))
  log "done $name"  # no kept count: selection outcomes stay unread until the report (2026-12-01)
done
log "all ${#jobs[@]} selections present ($n new)"
