# Sourced by c1750_ladder.sh and expc_gpu.sh (not run on its own). Owner's split of the box (director via the model
# lane, 2026-12-01 ~00:55 UTC): musictheory's scopes together take at most 14 cores / 88 GB, the whole box at most
# 30 cores / 200 GB (another project has 16 / 112). Before every scoped launch C waits, with no time limit, until its
# own scope fits under both sums. A sum adds the CPUQuota and MemoryMax limits of the active systemd user scopes
# (run-*.scope), as model's v2_gen_pools.sh does, but also counts scopes that hold a GPU process (stricter). A scope is
# musictheory's when any of its processes works under EXPC_PROJECT_ROOT, or when none can be read (an unreadable scope
# never makes room). No CPU quota counts as 32 cores, no memory limit as 250 GB. If the user scopes cannot be read
# (a sandboxed shell has no user bus) C waits: never "total 0". Only numbers leave this code, never a unit's
# description or a process's path. Needs PAUSE set by the caller.
# C's own scope: MEM_MAX (default 16G, whole GB only) and CPU_QUOTA (default 200%: at most 2 cores, director
# 2026-11-29). 16G (was 32G, 2026-12-01): C's data is 44 MB, so a C trainer or sampler is torch + CUDA in memory.
# Overrides for tests: EXPC_SYSTEMCTL, EXPC_CGROUP_ROOT, EXPC_PROC_ROOT, EXPC_PROJECT_ROOT, ROOM_POLL_S.
EXPC_PROJECT_ROOT="${EXPC_PROJECT_ROOT:-$(git rev-parse --show-toplevel)}"
# Signpost lends musictheory room until Thu 2026-12-03 06:00 UTC (director 2026-12-01): 22 cores / 150 GB in that
# window, then 14 / 88 again. Read at every check (project_caps), so a launcher started in the window falls back by
# itself. PROJ_CPU_MAX / PROJ_MEM_MAX_G, when set, override both (tests).
PROJ_CPU_BASE="${PROJ_CPU_BASE:-14}"
PROJ_MEM_BASE_G="${PROJ_MEM_BASE_G:-88}"
PROJ_CPU_LOAN="${PROJ_CPU_LOAN:-22}"
PROJ_MEM_LOAN_G="${PROJ_MEM_LOAN_G:-150}"
EXPC_LOAN_UNTIL="${EXPC_LOAN_UNTIL:-2026-12-03T06:00:00Z}"

project_caps() {  # prints "<cores> <GB>": the project cap in force now
  if [[ -n "${PROJ_CPU_MAX:-}" && -n "${PROJ_MEM_MAX_G:-}" ]]; then echo "$PROJ_CPU_MAX $PROJ_MEM_MAX_G"; return; fi
  local until; until="$(date -u -d "$EXPC_LOAN_UNTIL" +%s 2>/dev/null)" || until=0  # unreadable: the base caps
  if (( $(date -u +%s) < until )); then echo "$PROJ_CPU_LOAN $PROJ_MEM_LOAN_G"; else echo "$PROJ_CPU_BASE $PROJ_MEM_BASE_G"; fi
}
BOX_CPU_MAX="${BOX_CPU_MAX:-30}"
BOX_MEM_MAX_G="${BOX_MEM_MAX_G:-200}"
EXPC_MEM_MAX="${MEM_MAX:-16G}"
EXPC_CPU_QUOTA="${CPU_QUOTA:-200%}"
if ! [[ "$EXPC_MEM_MAX" =~ ^[0-9]+G$ && "$EXPC_CPU_QUOTA" =~ ^[0-9]+%$ ]]; then
  echo "MEM_MAX must be <n>G and CPU_QUOTA <n>% (the room check adds them up)" >&2; exit 1
fi
OUR_MEM_G="${EXPC_MEM_MAX%G}"
OUR_CPU="$(awk -v q="${EXPC_CPU_QUOTA%\%}" 'BEGIN{ printf "%g", q / 100 }')"

scope_sums() {  # prints "<box cores> <box GB> <project cores> <project GB>"; returns 1 when the scopes cannot be read
  local sc="${EXPC_SYSTEMCTL:-systemctl}" cgr="${EXPC_CGROUP_ROOT:-/sys/fs/cgroup}" pr="${EXPC_PROC_ROOT:-/proc}"
  local units u k v cg q m p d procs proj known bc=0 bm=0 pc=0 pm=0 c g
  units="$("$sc" --user list-units --type=scope --state=active --no-legend --plain 2>/dev/null)" || return 1
  for u in $(awk '$1 ~ /^run-.*\.scope$/ { print $1 }' <<<"$units"); do
    cg="" q="" m=""
    while IFS='=' read -r k v; do
      case "$k" in ControlGroup) cg="$v" ;; CPUQuotaPerSecUSec) q="$v" ;; MemoryMax) m="$v" ;; esac
    done < <("$sc" --user show -p ControlGroup -p CPUQuotaPerSecUSec -p MemoryMax "$u" 2>/dev/null)
    [[ -n "$cg" ]] || continue  # exited between the list and the show
    c="$(awk -v q="$q" 'BEGIN{ if (q == "infinity" || q == "") v = 32; else if (q ~ /us$/) v = q / 1e6;
                               else if (q ~ /ms$/) v = q / 1000; else v = q + 0; printf "%.3f", v }')"
    g="$(awk -v m="$m" 'BEGIN{ if (m == "infinity" || m == "") v = 250; else v = m / 1073741824; printf "%.3f", v }')"
    proj=0 known=0
    procs="$(cat "$cgr$cg/cgroup.procs" 2>/dev/null || true)"
    while read -r p || [[ -n "${p:-}" ]]; do
      [[ "$p" =~ ^[0-9]+$ ]] || continue
      d="$(readlink "$pr/$p/cwd" 2>/dev/null)" || continue
      known=1
      if [[ "$d" == "$EXPC_PROJECT_ROOT" || "$d" == "$EXPC_PROJECT_ROOT"/* ]]; then proj=1; break; fi
    done <<<"$procs"
    (( known )) || proj=1
    read -r bc bm pc pm <<<"$(awk -v bc="$bc" -v bm="$bm" -v pc="$pc" -v pm="$pm" -v c="$c" -v g="$g" -v j="$proj" \
      'BEGIN{ printf "%g %g %g %g", bc + c, bm + g, pc + (j ? c : 0), pm + (j ? g : 0) }')"
  done
  echo "$bc $bm $pc $pm"
}

expc_room_wait() {  # returns once C's scope fits under the project and box sums; exits 4 on PAUSE
  local n=0 s bc bm pc pm msg PC_NOW PM_NOW
  while true; do
    if [[ -e "$PAUSE" ]]; then echo "$(date '+%F %T') $PAUSE exists (v2 priority); stopping" >&2; exit 4; fi
    read -r PC_NOW PM_NOW <<<"$(project_caps)"
    if s="$(scope_sums)"; then
      read -r bc bm pc pm <<<"$s"
      msg="project $pc cores / ${pm}G + ours $OUR_CPU / ${OUR_MEM_G}G (cap $PC_NOW / ${PM_NOW}G);"
      msg="$msg box $bc / ${bm}G + ours (cap $BOX_CPU_MAX / ${BOX_MEM_MAX_G}G)"
      if awk -v bc="$bc" -v bm="$bm" -v pc="$pc" -v pm="$pm" -v oc="$OUR_CPU" -v om="$OUR_MEM_G" \
           -v PC="$PC_NOW" -v PM="$PM_NOW" -v BC="$BOX_CPU_MAX" -v BM="$BOX_MEM_MAX_G" \
           'BEGIN{ e = 1e-6; exit !(pc + oc <= PC + e && pm + om <= PM + e && bc + oc <= BC + e && bm + om <= BM + e) }'; then
        echo "$(date '+%F %T') scope room: $msg; going on"
        return 0
      fi
      msg="no scope room: $msg; C waits (owner split 2026-12-01)"
    else
      msg="cannot read the user scopes (sandboxed shell?); C waits"
    fi
    (( n % 30 == 0 )) && echo "$(date '+%F %T') $msg"
    n=$(( n + 1 )); sleep "${ROOM_POLL_S:-60}"
  done
}
