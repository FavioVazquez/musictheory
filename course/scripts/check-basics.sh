#!/usr/bin/env bash
# Q-PLATESND and Q-BASICS (check-basics.mjs) on one site root (ROOT/listen, ROOT/es/listen): serves ROOT on
# 127.0.0.1:PORT; PREFIXES overrides the two.      bash course/scripts/check-basics.sh ROOT [PORT]      exit 1 on a finding
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
root="${1:?ROOT}"; port="${2:-8976}"
main="$(cd "$(git -C "$here" rev-parse --git-common-dir)/.." && pwd)"
for c in "$main" "$main"/.claude/worktrees/*; do
  [ -z "${PLAYWRIGHT_CORE:-}" ] && [ -f "$c/studio/tools/node_modules/playwright-core/index.mjs" ] && PLAYWRIGHT_CORE="$c/studio/tools/node_modules/playwright-core/index.mjs"
  if [ -z "${STUDIO_CHROME:-}" ]; then for x in "$c"/studio/.browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell; do [ -x "$x" ] && STUDIO_CHROME="$x" && break; done; fi
done
: "${PLAYWRIGHT_CORE:?playwright-core not found}"; : "${STUDIO_CHROME:?no chromium headless shell}"
xdg="$(mktemp -d "${TMPDIR:-/tmp}/bs-xdg.XXXXXX")"
export PLAYWRIGHT_CORE STUDIO_CHROME XDG_CACHE_HOME="$xdg" DBUS_SESSION_BUS_ADDRESS=disabled:
command -v node >/dev/null || PATH="$HOME/.local/share/fnm/aliases/default/bin:$PATH"
python3 -I -m http.server "$port" --bind 127.0.0.1 -d "$root" >/dev/null 2>&1 & srv=$!
trap 'kill "$srv" 2>/dev/null; rm -rf "$xdg"' EXIT
sleep 1
kill -0 "$srv" 2>/dev/null || { echo "port $port is busy: another server answers there, not this tree (pass a free PORT)" >&2; exit 2; }   # a foreign server on the port made a run read the wrong site (2026-11-29)
read -r -a pre <<< "${PREFIXES:-/listen /es/listen}"
node "$here/scripts/check-basics.mjs" "http://127.0.0.1:$port" "${pre[@]}"
