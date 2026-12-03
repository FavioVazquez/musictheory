#!/usr/bin/env bash
# The margin budget of every built chapter (check-layout.mjs): serves the build on a local port inside this one command
# and fails when any scene's margin ends more than 48 px below its text.
#   bash course/scripts/check-layout.sh                 # course/out, or $COURSE_OUT
#   COURSE_OUT=course/work/draft bash course/scripts/check-layout.sh
# Needs node 22 and the studio's headless browser: playwright-core under studio/tools/node_modules and a chromium
# headless shell under studio/.browsers, in this checkout, the main checkout or a sibling worktree (or set
# PLAYWRIGHT_CORE and STUDIO_CHROME).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${COURSE_OUT:-$here/out}"
port="${PORT:-8941}"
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
for d in "$out"/*/; do
  [ -f "$d/index.html" ] && [ -f "$d/data.js" ] && chapters+=("$(basename "$d")")
done
[ ${#chapters[@]} -gt 0 ] || { echo "no built chapters in $out"; exit 2; }
python3 -I -m http.server "$port" --bind 127.0.0.1 -d "$out" >/dev/null 2>&1 &
srv=$!
trap 'kill "$srv" 2>/dev/null || true; rm -rf "$qa_xdg"' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.1; done
node "$here/scripts/check-layout.mjs" "http://127.0.0.1:$port" "${chapters[@]}"
