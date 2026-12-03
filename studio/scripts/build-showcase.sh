#!/usr/bin/env bash
# build-showcase.sh: fetch inputs (cached, sha256-pinned) and build the showcase into studio/out/showcase/.
# The first run downloads SoundFonts and scores from public hosts (needs network: sandbox off); later runs reuse
# the cached files and need no network. Usage: bash studio/scripts/build-showcase.sh [--out DIR]
set -euo pipefail

here="$(cd "$(dirname "$0")/.." && pwd)"
out="$here/out/showcase"
if [ "${1:-}" = "--out" ]; then out="$2"; fi
export UV_CACHE_DIR="${UV_CACHE_DIR:-${TMPDIR:-/tmp}/uv-cache}"

cd "$here"
bash scripts/fetch-soundfont.sh --all
bash scripts/fetch-sources.sh
uv sync --quiet
uv run studio gallery showcase/showcase.jsonl --site showcase/site.json --out "$out/index.html"
echo "showcase: $out/index.html (serve the project root and open /studio/out/showcase/index.html)"
