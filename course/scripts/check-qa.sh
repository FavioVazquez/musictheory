#!/usr/bin/env bash
# The QA self-checks of every built chapter (check-qa.mjs, one check per class design's QA gate found on b93f30b):
# serves the build on a local port inside this one command and fails when any check fails.
#   bash course/scripts/check-qa.sh                 # course/out, or $COURSE_OUT; CHAPTERS=a,b to limit; RANGE=1 for a
#                                                   # server that answers byte ranges
# Needs node 22 and the studio's headless browser: playwright-core under studio/tools/node_modules and a chromium
# headless shell under studio/.browsers, in this checkout, the main checkout or a sibling worktree (or set
# PLAYWRIGHT_CORE and STUDIO_CHROME).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${COURSE_OUT:-$here/out}"
port="${PORT:-8942}"
repo="$(cd "$here/.." && pwd)"
main="$(cd "$(git -C "$here" rev-parse --git-common-dir)/.." && pwd)"
cands=("$repo" "$main" "$main"/.claude/worktrees/*)
if [ -z "${PLAYWRIGHT_CORE:-}" ]; then
  for c in "${cands[@]}"; do
    if [ -f "$c/studio/tools/node_modules/playwright-core/index.mjs" ]; then PLAYWRIGHT_CORE="$c/studio/tools/node_modules/playwright-core/index.mjs"; break; fi
  done
fi
if [ -z "${STUDIO_CHROME:-}" ]; then
  for c in "${cands[@]}"; do
    for x in "$c"/studio/.browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell; do
      if [ -x "$x" ]; then STUDIO_CHROME="$x"; break 2; fi
    done
  done
fi
: "${PLAYWRIGHT_CORE:?playwright-core not found (set PLAYWRIGHT_CORE)}"
: "${STUDIO_CHROME:?no chromium headless shell found (set STUDIO_CHROME)}"
export PLAYWRIGHT_CORE STUDIO_CHROME
# headless Chrome: a fresh font cache (a stale ~/.cache/fontconfig hides fonts installed later, e.g. Noto Sans CJK KR;
# design 2026-11-26) and no session bus (Chromium would move itself out of the job's systemd scope)
qa_xdg="$(mktemp -d "${TMPDIR:-/tmp}/qa-xdg.XXXXXX")"
export XDG_CACHE_HOME="$qa_xdg" DBUS_SESSION_BUS_ADDRESS=disabled:
command -v node >/dev/null || PATH="$HOME/.local/share/fnm/aliases/default/bin:$PATH"
chapters=()
for d in "$out${BASE_PATH:-}"/*/; do
  [ -f "$d/index.html" ] && [ -f "$d/data.js" ] && chapters+=("$(basename "$d")")
done
[ ${#chapters[@]} -gt 0 ] || { echo "no built chapters in $out"; exit 2; }
# RANGE=1 serves with byte ranges (as a real host does; python's http.server ignores Range): run the checks both ways
if [ "${RANGE:-0}" = 1 ]; then python3 -I "$here/scripts/serve-range.py" "$port" "$out" >/dev/null 2>&1 &
else python3 -I -m http.server "$port" --bind 127.0.0.1 -d "$out" >/dev/null 2>&1 &
fi
srv=$!
trap 'kill "$srv" 2>/dev/null || true; rm -rf "$qa_xdg"' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.1; done
if [ -n "${CHAPTERS:-}" ]; then IFS=, read -r -a chapters <<< "$CHAPTERS"; fi
# BASE_PATH: the tree inside COURSE_OUT (a site root with listen/ and es/listen/: BASE_PATH=/es/listen checks the Spanish
# tree in the export's layout, its media reached in the English tree by ../../../listen/)
node "$here/scripts/check-qa.mjs" "http://127.0.0.1:$port${BASE_PATH:-}" "${chapters[@]}"
