#!/usr/bin/env bash
# Render an open score with the studio's renderer (read-only use of studio/): engraving (Verovio SVG), General MIDI
# audio (FluidSynth, MuseScore_General.sf2) and note timing (notes.json), into course/work/<chapter>/<id>/index/.
# Inputs the studio reads: MusicXML, MEI, **kern, ABC, MIDI and plain Mutopia LilyPond (.ly).
#   STUDIO=path/to/studio COURSE_SF=path/to/MuseScore_General.sf2 bash course/scripts/render-score.sh SCORE CHAPTER ID [--tempo-bpm N] [--measures 1-16] [--instrument NAME] [--reverb room]
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
score="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; chapter="$2"; id="$3"; shift 3
studio="${STUDIO:-$here/../studio}"
sf="${COURSE_SF:-$studio/soundfonts/MuseScore_General.sf2}"
outdir="$here/work/$chapter/$id"
mkdir -p "$outdir" "$here/work/.studio-cache"
cd "$studio"
UV_PROJECT_ENVIRONMENT="$here/.venv-studio" OMP_NUM_THREADS=1 nice -n 10 uv run --frozen python -c "
import sys; from pathlib import Path
import studio.page as P; P.CACHE = Path(sys.argv[1])
from studio.cli import main
sys.exit(main(['render', sys.argv[2], '--assets', '--soundfont', sys.argv[3], '--reverb', 'dry', '--jobs', '1', '--id', sys.argv[4],
               '--out', sys.argv[5]] + sys.argv[6:]))" "$here/work/.studio-cache" "$score" "$sf" "$id" "$outdir/index.html" "$@"
ls "$outdir/index"
