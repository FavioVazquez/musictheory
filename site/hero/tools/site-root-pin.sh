#!/usr/bin/env bash
# Pin the assembled site's section pages for one gate run: the home page's links to listen/, explore/ and experiment/
# resolve against these copies (tools/serve.mjs <dist> <port> <site root>), never against release's export tree
# itself, which release rewrites while it works (7f43c41's link test, 2026-11-28: the export was rebuilt 05:23-05:42
# under the run, and three links answered 404 in one state). Copies each section's index.html and records where
# each came from, its mtime and sha256; fails if a page is missing or empty.
#   bash tools/site-root-pin.sh <assembled site dir> <out dir>      (prints the out dir)
set -euo pipefail
src=${1:?assembled site}; out=${2:?out dir}
[ -e "$out" ] && { echo "site-root-pin: $out exists" >&2; exit 1; }
mkdir -p "$out"
for p in index.html listen/index.html explore/index.html experiment/index.html; do
  [ -s "$src/$p" ] || { echo "site-root-pin: $src/$p missing or empty" >&2; exit 1; }
  mkdir -p "$out/$(dirname "$p")"; cp -p "$src/$p" "$out/$p"
  printf '%s\t%s\t%s\n' "$p" "$(stat -c %y "$src/$p")" "$(sha256sum "$out/$p" | cut -d' ' -f1)" >> "$out/PINNED.tsv"
done
printf 'source\t%s\npinned\t%s\n' "$src" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$out/PINNED.tsv"
echo "$out"
