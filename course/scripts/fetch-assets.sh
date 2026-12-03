#!/usr/bin/env bash
# Download the course's public-domain media listed in images.tsv / recordings.tsv into course/assets/raw/<host>/,
# resumable, and print "id<TAB>path<TAB>sha256" for each. Public data hosts are reachable only outside the sandbox.
#   bash course/scripts/fetch-assets.sh course/scripts/images.tsv
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
list="$1"
ua="musictheory-course/0.1 (educational course; public-domain media)"
grep -v '^#' "$list" | while IFS=$'\t' read -r id kind title creator date licence page url; do
  [ -n "$id" ] || continue
  host="$(printf '%s' "$url" | sed -E 's#^https?://([^/]+)/.*#\1#')"
  ext="$(printf '%s' "${url%%\?*}" | sed -E 's#.*\.([A-Za-z0-9]{2,4})$#\1#' | tr 'A-Z' 'a-z')"
  dir="$here/assets/raw/$host"; mkdir -p "$dir"
  out="$dir/$id.$ext"
  if [ ! -s "$out" ]; then
    curl -fsSL --max-time 180 --retry 2 --retry-max-time 60 -A "$ua" -C - -o "$out.part" "$url" && mv "$out.part" "$out" || { echo "FAIL	$id	$url" >&2; continue; }
    sleep 4
  fi
  printf '%s\t%s\t%s\n' "$id" "${out#$here/}" "$(sha256sum "$out" | cut -d' ' -f1)"
done
