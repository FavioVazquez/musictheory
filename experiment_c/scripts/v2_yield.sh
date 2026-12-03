# Sourced by c1750_ladder.sh and expc_gpu.sh (not run on its own). Director ruling 2026-11-26: Experiment C never runs
# next to a v2 job. Before every GPU (re)start the launcher waits, with no time limit, while any v2 GPU process is on the
# card (`python -m mtmodel.gpu v2`, vendored patch). A running C trainer (each eval) or sampler (each batch) that sees
# one checkpoints and exits 76 (YIELD_RC); the launcher then waits here and resumes. runs/PAUSE still stops everything.
# Needs PY (the vendored venv's python) and PAUSE set by the caller.
# 2026-11-29 (director): v2 runs chains of GPU jobs with seconds between them, so the wait also holds while a v2 chain
# is alive: a marker file the model lane keeps while a chain runs (first line: the chain's pid; removed on exit) or a v2
# chain tmux session. A marker with a dead pid still holds C (logged as stale; C never deletes it). Defaults equal
# mtmodel.gpu.V2_CHAIN_*_DEFAULT (tests check). EXPC_V2_CHAIN_TMUX set but empty means no tmux sessions.
export EXPC_GPU_JOB=1  # marks C's processes, so the check never counts C as v2
YIELD_RC=76
V2_CHAIN_MARKERS="${EXPC_V2_CHAIN_MARKERS-$(git rev-parse --show-toplevel)/runs/V2_GPU_CHAIN}"
V2_CHAIN_TMUX="${EXPC_V2_CHAIN_TMUX-v2-gen}"
export EXPC_V2_CHAIN_MARKERS="$V2_CHAIN_MARKERS" EXPC_V2_CHAIN_TMUX="$V2_CHAIN_TMUX"  # the same rule in C's trainer/sampler

v2_chain_alive() {  # prints a fixed label and returns 0 while a v2 chain is alive; never prints a marker's content
  local m pid name tmux="${EXPC_TMUX:-tmux}" IFS=':'
  for m in $V2_CHAIN_MARKERS; do
    [[ -n "$m" && -e "$m" ]] || continue
    pid=""; read -r pid < "$m" 2>/dev/null || true
    if [[ "$pid" =~ ^[0-9]+$ ]]; then
      if [[ -d "/proc/$pid" ]]; then echo "v2 chain marker"; else echo "v2 chain marker (stale pid)"; fi
    else echo "v2 chain marker (no pid)"; fi
    return 0
  done
  IFS=' '
  for name in $V2_CHAIN_TMUX; do
    if "$tmux" has-session -t "=$name" >/dev/null 2>&1; then echo "tmux $name"; return 0; fi
  done
  return 1
}

gpu_rule() {  # the GPU rule in force, for the launch log (director 2026-12-01): a fixed label and pids only
  local f
  f="$("$PY" -c 'from mtmodel.gpu import nvidia_smi_snapshot as s
d = s(); print("unreadable" if "error" in d else " ".join(map(str, d["foreign_pids"])))' 2>/dev/null)" || f="unreadable"
  [[ "$f" =~ ^[0-9\ ]*$ ]] || f="unreadable"
  if [[ "$f" == unreadable ]]; then echo "GPU unreadable"
  elif [[ -z "${f// /}" ]]; then echo "card ours alone (up to 42 GiB for musictheory)"
  else echo "foreign GPU pids $f: min(20, free-4) GiB"; fi
}

v2_clear_wait() {  # returns once no v2 GPU process is on the card and no v2 chain is alive; exits 4 on PAUSE
  local n=0 out rc
  while true; do
    if [[ -e "$PAUSE" ]]; then echo "$(date '+%F %T') $PAUSE exists (v2 priority); stopping" >&2; exit 4; fi
    # stdout only, and shown only when it is pids: never any other text from the check (it reads other processes'
    # command lines; mtmodel.gpu returns booleans from them, and this is the second guard)
    rc=0; out="$("$PY" -m mtmodel.gpu v2 2>/dev/null)" || rc=$?
    if (( rc == 0 )) && ! [[ "$out" =~ ^[0-9\ ]*$ ]]; then rc=1; out="unexpected output, not shown"; fi
    (( rc == 0 )) || [[ "$out" == "unexpected output, not shown" ]] || out="exit $rc"
    local chain=""
    if (( rc == 0 )) && [[ -z "$out" ]]; then
      if ! chain="$(v2_chain_alive)"; then
        (( n == 0 )) || echo "$(date '+%F %T') no v2 GPU process on the card and no v2 chain alive now; going on"
        return 0
      fi
    fi
    if (( n % 30 == 0 )); then
      if [[ -n "$chain" ]]; then echo "$(date '+%F %T') v2 chain alive ($chain); C waits (director 2026-11-29)"
      elif (( rc == 0 )); then echo "$(date '+%F %T') v2 GPU process(es) $out on the card; C waits (director 2026-11-26)"
      else echo "$(date '+%F %T') cannot read the GPU ($out); C waits" >&2; fi
    fi
    n=$(( n + 1 )); sleep "${V2_POLL_S:-60}"
  done
}
