#!/usr/bin/env bash
# Copy the self-hosted font files (Fontsource packages, OFL-1.1) from design/node_modules into design/fonts/,
# one folder per family with its licence, and write design/fonts/LICENSES.md.
# Run from design/ after `npm ci`.
set -euo pipefail
cd "$(dirname "$0")/.."
NM=node_modules
OUT=fonts
mkdir -p "$OUT"

copy() { # package family-dir file-glob...
  local pkg=$1 dir=$2; shift 2
  mkdir -p "$OUT/$dir"
  for g in "$@"; do
    # shellcheck disable=SC2086
    cp $NM/$pkg/files/$g "$OUT/$dir/"
  done
  cp "$NM/$pkg/LICENSE" "$OUT/$dir/OFL.txt"
  python3 -I - "$NM/$pkg/package.json" "$NM/$pkg/metadata.json" "$dir" >> "$OUT/.rows" <<'PY'
import json, re, sys
p = json.load(open(sys.argv[1])); m = json.load(open(sys.argv[2]))
print(f"| {m['family']} | `{sys.argv[3]}/` | {p['name']}@{p['version']} | {m['license']['type']} | {re.split(r'\s+\S+\.ttf:', m['license']['attribution'])[0]} |")
PY
}

rm -f "$OUT/.rows"
copy @fontsource-variable/libre-bodoni   libre-bodoni   'libre-bodoni-latin-wght-normal.woff2' 'libre-bodoni-latin-ext-wght-normal.woff2'
copy @fontsource-variable/newsreader     newsreader     'newsreader-latin-opsz-normal.woff2' 'newsreader-latin-ext-opsz-normal.woff2'
copy @fontsource/ibm-plex-mono           ibm-plex-mono  'ibm-plex-mono-latin-400-normal.woff2'
copy @fontsource-variable/onest          onest          'onest-latin-wght-normal.woff2' 'onest-latin-ext-wght-normal.woff2'
copy @fontsource-variable/azeret-mono    azeret-mono    'azeret-mono-latin-wght-normal.woff2'
copy @fontsource-variable/alegreya       alegreya       'alegreya-latin-wght-normal.woff2' 'alegreya-latin-ext-wght-normal.woff2'
copy @fontsource/alegreya-sans           alegreya-sans  'alegreya-sans-latin-400-normal.woff2' 'alegreya-sans-latin-ext-400-normal.woff2' 'alegreya-sans-latin-700-normal.woff2' 'alegreya-sans-latin-ext-700-normal.woff2'
copy @fontsource-variable/spline-sans-mono spline-sans-mono 'spline-sans-mono-latin-wght-normal.woff2'

copy @fontsource-variable/eb-garamond    eb-garamond    'eb-garamond-latin-wght-normal.woff2' 'eb-garamond-latin-wght-italic.woff2' 'eb-garamond-latin-ext-wght-normal.woff2'
copy @fontsource/im-fell-english         im-fell-english 'im-fell-english-latin-400-normal.woff2' 'im-fell-english-latin-400-italic.woff2'
copy @fontsource/im-fell-dw-pica         im-fell-dw-pica 'im-fell-dw-pica-latin-400-normal.woff2' 'im-fell-dw-pica-latin-400-italic.woff2'
copy @fontsource-variable/bodoni-moda    bodoni-moda    'bodoni-moda-latin-opsz-normal.woff2' 'bodoni-moda-latin-opsz-italic.woff2'
copy @fontsource/abril-fatface           abril-fatface  'abril-fatface-latin-400-normal.woff2'
copy @fontsource/sancreek                sancreek       'sancreek-latin-400-normal.woff2'
copy @fontsource/federant                federant       'federant-latin-400-normal.woff2'
copy @fontsource/limelight               limelight      'limelight-latin-400-normal.woff2'
copy @fontsource/bigelow-rules           bigelow-rules  'bigelow-rules-latin-400-normal.woff2'
copy @fontsource/ewert                   ewert          'ewert-latin-400-normal.woff2'
copy @fontsource/rye                     rye            'rye-latin-400-normal.woff2'

{
  echo "# Fonts: licences"
  echo
  echo "Every face is free and open-licensed (SIL Open Font License 1.1), self-hosted from the Fontsource npm packages"
  echo "below. Each folder carries the full licence text as \`OFL.txt\`. OFL allows use, embedding and redistribution with"
  echo "the licence; the fonts may not be sold on their own. Written by \`scripts/fonts.sh\`."
  echo
  echo "| Family | Folder | Package | Licence | Copyright |"
  echo "|---|---|---|---|---|"
  cat "$OUT/.rows"
} > "$OUT/LICENSES.md"
rm -f "$OUT/.rows"
du -sh "$OUT"
