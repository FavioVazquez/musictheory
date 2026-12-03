#!/usr/bin/env bash
# Build a chapter with its studio-rendered explorer samples: a draft build writes out/<chapter>/specs/explorer.json,
# the studio renders one .mp3 per key the explorer can play (studio instrument-samples, read-only use of studio/),
# then the full build copies them in. Chapters without an explorer just build.
#   STUDIO=path/to/studio COURSE_SF=path/to/MuseScore_General.sf2 bash course/scripts/chapter-assets.sh <chapter>
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
chapter="$1"
studio="${STUDIO:-$here/../studio}"
sf="${COURSE_SF:-$studio/soundfonts/MuseScore_General.sf2}"
cd "$here"
out="${COURSE_OUT:-$here/out}"   # COURSE_OUT=work/draft-out keeps drafts out of the published build
COURSE_DRAFT=1 COURSE_SF="$sf" PYTHONPATH=src uv run python -m course.build "$chapter"
if [ -f "$out/$chapter/specs/explorer.json" ]; then
  rm -rf "work/$chapter/samples-mp3"
  (cd "$studio" && UV_PROJECT_ENVIRONMENT="$here/.venv-studio-mods" uv run --frozen studio instrument-samples \
     --spec "$out/$chapter/specs/explorer.json" --soundfont "$sf" --out "$here/work/$chapter/samples-mp3")
fi
COURSE_SF="$sf" PYTHONPATH=src uv run python -m course.build "$chapter"
