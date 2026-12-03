#!/usr/bin/env bash
# Chapter 1's rendered tracks: copy the downloaded Mutopia sources, make the edits the studio renderer needs (labels
# that pick the General MIDI sound; two melisma marks the parser counts syllables by; no pitch or rhythm changed), and
# render them. See content/new-music-1600/MEASURE.md.
#   STUDIO=path/to/studio bash course/scripts/prep/new-music-1600.sh
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
raw="$here/assets/raw/www.mutopiaproject.org"; src="$here/work/new-music-1600/src"
mkdir -p "$src"
sed -e 's/instrumentName="Basso"/instrumentName="Basso continuo"/' \
    -e 's/e16\[ f\]/e16[\\melisma f\\melismaEnd]/' -e 's/a16\[ h\]/a16[\\melisma h\\melismaEnd]/' \
    "$raw/score-sances-nonsia.ly" > "$src/sances-nonsia.ly"
sed -e 's/instrumentName = "Basso continuo"/instrumentName = "Basso continuo (organo)"/' \
    "$raw/score-monteverdi-etresurrexit.ly" > "$src/monteverdi-etresurrexit.ly"
bash "$here/scripts/render-score.sh" "$src/sances-nonsia.ly" new-music-1600 sances-nonsia --reverb room --tempo-bpm 96
bash "$here/scripts/render-score.sh" "$src/monteverdi-etresurrexit.ly" new-music-1600 et-resurrexit --reverb room --tempo-bpm 240
