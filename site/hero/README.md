# site/hero: the home page's line

One engraved line through the music the model learned from, 1591 onwards. Scroll is the playhead; with sound on,
the music carries the page forward. Owned by the home-hero lane.

## Commands (Node 22 via fnm: `/usr/bin/node` is 18)

```bash
export PATH=$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH
npm ci                                   # from the npm registry (npm_config_cache must be writable, e.g. $TMPDIR/npm-cache)
S=<studio out-public dir>                # the studio's public build: atlas/ and public-build.json
node tools/build-line.mjs --atlas $S/atlas --public-build $S/public-build.json   # public/data/ (git-ignored)
node tools/build-sky.mjs --atlas $S/atlas                                         # public/data/sky.bin: the 15,044 points
<studio venv python> -I tools/build-sky-extra.py --atlas $S/atlas --studio-src <studio/src> --eval-src <eval/src> \
    --list-a .work/xml/list-a.json --runs-root <same as above> --jobs 8   # sky-names.json, sky-notes/, sky-model.json (scoped: 16G 8)
python3 -I tools/build-samples.py --vsco <VSCO-2-CE checkout> --piano node_modules/@audio-samples/piano-mp3-velocity8/audio   # public/audio/
MT_DESIGN_FONTS=<design/fonts> node tools/copy-fonts.mjs                          # public/fonts/ (git-ignored)
python3 -I tools/build-materials.py --packs <design/out/materials>                # public/materials/ (git-ignored)
<studio venv python> -I tools/to-musicxml.py --studio-src <studio/src> --solace-xml <studio/out/exports/joplin-solace.musicxml> --all-samples \
    --model-showcase <studio/out/showcase> --model-id A-ts0-step788-uncond-t1-k0-p1-m0-s100000 --out .work/xml
<studio venv python> -I tools/list-a-xml.py --studio-src <studio/src> --report <writeup/sources/phase1/main1909/report.json> \
    --runs-root <folder holding runs/gen-v1.4.2-main1909-A-s0> --out .work/xml   # the report's list (a): the ten samples the line shows
<studio venv python> -I tools/reduce-samples.py .work/xml   # many-voice samples onto two staves (originals in .work/xml/full/); then build-line
python3 -I tools/check-list-a.py --report <report.json> --data public/data   # the page's samples = the report's list (a)
npm run build                            # dist/, with the CSS inlined
SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/gpu [plan.json]   # sandbox off; in a 4-core 8 GB scope; one at a time
```

Plans: `tools/shots.json` (tiers, mobile, sound, frames), `tools/perf.json` (mid phone on slow 4G, 4x CPU),
`tools/d2.json` (one frame per piece, 1697 to 1899), `tools/sky.json` (the pull-back and the doors). Review links:
`#at=1778`, `#at=bar`, `#at=after`, `#at=after-8` (the model's eighth sample), `#at=sky40` (40% into the pull-back),
`#at=sky` (the doors).

## Tiers

`data-tier` on `<html>`, decided before first paint (`?tier=gl|2d|static` forces one):
- `gl`: three.js. Paper baked once into a tileable texture (height, fibres, foxing, grain), laid and chain lines,
  era tone by line position (a 512x3 data texture), raking light from the playhead; ink from rasterized Verovio
  SVG with bleed, plate pressure, a blind-embossed plate ahead of an inking front, and iron-gall browning behind;
  sounding notes rendered into a half-resolution light map that tints the engraved noteheads and lights the paper.
  A quality scaler steps the pixel ratio between 0.75 and 2 to hold 60 fps.
- `2d`: canvas 2D, same line and lit notes, no shader effects.
- `static` (prefers-reduced-motion): no moving stage; every piece's opening engraved inline with a play button,
  notes tinted as they sound.

First paint: HTML text, then the first system as plain SVG (about 55 KB of data), then the renderer once the page is
idle. Later pieces load after the first scroll or 1.8 s.

## Keys

Left and Right: piece by piece. The ribbon of years is a roving group (Home, End). Sound: one button, never autoplay.

## Checks

- `node tools/overlap.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/overlap $PWD/tools/overlap.json && node tools/overlap.mjs --report shots/overlap/report.json`:
  text on text alone, every visible text box (opacity above 0.15) in the states and sizes of tools/states.mjs.
- `node tools/lines.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/lines $PWD/tools/lines.json && python3 -I tools/lines-report.py shots/lines`:
  the 120 states of tools/states.mjs (24 states, every one of the model's samples included, at 1280, 1440, 1920, 2560
  and 390 px): text on text, and text against lines. Each state is shot with its DOM text hidden and shown; any text
  box on screen whose area plus 3 px holds line pixels (frame borders, rules, staff lines, notes, bars, band edges,
  canvas type) fails. Exit 1 on either. About 40 s a state. The same capture also fails: a visible control whose
  centre does not take a tap (elementFromPoint), a sample state without a tappable Next/Previous, text on the
  timeline's histogram, the stage half-faded during the sky, a share-alike credit twice on one screen, an empty band
  over a third of the screen, and door pictures that miss their subject or cut a glyph.
- `node tools/samples-check.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/samples-check $PWD/tools/samples-check.json && python3 -I tools/samples-report.py shots/samples-check`:
  each of the ten samples (#at=after-N) at 1440 and 390: the model's ink right of the tracker bar, or the unreadable
  one's text clear of the bar.
- `node tools/sky-clicks.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/sky-clicks $PWD/tools/sky-clicks.json && node tools/sky-clicks.mjs --report shots/sky-clicks/report.json`:
  20 seeded random stars clicked with a real mouse at 1440 and 390, sound off at first; each must play (bus level
  above 3x the level before the click) or show its silent card with a neighbour that plays.
- `tools/shoot.sh` serves on its own port (`SHOOT_PORT`, default 8961) and stops if the port is taken.
- `tools/frames.json` with `?perf`: frame intervals, script time and GPU time per frame (timer queries) at 1440, 1920
  at 2x, and a 412 px phone at 4x CPU. Headless frame intervals are only trustworthy when the page draws every frame.
- `tools/sequence-sw.json` without `SHOOT_GPU`: SwiftShader, so the page detects no hardware GPU and serves the 2D tier.
- Build flag: `HERO_MODEL=0 node tools/build-line.mjs ...` builds the line without the model's music.
