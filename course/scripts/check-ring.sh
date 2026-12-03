#!/usr/bin/env bash
# Q-RING (check-ring.mjs) on one site root: every Reading music page (reading*/index.html) under ROOT/listen and
# ROOT/es/listen (PREFIXES overrides the two), at 390 and 1440, light and dark.
#   bash course/scripts/check-ring.sh ROOT [PORT]      exit 1 on a finding, 2 if the port is taken
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
root="${1:?ROOT}"; port="${2:-8974}"
main="$(cd "$(git -C "$here" rev-parse --git-common-dir)/.." && pwd)"
for c in "$main" "$main"/.claude/worktrees/*; do
  [ -z "${PLAYWRIGHT_CORE:-}" ] && [ -f "$c/studio/tools/node_modules/playwright-core/index.mjs" ] && PLAYWRIGHT_CORE="$c/studio/tools/node_modules/playwright-core/index.mjs"
  if [ -z "${STUDIO_CHROME:-}" ]; then for x in "$c"/studio/.browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell; do [ -x "$x" ] && STUDIO_CHROME="$x" && break; done; fi
done
: "${PLAYWRIGHT_CORE:?playwright-core not found}"; : "${STUDIO_CHROME:?no chromium headless shell}"
xdg="$(mktemp -d "${TMPDIR:-/tmp}/rg-xdg.XXXXXX")"
export PLAYWRIGHT_CORE STUDIO_CHROME XDG_CACHE_HOME="$xdg" DBUS_SESSION_BUS_ADDRESS=disabled:
command -v node >/dev/null || PATH="$HOME/.local/share/fnm/aliases/default/bin:$PATH"
paths=()
for pre in ${PREFIXES:-/listen /es/listen}; do
  while IFS= read -r f; do
    rel="${f#"$root"}"; rel="${rel%index.html}"
    case "$rel" in */zz-*) continue ;; */reading*) ;; *) continue ;; esac
    paths+=("$rel")
  done < <(find -L "$root$pre" -maxdepth 3 -name index.html | sort)
done
[ ${#paths[@]} -gt 0 ] || { echo "Q-RING: no Reading music pages under $root" >&2; exit 1; }
python3 -I -m http.server "$port" --bind 127.0.0.1 -d "$root" >/dev/null 2>&1 & srv=$!
trap 'kill "$srv" 2>/dev/null; rm -rf "$xdg"' EXIT
sleep 1
kill -0 "$srv" 2>/dev/null || { echo "port $port is busy: another server answers there, not this tree (pass a free PORT)" >&2; exit 2; }
node "$here/scripts/check-ring.mjs" "http://127.0.0.1:$port" "${paths[@]}"
