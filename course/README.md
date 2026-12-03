# Listen: the musictheory course

The "Listen" door of musictheory: a course in hearing music from about 1600 to the 1920s, built as static pages
(relative links only, ready for GitHub Pages). The plan for the whole course is [MAP.md](MAP.md). The first chapter
built to the full standard is **Chapter 10, "From ragtime to jazz, 1895-1917"**.

**Kept apart from the experiment.** Course content talks freely about jazz and everything later. It lives only in
`course/`, and nothing here is ever used to build, train, prompt or evaluate the project's models.

| Light | Dark | Mobile |
|---|---|---|
| ![light](docs/ragtime-to-jazz-light.jpg) | ![dark](docs/ragtime-to-jazz-dark.jpg) | ![mobile](docs/ragtime-to-jazz-mobile.jpg) |

## What a chapter page has

- **Listening guide** (the studio's ListeningGuide module): public-domain recordings, each with a waveform, a moving playhead, its form as coloured
  sections and timed listening notes. Where we have a score (Maple Leaf Rag), the engraved score lights up note by
  note in time with the recording.
- **Hear the ideas**: short demos (straight vs ragged, even vs swung) with a dot grid showing where notes fall.
- **The band** (the studio's InstrumentExplorer module): a playable early jazz band (a twelve-bar blues written for
  the course) with presets, each instrument's range and keyboard, and a real period recording of each instrument.
- **Meanwhile**: a timeline of music, painting, literature and invention in the same years, plus "bridges".
- **Sources**: numbered citations (every claim checked by the fact-checker agent) and a credits table of every
  recording and image.

## Build (from the repository root)

```bash
cd course
uv sync                                                    # librosa, soundfile, numpy, scipy, pillow
bash scripts/fetch-assets.sh scripts/images.tsv            # public data hosts: run outside the sandbox
bash scripts/fetch-assets.sh scripts/recordings.tsv
bash scripts/fetch-assets.sh scripts/scores.tsv
PYTHONPATH=src uv run python -m course.sources             # SOURCES.csv (sha256 of each download) + web-sized images
SF=path/to/MuseScore_General.sf2                           # the studio's pinned SoundFont (sha256 ee51d2c4...)
# the studio's shared modules (ListeningGuide, InstrumentExplorer), from studio/:
#   UV_PROJECT_ENVIRONMENT=../course/.venv-studio-mods uv run studio modules --out ../course/work/modules
# each chapter: demos rendered from chapter.json, explorer samples from the studio, then the page
STUDIO=path/to/studio COURSE_SF="$SF" bash scripts/chapter-assets.sh ragtime-to-jazz   # -> out/ragtime-to-jazz/
PYTHONPATH=src uv run python -m course.build --all          # every chapter with content, then out/index.html
bash scripts/shots.sh                                      # screenshots into docs/ (needs the studio's shot.mjs)
```

The Maple Leaf Rag score is Mutopia Project no. 23 (public domain; typeset by Chris Sawer from a reproduction of the
1899 edition), downloaded by `fetch-assets.sh scripts/scores.tsv` and engraved by the studio's renderer (`studio.lily`,
Verovio), run without touching `studio/`. The renderer's audio cache is pointed into `course/work/`:

```bash
cd studio && UV_PROJECT_ENVIRONMENT=../course/.venv-studio uv run --frozen python -c "
import sys; from pathlib import Path; import studio.page as P; P.CACHE = Path('../course/work/.studio-cache')
from studio.cli import main
sys.exit(main(['render', '../course/assets/raw/www.mutopiaproject.org/score-mlr-mutopia23.ly', '--assets',
               '--soundfont', '$SF', '--reverb', 'dry', '--id', 'mlr', '--out', '../course/work/mlr23/index.html']))"
cd ../course && PYTHONPATH=src uv run python -m course.sync_mlr   # beat-level sync to the 1906 recording
```

`out/`, `work/` and `assets/raw/` are git-ignored and rebuilt by the commands above. `assets/SOURCES.csv` holds the
provenance of every file: source page, file URL, licence, date and the sha256 of the download. The build refuses to
run if a file's checksum changed, and it fails if any page file contains an absolute path or infrastructure words.

## How the timings were made

Nobody marked the recordings by hand. Section boundaries come from each recording's own repetitions (bar-level
chroma self-similarity on a tracked beat grid). Breaks in "Livery Stable Blues" come from where the bass drops out.
The score sync for "Maple Leaf Rag" is beat-level: the 1906 band keeps a very steady tempo (beats 0.499 s apart,
s.d. 16 ms), and the 227 tracked beats match the form exactly (2 introduction beats + A B B A C C D at 16 bars of
2 beats + the final chord). A check: mapped note onsets sit on the recording's onset peaks (z = 0.78 at zero offset,
negative at ±1/8 beat). Chroma DTW against the piano score was tried first and rejected as too noisy: the band plays
a whole step above Joplin's key, on an acoustic recording.

## Files

| Path | What |
|---|---|
| `MAP.md` | The course map (chapters, goals, concepts, works, media), for the owner's review |
| `content/SCHEMA.md` | How a chapter is written: text.md blocks, chapter.json fields, ensemble.py, media lists, measuring |
| `content/course.json`, `content/_template/` | The chapter list (index and prev/next links) and the page templates (chapter, index) |
| `content/<chapter>/` | A chapter: `text.md`, `chapter.json`, `ensemble.py` (explorer piece), `claims.md`, `MEASURE.md` |
| `src/course/` | `build.py` (page), `align.py` (score-to-recording sync), `sync_mlr.py`, `band.py`, `demos.py`, `sources.py` |
| `src/web/` | `course.css` (uses the studio's tokens.css) and `course.js` (theme, demos, timeline, record tabs) |
| `scripts/` | `images.tsv`, `recordings.tsv`, `scores.tsv`, `media/<chapter>.tsv` (what to download), `chapter-assets.sh`, `fetch-assets.sh`, `shots.sh` (screenshots, their rows and `docs/shots.json`) |
| `assets/SOURCES.csv` | Provenance of every recording and image |
