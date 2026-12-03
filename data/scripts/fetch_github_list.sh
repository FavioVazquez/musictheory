#!/usr/bin/env bash
# fetch_github_list.sh LISTFILE : fetch each OWNER/REPO through scripts/fetch-github.sh (tries main, then master),
# then symlink data/raw/github/<owner>__<repo> -> third_party/<repo>@<sha12>. Logs to stdout.
set -uo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p "$root/data/raw/github"
while read -r slug || [ -n "${slug:-}" ]; do
  [ -z "$slug" ] && continue
  link="$root/data/raw/github/${slug%%/*}__${slug#*/}"
  [ -L "$link" ] && { echo "skip $slug"; continue; }
  out=""
  for ref in main master; do
    if out=$(bash "$root/scripts/fetch-github.sh" "$slug" "$ref" --country "?" --license "see data/sources.yaml" --why "data lane corpus: $slug" 2>&1); then break; fi
    out=""
  done
  if [ -z "$out" ]; then echo "FAILED $slug"; continue; fi
  dir=$(printf '%s\n' "$out" | sed -n 's/^\(unpacked\|already present\): //p' | tail -1)
  sha=$(printf '%s\n' "$out" | sed -n 's/^commit \([0-9a-f]*\).*/\1/p')
  ln -sfn "$dir" "$link"
  echo "ok $slug $sha $(du -sh "$dir" | cut -f1)"
done < "$1"
