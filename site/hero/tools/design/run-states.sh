#!/usr/bin/env bash
# The design lane's qa-states.mjs (verbatim, tools/design/) with its hero plan (tools/design/plan-home.json, url on
# 8963), on a build of this hero. Sandbox off, each script in its own scope (tools/design/stage.sh: 3 cores, a timeout,
# a heartbeat).
#   bash tools/design/run-states.sh <dist dir> <out dir>
set -euo pipefail
here="$(cd "$(dirname "$0")/../.." && pwd)"; dist="$1"; out="$2"; mkdir -p "$out"
export PATH="$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH"
export CHROME_PATH="${CHROME:-$HOME/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome}"
[ -x "$CHROME_PATH" ] || CHROME_PATH="$HOME/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome"
# DESIGN_PORT (default 8963, the port design's plan and probe name): when 8963 is held by another lane's server (the
# design lane's own gate server, 2026-11-26), the run serves on DESIGN_PORT and uses per-run copies of
# plan-home.json that differ from the verbatim ones only in that port; the copies sit under .work/ (so node
# finds puppeteer-core) and are removed on exit
port="${DESIGN_PORT:-8963}"; plan="$here/tools/design/plan-home.json"
cp=""; if [ "$port" != 8963 ]; then cp="$(mktemp -d "$here/.work/dport.XXXXXX")"
  sed "s/127\.0\.0\.1:8963/127.0.0.1:$port/g" "$plan" > "$cp/plan-home.json"; plan="$cp/plan-home.json"
  [ "$(grep -c "127.0.0.1:$port" "$plan")" = 1 ] || { echo "run-states.sh: the plan copy did not take port $port" >&2; rm -rf "$cp"; exit 1; }; fi
# SITE_ROOT (the assembled site, release's export site/ folder): the hero's links to listen/, explore/ and experiment/
# resolve there, as on the site (tools/serve.mjs); unset, those links answer 404 and qa-interact calls them DEAD
[ -n "${SITE_ROOT:-}" ] && { [ -f "$SITE_ROOT/index.html" ] || { echo "$(basename "$0"): SITE_ROOT has no index.html" >&2; exit 1; }; }
node "$here/tools/serve.mjs" "$dist" "$port" "${SITE_ROOT:-}" >/dev/null 2>&1 &
srv=$!; trap 'kill $srv 2>/dev/null || true; [ -n "$cp" ] && rm -rf "$cp"' EXIT; sleep 0.8
kill -0 "$srv" 2>/dev/null || { echo "run-states.sh: port $port is taken; set DESIGN_PORT" >&2; exit 1; }
S="${SCOPED:-$here/../../model/scripts/scoped.sh}"
. "$here/tools/design/stage.sh"
rc=0; stage states "$out/states" 2700 "$out/states.log" node "$here/tools/design/qa-states.mjs" "$plan" "$out/states" || rc=$?; echo "states rc=$rc $(tail -1 "$out/states.log")"
rc=0; stage interact "$out/interact" 7200 "$out/interact.log" node "$here/tools/design/qa-interact.mjs" "$plan" "$out/interact" || rc=$?; echo "interact rc=$rc $(tail -1 "$out/interact.log")"
python3 -I -c "import json,sys,collections; r=json.load(open(sys.argv[1])); d=[x for x in r if x['status']=='DEAD']; c=collections.Counter(x.get('link') or x['name'] for x in d); print(f'interact: {len(d)} DEAD of {len(r)} (site root: {sys.argv[2] or \"none\"})'); [print(f'  {n} x {k}') for k, n in c.most_common()]" "$out/interact/qa-interact.json" "${SITE_ROOT:-}" || true
