#!/usr/bin/env bash
# fetch-github.sh OWNER/REPO REF [--country CC --license LIC --why "reason"]
# Downloads a GitHub repo snapshot (https://github.com/OWNER/REPO/archive/...zip), unpacks it to third_party/<repo>@<sha12>/, and appends a row to
# docs/provenance.md (owner, repo, ref, full commit sha, sha256 of the archive, country, license, why).
# REF = branch (main/master), tag (v1.2.3) or full commit sha. Pin a commit sha for anything we build on.
set -euo pipefail

usage() { echo "usage: $0 OWNER/REPO REF [--country CC] [--license LIC] [--why TEXT]" >&2; exit 2; }
[ "$#" -ge 2 ] || usage
slug="$1"; ref="$2"; shift 2
country="?"; license="?"; why=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --country) country="$2"; shift 2 ;;
    --license) license="$2"; shift 2 ;;
    --why) why="$2"; shift 2 ;;
    *) usage ;;
  esac
done
case "$slug" in */*) ;; *) usage ;; esac
repo="${slug#*/}"

root="$(cd "$(dirname "$0")/.." && pwd)"
art="https://github.com"
if printf '%s' "$ref" | grep -Eq '^[0-9a-f]{40}$'; then
  path="$slug/archive/$ref.zip"
elif printf '%s' "$ref" | grep -Eq '^v?[0-9]'; then
  path="$slug/archive/refs/tags/$ref.zip"
else
  path="$slug/archive/refs/heads/$ref.zip"
fi

tmp="$(mktemp -d "${TMPDIR:-/tmp}/fetchgh.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
code=$(curl -sS -L --max-time 600 -o "$tmp/a.zip" -w '%{http_code}' "$art/$path" || true)
if [ "$code" != "200" ]; then
  echo "fetch failed: HTTP $code for $path" >&2
  echo "hints: check the default branch name (main vs master) or tag spelling; a renamed or private repo 404s." >&2
  echo "Fallback: git clone the repo and record the commit by hand." >&2
  exit 1
fi
sha=$(unzip -z "$tmp/a.zip" 2>/dev/null | tail -1 | tr -d '[:space:]')
printf '%s' "$sha" | grep -Eq '^[0-9a-f]{40}$' || { echo "could not read commit sha from archive comment" >&2; exit 1; }
sum=$(sha256sum "$tmp/a.zip" | cut -d' ' -f1)

dest="$root/third_party/$repo@${sha:0:12}"
if [ -d "$dest" ]; then
  echo "already present: $dest"
else
  mkdir -p "$tmp/x" "$root/third_party"
  unzip -q "$tmp/a.zip" -d "$tmp/x"
  inner=$(find "$tmp/x" -mindepth 1 -maxdepth 1 -type d | head -1)
  mv "$inner" "$dest"
  echo "unpacked: $dest"
fi

# A tracked per-file sha256 list of the unpacked tree (third_party/ is git-ignored and the archive is deleted, so
# this list is what later checks compare against). Written once; never overwritten.
list="$root/docs/provenance/$repo@${sha:0:12}.sha256"
if [ ! -f "$list" ]; then
  mkdir -p "$root/docs/provenance"
  (cd "$dest" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$list"
  echo "file list: $list ($(wc -l < "$list") files)"
fi

prov="$root/docs/provenance.md"
if [ ! -f "$prov" ]; then
  mkdir -p "$root/docs"
  cat > "$prov" <<'HDR'
# Third-party code provenance

Every external repository we use, pinned by commit. Model architecture and training code must come from US or
European projects (CLAUDE.md, docs/INTENT.md). Rows are appended by scripts/fetch-github.sh; fill in country and
license when the script shows "?".

| Date | Repo | Ref | Commit | Archive sha256 | Country | License | Why |
|---|---|---|---|---|---|---|---|
HDR
fi
if ! grep -q "$sha" "$prov"; then
  printf '| %s | %s | %s | %s | %s | %s | %s | %s |\n' "$(date +%F)" "$slug" "$ref" "$sha" "${sum:0:16}" \
    "$country" "$license" "$why" >> "$prov"
fi
echo "commit $sha  ref $ref  sha256 ${sum:0:16}"
