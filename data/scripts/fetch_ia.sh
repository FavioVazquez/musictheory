#!/usr/bin/env bash
# fetch_ia.sh IDS_FILE DEST_DIR [PARALLEL]: download <id>_djvu.txt and <id>_meta.json for each Internet Archive id.
# Public host: run with the sandbox off. Resumable (skips finished files), retries, polite parallelism (default 6).
# Writes DEST_DIR/SHA256SUMS at the end. Ids whose OCR text is missing are listed in DEST_DIR/missing.txt.
set -uo pipefail
ids="$1"; dest="$2"; par="${3:-6}"
mkdir -p "$dest/txt" "$dest/meta"
one() {
  id="$1"; dest="$2"
  [ -s "$dest/txt/$id.txt" ] && [ -s "$dest/meta/$id.json" ] && return 0
  curl -f -sS -L --retry 4 --retry-delay 5 --max-time 120 -o "$dest/meta/$id.json" "https://archive.org/metadata/$id" || return 0
  f=$(python3 -I -c 'import json,sys
try:
  j=json.load(open(sys.argv[1])); fs=[x["name"] for x in j.get("files",[]) if x["name"].endswith("_djvu.txt")]
  print(fs[0] if fs else "")
except Exception: print("")' "$dest/meta/$id.json")
  if [ -z "$f" ]; then echo "$id" >> "$dest/missing.txt"; return 0; fi
  curl -f -sS -L -C - --retry 4 --retry-delay 5 --max-time 600 -o "$dest/txt/$id.txt.part" \
    "https://archive.org/download/$id/$(python3 -I -c 'import sys,urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$f")" \
    && mv "$dest/txt/$id.txt.part" "$dest/txt/$id.txt"
}
export -f one
xargs -a "$ids" -P "$par" -I{} bash -c 'one "$@"' _ {} "$dest"
(cd "$dest" && find txt -name '*.txt' -type f | sort | xargs sha256sum > SHA256SUMS)
echo "done: $(find "$dest/txt" -name '*.txt' | wc -l) texts, $(sort -u "$dest/missing.txt" 2>/dev/null | wc -l) missing" >&2
