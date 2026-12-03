#!/usr/bin/env bash
# Screenshots of a built chapter (light, dark, mobile, the listening guide mid-play, the band) into course/docs/, then
# their SOURCES.csv rows and docs/shots.json (the pieces each one shows, which the public export requires).
# Uses the studio's headless-browser tool (studio/tools/shot.mjs with its node_modules and .browsers installed);
# point SHOT at another copy if this checkout lacks them.
#   bash course/scripts/shots.sh [chapter]
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
chapter="${1:-ragtime-to-jazz}"
shot="${SHOT:-$here/../studio/tools/shot.mjs}"
port=8931
python3 -m http.server "$port" --bind 127.0.0.1 -d "$here/out" >/dev/null 2>&1 &
srv=$!
trap 'kill "$srv" 2>/dev/null || true' EXIT
sleep 1
url="http://127.0.0.1:$port/$chapter/index.html"
# scroll through once so lazy images load, then back to the top
warm="(async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,90))}scrollTo(0,0);await new Promise(r=>setTimeout(r,1200));return 'warm'})()"
mkdir -p "$here/docs"
node "$shot" "$url" "$here/docs/$chapter-light.png" --theme light --width 1440 --height 900 --full --wait 2000 --eval "$warm" --after 800
node "$shot" "$url" "$here/docs/$chapter-dark.png" --theme dark --width 1440 --height 900 --full --wait 2000 --eval "$warm" --after 800
node "$shot" "$url" "$here/docs/$chapter-mobile.png" --theme light --width 390 --height 844 --scale 2 --full --wait 2000 --eval "$warm" --after 800
node "$shot" "$url" "$here/docs/$chapter-playing.png" --theme light --width 1440 --height 1000 --wait 1500 \
  --eval "document.querySelector('#lg .sm-lg-play').click();document.getElementById('listen').scrollIntoView();'play'" --after 14000
node "$shot" "$url" "$here/docs/$chapter-band.png" --theme dark --width 1440 --height 1000 --wait 1500 \
  --eval "document.getElementById('band').scrollIntoView();document.querySelector('#explorer button').click();'band'" --after 6000
# committed copies: JPEG, full-page shots at half width (the PNGs stay out of git)
(cd "$here" && uv run python -I -c "
import sys
from PIL import Image
for name in ('light', 'dark', 'mobile', 'playing', 'band'):
    p = 'docs/$chapter-%s.png' % name
    im = Image.open(p).convert('RGB')
    if name in ('light', 'dark'):
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    if name == 'mobile':
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    im.save(p[:-4] + '.jpg', 'JPEG', quality=78, optimize=True, progressive=True)
")
(cd "$here" && PYTHONPATH=src uv run python -m course.sources --screenshots "$chapter")
