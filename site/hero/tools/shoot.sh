#!/usr/bin/env bash
# Serve dist/ on 127.0.0.1 (SHOOT_PORT, default 8961) and run the capture plan. Needs the sandbox off (Chromium).
#   bash tools/shoot.sh <out dir> [plan.json]
# SHOOT_PAGE: the page the plan runs on, index.html (English) or es/index.html (Spanish; the language axis, 2026-11-28)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
out="$1"; plan="${2:-$here/tools/shots.json}"
export PATH="$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH"
# its own port (8942 is used by another lane's server, which served the working dist/ to gate captures on 2026-11-25);
# if the port is taken the capture stops instead of photographing someone else's build
port="${SHOOT_PORT:-8961}"
node "$here/tools/serve.mjs" "${SHOOT_DIST:-$here/dist}" "$port" >/dev/null 2>&1 &
srv=$!
# Chromium's bundled fontconfig reads stale cache files in ~/.cache/fontconfig (newly installed fonts then do not draw;
# director, 2026-11-26): every browser check gets an empty cache folder of its own under $TMPDIR, removed on exit
xdg="$(mktemp -d "${TMPDIR:-/tmp}/hero-xdg.XXXXXX")"
trap 'kill $srv 2>/dev/null || true; rm -rf "$xdg"' EXIT
sleep 0.8
kill -0 "$srv" 2>/dev/null || { echo "shoot.sh: port $port is taken; set SHOOT_PORT" >&2; exit 1; }
# standing rule (director, 2026-11-24): headless Chromium runs inside a systemd scope, at most 4 cores and 8 GB, one
# capture at a time
CHROME="${CHROME:-$(for c in "$HOME/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome" "$HOME/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome"; do [ -x "$c" ] && { echo "$c"; break; }; done)}" bash "${SCOPED:-$here/../../model/scripts/scoped.sh}" 8G 4 env DBUS_SESSION_BUS_ADDRESS=disabled: XDG_CACHE_HOME="$xdg" node "$here/tools/shoot.mjs" "http://127.0.0.1:$port/${SHOOT_PAGE:-index.html}" "$out" "$plan"
