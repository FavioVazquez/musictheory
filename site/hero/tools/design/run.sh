#!/usr/bin/env bash
# Runs the design lane's own hero checks, copied verbatim (tools/design/hero-tap-check.mjs from design 47bd5a1,
# tools/design/probe-drift.mjs from design out/_audit/qa-home-8f6c4bb), on a build of this hero. Needs the sandbox
# off (Chromium), each check in its own scope (tools/design/stage.sh: 3 cores, 8 GB, a timeout, a heartbeat).
#   bash tools/design/run.sh <dist dir> <out dir>
# probe-drift.mjs has its URL fixed at http://127.0.0.1:8963/index.html, so the build is served there; the run stops
# if that port is taken rather than probe someone else's build.
set -euo pipefail
here="$(cd "$(dirname "$0")/../.." && pwd)"; dist="$1"; out="$2"; mkdir -p "$out"
export PATH="$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH"
export CHROME_PATH="${CHROME:-$HOME/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome}"
[ -x "$CHROME_PATH" ] || CHROME_PATH="$HOME/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome"
# DESIGN_PORT (default 8963, the port design's plan and probe name): when 8963 is held by another lane's server (the
# design lane's own gate server, 2026-11-26), the run serves on DESIGN_PORT and uses per-run copies of
# plan-home.json and probe-drift.mjs that differ from the verbatim ones only in that port; the copies sit under .work/ (so node
# finds puppeteer-core) and are removed on exit
port="${DESIGN_PORT:-8963}"; plan="$here/tools/design/plan-home.json"; probe="$here/tools/design/probe-drift.mjs"
cp=""; if [ "$port" != 8963 ]; then cp="$(mktemp -d "$here/.work/dport.XXXXXX")"
  sed "s/127\.0\.0\.1:8963/127.0.0.1:$port/g" "$plan" > "$cp/plan-home.json"; plan="$cp/plan-home.json"
  sed "s/127\.0\.0\.1:8963/127.0.0.1:$port/g" "$probe" > "$cp/probe-drift.mjs"; probe="$cp/probe-drift.mjs"
  [ "$(grep -c "127.0.0.1:$port" "$plan")" = 1 ] || { echo "design/run.sh: the plan copy did not take port $port" >&2; rm -rf "$cp"; exit 1; }; fi
# SITE_ROOT (the assembled site, release's export site/ folder): the hero's links to listen/, explore/ and experiment/
# resolve there, as on the site (tools/serve.mjs); unset, those links answer 404 and qa-interact calls them DEAD
[ -n "${SITE_ROOT:-}" ] && { [ -f "$SITE_ROOT/index.html" ] || { echo "$(basename "$0"): SITE_ROOT has no index.html" >&2; exit 1; }; }
node "$here/tools/serve.mjs" "$dist" "$port" "${SITE_ROOT:-}" >/dev/null 2>&1 &
srv=$!; trap 'kill $srv 2>/dev/null || true; [ -n "$cp" ] && rm -rf "$cp"' EXIT; sleep 0.8
kill -0 "$srv" 2>/dev/null || { echo "design/run.sh: port $port is taken; set DESIGN_PORT" >&2; exit 1; }
S="${SCOPED:-$here/../../model/scripts/scoped.sh}"
. "$here/tools/design/stage.sh"
rc=0; stage taps "$out" 600 "$out/taps.log" node "$here/tools/design/hero-tap-check.mjs" "http://127.0.0.1:$port/index.html" "$out/taps.json" || rc=$?; [ "$rc" = 0 ] || echo "tap check exit $rc" >> "$out/taps.log"
rc=0; stage probe "$out" 600 "$out/drift.log" node "$probe" "$out/drift.png" || rc=$?; [ "$rc" = 0 ] || echo "probe exit $rc" >> "$out/drift.log"
python3 -I - "$out/taps.json" <<'PY'
import json, re, sys
for r in json.load(open(sys.argv[1])):
    s = r['steps']; num = lambda t: re.findall(r'\d+', t or '')   # the counter in either language ('Sample 1 of 10', 'Muestra 1 de 10'): its numbers
    ok = num(r['opened']['label']) == ['1', '10'] and [num(x['label']) for x in s] == [['2', '10'], ['3', '10'], ['4', '10']]
    print(f"{r['w']:>4} {r['hash']:9s} tap on button: {r['tapPoint']['onButton']}; opened: {r['opened']['label']}; after Next x2, drift, Next: {[x['label'] for x in s]}; Next on top after drift: {s[2]['nextOnTop']}  {'ok' if ok else 'FAIL'}")
PY
