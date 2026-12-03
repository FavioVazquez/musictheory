#!/usr/bin/env bash
# Q-I18N, Q-WIDTH320 and Q-MENU (tools/q-i18n.mjs) on one built dist: serves it on a free local port, then runs the
# check in a 2-core scope (QCORES) with the bus off and an empty font cache. Sandbox off.
#   bash tools/q-i18n.sh <dist> [port]
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; dist=${1:?dist}; port=${2:-8977}
export PATH="$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH"
CHROME="${CHROME:-$(for c in "$HOME/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome" "$HOME/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome"; do [ -x "$c" ] && { echo "$c"; break; }; done)}"
node "$here/tools/serve.mjs" "$dist" "$port" >/dev/null 2>&1 & srv=$!
trap 'kill $srv 2>/dev/null || true' EXIT
sleep 0.8; kill -0 "$srv" 2>/dev/null || { echo "q-i18n.sh: port $port is taken" >&2; exit 2; }
xdg="$(mktemp -d "${TMPDIR:-/tmp}/hero-xdg.XXXXXX")"
CHROME="$CHROME" bash "${SCOPED:-$here/../../model/scripts/scoped.sh}" 8G "${QCORES:-2}" env DBUS_SESSION_BUS_ADDRESS=disabled: XDG_CACHE_HOME="$xdg" CHROME="$CHROME" node "$here/tools/q-i18n.mjs" "http://127.0.0.1:$port/"
rc=$?; rm -rf "$xdg"; exit $rc
