# Design lane: paths that go to main (merge manifest)

The director brings these paths to main by path, never by merging the branch whole. The first subset landed as main
1a904d0, taken from design-lane commit bc1bfaf (2026-11-24).

On each later hand-over, the design lane reports which listed paths changed since the last landed commit, for example
`git diff --name-only <last-landed>..HEAD -- <paths below>`.

## Main-bound

- `design/ART-DIRECTION.md`, `design/INNER-SECTIONS.md`, `design/PROVENANCE.md`, `design/MERGE-MANIFEST.md`
- `design/tokens.css`, `design/tokens.json`
- `design/.gitignore`, `design/package.json`, `design/package-lock.json`
- `design/fonts/LICENSES.md` and the nine live families: `newsreader`, `ibm-plex-mono`, `eb-garamond`,
  `im-fell-english`, `bodoni-moda`, `abril-fatface`, `sancreek`, `federant`, `bigelow-rules`
- `design/scripts/` (the gate tools)
- `design/qa/` (the QA gate's state plans, `qa/plans/*.json`)
- `design/critique/` (gate sheets, `REGRESSION.md`, `five-second.md`, `gate-mask.css`)
- `design/art/` (provenance and pack scripts, `materials.json`, `SOURCES.csv`; `art/raw/` is ignored)
- `design/out/materials/` (the material packs the hero builds from)
- `design/out/inner/` (the inner-section mocks the builders work from)

## Never to main

- `design/data/`: it derives from training encodings, and the ruling that titles and incipits stay local applies.
- `.claude/skills/hallmark`, `design/audit/`, `design/study/`
- The superseded still and concept work: `design/out/eras`, `design/out/concepts`, `design/out/boards`, `design/eras`,
  `design/concepts`, `design/gen`, `design/out/jobs*.json`
- The retired font families: alegreya, alegreya-sans, azeret-mono, ewert, im-fell-dw-pica, libre-bodoni, limelight,
  onest, rye, spline-sans-mono

## Sheet hygiene (director, 2026-11-24)

New gate sheets name scratch keys and score files `$TMPDIR`-relative (for example `$TMPDIR/gate-seqF7-key.json`),
never by an absolute `/tmp/...` path.
