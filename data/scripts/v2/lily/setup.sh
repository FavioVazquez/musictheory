#!/usr/bin/env bash
# After `uv sync` installs the lilypond wheel (2.24.3): uv's install leaves the compiled Guile .go files with
# mtimes slightly older than their .scm sources, and LilyPond then fails at startup ("Wrong number of arguments to
# #<boot-closure ...>"). Refresh the .go mtimes. Found and fixed 2026-11-24.
set -euo pipefail
root="$(cd "$(dirname "$0")/../../.." && pwd)"
lib="$root/.venv/lib/python3.12/site-packages/lilypond-binaries/lib"
find "$lib" -name '*.go' -exec touch {} +
"$root/.venv/lib/python3.12/site-packages/lilypond-binaries/bin/lilypond" --version | head -1
