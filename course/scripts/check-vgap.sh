#!/usr/bin/env bash
# Q-VGAP (owner bug 2026-11-28) on one site root (ROOT/listen, ROOT/es/listen): serves ROOT on 127.0.0.1:PORT.
#   bash course/scripts/check-vgap.sh ROOT PREFIX [PORT]      PREFIX: /listen or /es/listen; exit 1 on an empty stretch
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
root="${1:?ROOT}"; prefix="${2:?PREFIX}"; port="${3:-8950}"
main="$(cd "$(git -C "$here" rev-parse --git-common-dir)/.." && pwd)"
for c in "$main" "$main"/.claude/worktrees/*; do
  [ -z "${PLAYWRIGHT_CORE:-}" ] && [ -f "$c/studio/tools/node_modules/playwright-core/index.mjs" ] && PLAYWRIGHT_CORE="$c/studio/tools/node_modules/playwright-core/index.mjs"
  if [ -z "${STUDIO_CHROME:-}" ]; then for x in "$c"/studio/.browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell; do [ -x "$x" ] && STUDIO_CHROME="$x" && break; done; fi
done
: "${PLAYWRIGHT_CORE:?playwright-core not found}"; : "${STUDIO_CHROME:?no chromium headless shell}"
xdg="$(mktemp -d "${TMPDIR:-/tmp}/vg-xdg.XXXXXX")"
export PLAYWRIGHT_CORE STUDIO_CHROME XDG_CACHE_HOME="$xdg" DBUS_SESSION_BUS_ADDRESS=disabled:
command -v node >/dev/null || PATH="$HOME/.local/share/fnm/aliases/default/bin:$PATH"
slugs=$(for d in "$root$prefix"/*/; do [ -f "$d/index.html" ] && { [ -f "$d/data.js" ] || [ "$(basename "$d")" = reading ]; } && basename "$d"; done | grep -v '^zz-' | paste -sd, -)   # chapters, lessons and the reading landing
[ -n "${VG_ONLY:-}" ] && slugs=$(tr , '\n' <<< "$slugs" | grep -E "$VG_ONLY" | paste -sd, -)   # VG_ONLY=<regex>: only those pages (a quick fail-first run)
python3 -I -m http.server "$port" --bind 127.0.0.1 -d "$root" >/dev/null 2>&1 & srv=$!
trap 'kill "$srv" 2>/dev/null; rm -rf "$xdg"' EXIT
sleep 1
node "$here/scripts/check-vgap.mjs" "http://127.0.0.1:$port" "$prefix" "$slugs"
