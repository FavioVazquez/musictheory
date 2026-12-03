#!/usr/bin/env bash
# Resumable release chain for one build version (data lane). Run it inside a resource-limited scope (CLAUDE.md
# "Heavy jobs"):
#   systemd-run --user --scope -q -p MemoryMax=96G -p CPUQuota=1600% nice -n 10 bash scripts/release.sh v1.2 v1
# Arguments: VERSION, then the text shard version to assemble from (default: VERSION).
# PATCH_BASE=v1.1 bash scripts/release.sh v1.2   -> incremental release from build/v1.1 (no pipeline re-run).
# PATCH_BASE=v1.1 PATCH_RULES=v1.4 COMPARE_SCORES=v1.3.1 bash scripts/release.sh v1.4  -> v1.4 rules (PG-19 removed,
#   year and edition checks) on top of the incremental release.
# PATCH_BASE=v1.4.2 PATCH_RULES=v2 SCORES_V2=1 bash scripts/release.sh v2 -> build v2: v1.4.2 text and scores under
#   the v2 text rules, then the works new in v2 (mtdata.scores_v2; MIXED_POLICY picks the split rule for new works
#   clustered with v1.4.2 works).
# DROP_BASE=v1.3 bash scripts/release.sh v1.3.1   -> copy of build/v1.3 minus the records in drop_patch.DROPS.
# CALIB_DROP_BASE=v1.4 bash scripts/release.sh v1.4.1 -> copy of build/v1.4 minus drop_patch.CALIB_DROPS per experiment
#   only (main1909 and score files byte-identical; no finalize, which would rewrite calib1890 from main; no scan,
#   since a removal cannot add a violation); then manifest, verify, canary.
# FILTER_BASE=v1.3.1 bash scripts/release.sh v1.4 -> PG-19 removed, gate re-run, per-experiment year/edition checks.
# Steps run in order; each success leaves work/release/<VERSION>/<step>.done. A rerun after a crash or reboot skips
# finished steps and redoes the interrupted one from scratch. Later steps never run on a partial earlier output.
# Removing build/<VERSION> requires that no step is marked done yet (fresh start) or an explicit FRESH=1.
set -euo pipefail

VERSION="${1:?usage: release.sh VERSION [SHARDS_FROM]}"
SHARDS_FROM="${2:-$VERSION}"
WORKERS="${WORKERS:-14}"
DATA="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$DATA"
MARK="$DATA/work/release/$VERSION"
LOGS="$DATA/work/logs/release-$VERSION"
BUILD="$DATA/build/$VERSION"
mkdir -p "$MARK" "$LOGS"

if [ "${FRESH:-0}" = "1" ]; then
  rm -f "$MARK"/*.done
fi
if [ -z "$(ls -A "$MARK")" ] && [ -d "$BUILD" ]; then
  case "$VERSION" in v[0-9]*) rm -rf "${BUILD:?}" ;; *) echo "refusing to remove $BUILD" >&2; exit 2 ;; esac
fi

step() {  # step NAME COMMAND...
  local name="$1"; shift
  if [ -f "$MARK/$name.done" ]; then
    echo "skip $name (done $(cat "$MARK/$name.done"))"
    return 0
  fi
  echo "run  $name -> $LOGS/$name.log"
  "$@" > "$LOGS/$name.log" 2>&1
  date -u +%FT%TZ > "$MARK/$name.done"
}

mkdir -p work/loader
git -C .. show main:model/src/mtmodel/corpus.py > work/loader/corpus.py
git -C .. show main:model/src/mtmodel/modern_canary.py > work/loader/modern_canary.py  # v1.4 year check + alignment

verify() {
  python3 -c "import json,sys;m=json.load(open(sys.argv[1]));print(''.join(f\"{v['sha256']}  build/$VERSION/{k}\n\" for k,v in m['files'].items()),end='')" \
    "$BUILD/manifest.json" | sha256sum -c
}
if [ -n "${CALIB_DROP_BASE:-}" ]; then
  step patch    uv run python -I -m mtdata.drop_patch --base "$CALIB_DROP_BASE" --new "$VERSION" --calib-only
  step manifest uv run python -m mtdata.manifest --version "$VERSION"
  step verify   verify
  step canary   uv run python -I scripts/canary_check.py --version "$VERSION" --workers "$WORKERS"
  echo "release $VERSION complete"
  exit 0
fi
if [ -n "${FILTER_BASE:-}" ]; then  # filter patch of a released build (mtdata.filter_patch: v1.4 rules)
  step patch  uv run python -I -m mtdata.filter_patch --base "$FILTER_BASE" --new "$VERSION" --workers "$WORKERS"
elif [ -n "${DROP_BASE:-}" ]; then  # record-drop patch of a released build (mtdata.drop_patch, DROPS table)
  step patch  uv run python -I -m mtdata.drop_patch --base "$DROP_BASE" --new "$VERSION"
elif [ -n "${PATCH_BASE:-}" ]; then  # incremental release derived from an audited build (mtdata.patch_release)
  step patch  uv run python -I -m mtdata.patch_release --base "$PATCH_BASE" --new "$VERSION" --workers "$WORKERS" \
    --rules "${PATCH_RULES:-v1.3}" ${COMPARE_SCORES:+--compare-scores "$COMPARE_SCORES"}
else
  step scores uv run python -m mtdata.build_scores --version "$VERSION" --workers "$WORKERS"
  step text   uv run python -m mtdata.build_text --version "$VERSION" --shards-from "$SHARDS_FROM" --assemble
fi
if [ -n "${SCORES_V2:-}" ]; then  # v2: add the works new in v2 to the patched v1.4.2 scores (mtdata.scores_v2)
  # v1.4.1/v1.4.2 dropped records from calib1890 files only; finalize rebuilds calib1890 from main, so carry them
  step calib_carry uv run python -I -m mtdata.carry_calib_drops --version "$VERSION"
  step scores_v2 uv run python -I -m mtdata.scores_v2 --version "$VERSION" --workers "$WORKERS" \
    ${MIXED_POLICY:+--mixed-policy "$MIXED_POLICY"} ${SCORES_V2_BASE:+--base-dir "$SCORES_V2_BASE"}
  # rerunning scores_v2 on a finished build: set SCORES_V2_BASE=build/v1.4.2, since build/$VERSION already holds new works
fi
step finalize uv run python -m mtdata.finalize --version "$VERSION" --loader work/loader/corpus.py
step manifest uv run python -m mtdata.manifest --version "$VERSION"
step verify   verify
step scan     uv run python -I -m mtdata.audit_scan --version "$VERSION" --workers "$WORKERS"
step canary   uv run python -I scripts/canary_check.py --version "$VERSION" --workers "$WORKERS"  # model lane's canary
echo "release $VERSION complete"
