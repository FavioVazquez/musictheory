# Sourced by run.sh and run-states.sh. Each stage runs in its own scope (HERO_CORES cores, default 3: all lanes share a
# 24-core cap) under a hard timeout, with a heartbeat on stdout every 5 min (director, 2026-11-25: a quiet log after the
# build could not be told from a hang). DBUS_SESSION_BUS_ADDRESS=disabled: keeps Chromium in the scope (design, 2026-11-26:
# with the session bus its main process moves itself into an app-org.chromium scope that has no quota).
# XDG_CACHE_HOME is an empty folder per stage under $TMPDIR, removed after it: Chromium's bundled fontconfig reads stale
# cache files in ~/.cache/fontconfig, so newly installed fonts did not draw (director, 2026-11-26)
#   stage NAME DIR SECONDS LOG CMD...     DIR is watched for new files; CMD's output goes to LOG; returns CMD's status
C="${HERO_CORES:-3}"
beat() { while sleep 300; do echo "heartbeat $(date -u +%TZ) $1: $(find "$2" -type f -mmin -5 2>/dev/null | wc -l) files written in the last 5 min, $(find "$2" -type f 2>/dev/null | wc -l) in all"; done; }
stage() {
  local name=$1 dir=$2 secs=$3 log=$4 rc=0 hb xdg; shift 4; mkdir -p "$dir"; xdg="$(mktemp -d "${TMPDIR:-/tmp}/hero-xdg.XXXXXX")"
  beat "$name" "$dir" & hb=$!
  bash "$S" 8G "$C" env DBUS_SESSION_BUS_ADDRESS=disabled: XDG_CACHE_HOME="$xdg" timeout -k 30 "$secs" "$@" > "$log" 2>&1 || rc=$?
  pkill -P "$hb" 2>/dev/null || true; kill "$hb" 2>/dev/null || true; wait "$hb" 2>/dev/null || true   # the loop and its sleep
  rm -rf "$xdg"
  [ "$rc" = 124 ] && echo "$name: TIMED OUT after $secs s" >> "$log"
  return "$rc"
}
