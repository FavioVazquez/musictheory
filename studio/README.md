# studio: see and hear the music

The studio turns any score the project touches (corpus pieces, held-out pieces, generated samples) into an offline
HTML page. Each page has an engraved score, audio synthesized from the score, note-by-note highlighting synced to
the audio, a piano roll and a metadata card. It also builds galleries and side-by-side comparisons.

By default a page is light: an `index.html` under 2 MB (so it previews in the Claude desktop side panel) with
`assets/` (fonts), `pieces/<n>.js` (score and notes, loaded when a piece is opened) and `audio/<n>-<k>.ogg` next to
it. All links are relative and script-tag loaded, so a page works over HTTP (the director serves the project at
`http://localhost:8917/<path from the project root>`, e.g. `/studio/out/showcase/index.html`) and from disk.
`--single-file` embeds everything in one HTML file instead.

`studio/out/` is git-ignored: build the showcase with `make showcase` (inputs are `showcase/*`).

Showcase: `out/showcase/index.html` (after `bash scripts/build-showcase.sh`) has 15 public-domain pieces from 1592 to 1909, each
dated against IMSLP and other sources. It opens on a story page that explains the experiment, then a timeline from
1700 to the 31 Dec 1909 line with ten listenable stops ("Hear the journey" plays a short excerpt of each in turn).
The model's side of the line is an empty placeholder for now. The full collection with filters comes after.

Screenshots of the public site build (`studio site --public`): only openly licensed pieces appear; `docs/shots.json` lists
the pieces each one shows.

| Front page | Journey | Piece (dark) | Collection | Compare | Atlas | Atlas piece | Home |
|---|---|---|---|---|---|---|---|
| ![front](docs/front.png) | ![journey](docs/journey.png) | ![piece](docs/piece-dark.png) | ![gallery](docs/gallery.png) | ![compare](docs/compare.png) | ![atlas](docs/atlas.png) | ![atlas piece](docs/atlas-piece.png) | ![home](docs/home.png) |

## Setup (once)

```bash
cd studio
uv sync                                  # Python deps from the public registry (verovio, tinysoundfont, music21, numpy)
bash scripts/fetch-soundfont.sh --all    # SoundFonts into soundfonts/ (git-ignored); needs the sandbox off
bash scripts/fetch-sources.sh            # showcase scores not in music21 (Mutopia, Slave Songs); sandbox off
```

Audio uses the `fluidsynth` binary when it is on PATH (FluidSynth 2.6, installed system-wide by the director on
2026-11-21). FluidSynth is the reference SF2 engine, with filters, modulators and freeverb. Without the binary, or
with `STUDIO_ENGINE=tinysoundfont`, audio falls back to tinysoundfont plus a convolution hall.

`fetch-soundfont.sh` downloads pinned, sha256-checked files from raw.githubusercontent.com. Without `--all` it
fetches only FluidR3Mono (MIT). With `--all` it also fetches GeneralUser GS 2.0.3 (S. Christian Collins, free
license), which sounds better and is used first when present. `ffmpeg` (with libopus and libmp3lame) must be on
PATH.

## Commands

```bash
uv run studio render <score> [--meta META] [--out page.html]
uv run studio gallery <records.jsonl> [--site SITE] [--out gallery.html]
uv run studio compare <left> <right> [--meta-left META] [--meta-right META] [--out page.html]
```

Scores: ABC (including the project's interleaved ABC, `[V:1] … [V:2] …` one bar per line), Humdrum `**kern`,
MusicXML (`.xml`, `.musicxml`, `.mxl`), MEI and MIDI. `render -` reads ABC or kern from stdin.

`META` and `SITE` are either a `.json` file or an inline JSON object.

Shared options: `--instrument piano|strings|choir|church organ|violin|clarinet|…|<GM number>` (applies to every
staff), `--tempo-bpm N`, `--measures 1-16` (excerpt), `--reverb dry|room|hall|church`, `--audio opus|mp3`
(default opus), `--soundfont <path or name>`. `render --assets` also writes `score.svg`, `notes.json` and the audio
file next to the page. For a LilyPond source, `render --ly-tempo` plays each `\tempo 8 = 66` mark (timing, audio and
`notes.json` follow it; a words-only `\tempo` keeps the tempo before it; nothing is drawn), and `--ly-repeats once`
plays each volta body once with its last ending, as a performance without the repeat (default `written`: every ending
in turn, as LilyPond's MIDI plays it). Both are off by default, so renders made before keep their timing.

Default outputs (git-ignored): `out/pieces/<id>/index.html`, `out/galleries/<jsonl-stem>/index.html`,
`out/compare/<a>--<b>/index.html`. If `--out` names a file other than `index.html`, its files go in a sibling
`<stem>_files/` folder. With `--single-file`, the defaults are `out/<kind>/<name>.html`. Rendered audio is cached in
`out/.cache/`, so rebuilding a gallery is fast.

### Metadata (`--meta`, or the fields of a gallery record)

Every field is optional; the card shows what is present.

| Field | Shown as |
|---|---|
| `title`, `subtitle`, `composer`, `composer_birth`, `composer_death`, `lyricist` | heading and card |
| `year`, `year_source`, `first_pub_year`, `publisher`, `catalogue` | dating, with its source in small print |
| `source`, `source_path`, `license` | provenance |
| `experiments` (e.g. `["main1909","calib1890"]`), `tags`, `forces` | chips and gallery filters |
| `kind`: `corpus` / `heldout` / `generated` / `reference` / `showcase` | label (compare panes use it as the side label) |
| `excerpt`, `note` | free text |
| `details` (object) | extra rows, e.g. checkpoint and temperature of a sample |
| `render` (object) | how to render, see below |

`render` keys: `instruments` (one name for all staves, a list in staff order, or `{"<staff n>": name}`),
`tempo_bpm`, `tempo_scale`, `measures`, `reverb`, `label` (name of the sound in the player), `alt` (extra
renderings the listener can switch to, e.g. `[{"label": "Organ", "instruments": "church organ"}]`), `lyrics`
(default true), `words` (text directions, default true), `harmony` (chord symbols, default **false**: they are
editorial in pre-1910 music and absent from the corpus ABC).

### Site text (`--site`)

`title`, `subtitle` (same as `lede`), `heading_html`, `lede`, `kicker`, `footer_html`, `banner`, `page_title`,
`nav_home`, `collection_title`, `collection_lede`, `compare_title` and `compare_lede` set the page text. A `title`
you give is also the page heading unless you give `heading_html` too (`samples` has its own default heading, so
`title` alone used to leave the run name showing). The same can be set on the command line, overriding `--site`:
`--title`, `--subtitle`, `--banner TEXT`, `--preview` (banner "Preview, not part of the pre-registered
analysis") and `--pending` (banner "Generated music; analysis pending"), on `gallery`, `samples`, `pools`,
`progress`, `results` and `compare`. The banner runs across the top of every view of the page. `pools` and a gallery
with `--samples` show the pending banner by default; `--eval-report <file>` drops it once that file exists. A `story` object turns the gallery's front
into the story page:

- `heading_html` and `lede` (a list of paragraphs) for the hero, and `hero_pieces` (ids drawn as a stack of
  engraved sheets);
- `stops`: `[{id, era, short, ingredient, tour: [start_s, length_s]}]`, placed by year on a timeline from `from`
  to `to`. The known past takes `split`% of the width (default 70) and the threshold falls at 1910;
- `threshold` (kicker, title, body, body_generated, panel_label, ghosts, panel_note, generated_note, link_label):
  the model's side of the line. `body_generated` replaces `body` once samples are shown; `gallery --after-link URL`
  adds a link there (text `--after-label` or `link_label`), e.g. to the pools page's arm A tab;
- `generated`: ids of the model's pieces to show in that panel, as playable cards with checkpoint and temperature,
  instead of the placeholder ghosts. Add their records to the gallery JSONL first, e.g.
  `{"sample_id": "s0001", "path": "../../runs/r1/samples/s0001.abc", "checkpoint": "…", "temperature": 0.9}`.
  The gallery prints a warning for any story id that is not in the build.
- `honest` (kicker, title, items): how the experiment stays honest.

See `showcase/site.json`.

### Gallery records (JSONL)

One JSON object per line; lines starting with `//` are skipped. A record names its score in one of four ways:

- `"abc": "X:1\n…"`: inline ABC, so corpus records from `data/build/<version>/<split>.jsonl` work as they are;
- `"path": "scores/x.krn"`: a file, relative to the JSONL's folder;
- `"music21": "joplin/maple_leaf_rag.mxl"`: a file in music21's bundled corpus;
- `"sample_id": "s0001"`: a generations index (`runs/<run>/samples/index.jsonl`). It reads `<sample_id>.abc` next to
  the index, marks the piece `generated` and shows checkpoint, arm, prompt_id, temperature and seed as details.

Every other field is metadata. A record that fails to render is reported and skipped; `--strict` makes that exit 1.
Text records (`text_<split>.jsonl`: a `text` field and no score) are skipped. `--limit N` renders the first N
records; `--sample N --seed S` renders a reproducible random N (useful on a big corpus split).

Examples:

```bash
uv run studio render tests/fixtures/interleaved.abc --meta '{"title":"Fixture","kind":"generated"}'
uv run studio gallery ../data/build/v1/val.jsonl --limit 24 --title "Validation split"
uv run studio gallery ../runs/r1/samples/index.jsonl --title "Run r1 samples"
uv run studio compare corpus_piece.krn ../runs/r1/samples/s0001.abc \
  --meta-left '{"kind":"corpus","title":"…"}' --meta-right '{"kind":"generated"}'
```

Rebuild the showcase (about 2.5 minutes the first time):

```bash
bash scripts/build-showcase.sh   # fetch (cached after the first run; network the first time) + build
make showcase                    # build only: uv run studio gallery showcase/showcase.jsonl --site showcase/site.json ...
make test
```

### Model samples and training progress

Display only (docs/INTENT.md rules 4-5): the studio never chooses, filters or ranks samples by how they sound or by
any jazz measure. It shows what the model wrote, in the sampler's index order (the pre-registered arm order), or a
seeded random subset when a run is too large to render whole.

```bash
# every sample of a run, in index order, each next to the corpus piece its prompt came from
uv run studio samples runs/<run> --corpus ../data/build/<v>/val.jsonl [--corpus …/train.jsonl] [--sample 60 --seed 0]
# loss curves of one or more runs (reads runs/<run>/metrics.jsonl and config.json); --refresh-s for a cron-rebuilt page
uv run studio progress runs/<run-a> runs/<run-b> --out out/progress/index.html --refresh-s 120
# the showcase with N of a run's samples on the model's side of the 1909 line (seeded random, not chosen)
uv run studio gallery showcase/showcase.jsonl --site showcase/site.json --samples runs/<run> --samples-n 3 \
  --out out/showcase/index.html
```

- Sample rows follow the model lane's `samples/index.jsonl` (`sample_id, checkpoint, arm, prompt_id, temperature,
  seed, train_seed, prompt_bars, prompt_category, prompt_source_id`, plus provenance). Cards show arm, temperature,
  seed and prompt; the gallery filters by arm, temperature and prompt category (display filters only).
- The first `prompt_bars` bars of a prompted sample are the corpus prompt. They are drawn quieter in the score and
  grey in the piano roll, so the model's own continuation stands out. "Compare with the prompt's source" opens the
  sample beside the corpus piece named by `prompt_source_id` (found in the `--corpus` files).
- Model text is read tolerantly (`studio/repair.py`), and each piece lists what was done ("Drawn with N repairs",
  and a numbered list under Rendering). No written note is ever changed or added:
  - a missing `L:` gets the ABC 2.1 default (1/8, or 1/16 under a meter below 3/4); a missing `K:` is read as `K:C`;
  - interleaved lines stay one bar per voice: a voice that skips a line, starts late, or writes fewer bars than the
    others on a line gets hidden rests (`print-object="no"`) there, so its later bars do not slide under the wrong
    bars;
  - voices that never sound (only rests) are hidden;
  - a voice bar no reader can parse (an unclosed `[` chord, a token that is not a note, a length MusicXML cannot
    write) becomes a hidden rest bar, and the page quotes the line, voice and text.
- A sample that still is not readable music stays in the gallery as a text card with the reason and the raw text.
  Nothing the model wrote is dropped. To preview a run: `uv run studio samples runs/<run> --preview --title "…"`.
- The progress page plots training loss and held-out validation loss (scores stream, then each stream per run),
  with a crosshair tooltip, direct labels and a table view. Series colours are the dataviz skill's validated
  categorical slots, checked against this page's light and dark surfaces.
- Fixtures: `tests/fixtures/run-demo/` (synthetic metrics and samples, including one unreadable sample) and
  `tests/fixtures/corpus-demo.jsonl`.

### Pre-registered pools (`studio pools`)

One page per experiment, one tab per arm (A, B, B0, C, ckpt10, ckpt30, ckpt10C, ckpt30C, and for main1909 the
score-only control), and per training seed the first 10 samples **by `sample_id`**: the pre-registered unselected
list (prereg section 13, Amendment 2; eval's report picks list (a) the same way, after excluding copies). Nothing is
ranked or filtered. `--order index` takes the sampler's order instead.

```bash
uv run studio pools main1909 --runs ../.claude/worktrees/<model worktree>/runs \
  --showcase-link ../../showcase/index.html          # -> out/pools/v1-4-2-main1909/index.html
uv run studio pools calib1890 --runs <same runs>     # -> out/pools/v1-4-2-calib1890/index.html
# the showcase's "after 1909" side: main1909 arm A, seed 0, first 10 by sample_id, and a link to all arms
uv run studio gallery showcase/showcase.jsonl --site showcase/site.json \
  --samples <runs>/gen-v1.4.2-main1909-A-s0 --samples-first 10 \
  --after-link ../pools/v1-4-2-main1909/index.html#/arm/A --out out/showcase/index.html
```

- Dirs: `<runs>/gen-<version>-<exp>-<arm>-s<seed>/samples/` and `<runs>/pools-<version>-control-30m-s<seed>-armA/`.
  A missing dir shows as "not generated yet".
- **Freeze guard:** a pool goes on the page only when eval's manifest `eval/frozen/<run>.json` is committed,
  unchanged against HEAD, its `index_sha256` matches `index.jsonl`, and every shown sample's hash (index row + ABC,
  as `mteval/freezing.py` computes it) matches. Otherwise the command stops. `--frozen-dir` (default: `eval/frozen`
  in the main checkout); `--unfrozen-ok` is for fixtures and previews only, and the page then marks each seed
  "Not frozen".
- Captions the pre-registration asks for: C, ckpt10C and ckpt30C are labelled "Unselected pool, before novelty
  selection"; the control "Descriptive, scores-only model".
- B and B0: each sample is checked against its prompt (`<runs>/gen-<version>-prompts/*_<exp>.jsonl`, or
  `--prompts`). The text must start with the prompt and the prompt must have `prompt_bars` bar lines. Then bars
  1 to N are drawn quieter and captioned "Prompt" and "The model continues", and the card thumbnail shows the
  continuation (bars N+1 to N+4). A sample that fails the check is shown with the reason and no bars marked.
- Order effects to know: by `sample_id`, arm B's first 10 share one prompt category (the id embeds `prompt_id`),
  and a C pool's first 10 are all at its first temperature (0.8). The page prints the temperatures of what it shows.

### The results story (`studio story`)

One page from the question to the verdict: the charter (docs/INTENT.md), the cutoff and the arm B ingredient
categories (prereg.json), the corpus (data build manifest, decade counts from a report's trend section), the training
curves (runs' metrics.jsonl), the frozen generations (eval/frozen manifests), the verdict per hypothesis and experiment,
a listening room and an honesty panel.

```bash
E=<eval results dir>; R=<model runs dir>; M=<data build>/v1.4.2/manifest.json
uv run studio story --report main1909=$E/report-v1.4.2-main1909 --report calib1890=$E/report-v1.4.2-calib1890 \
  --report control=$E/report-v1.4.2-control --corpus-manifest $M \
  --runs $R/main-v1.4.2-main1909-30m-s{0,1,2} $R/main-v1.4.2-calib1890-30m-s{0,1,2} $R/main-v1.4.2-main1909-scores-30m-s{0,1,2} \
  --showcase-link ../showcase/index.html --pools-link '../pools/v1-4-2-{exp}/index.html'   # -> out/story/index.html
```

- **Pending by design.** A `--report` dir without report.json yet is drawn as "Analysis pending" (skeleton cards with the
  hypothesis names, an empty listening room) and the page keeps the banner "Generated music; analysis pending" until
  both main1909 and calib1890 reports exist. Re-run the same command when they land.
- **Words.** Results are described only in the report's words: its status lines, its "1. Summary", the rule under
  "3. Hypotheses", `verdict_without_panel`, the checklist criteria; hypothesis and arm names come from prereg.json.
  Numbers are copied from report.json (NaN shown as "—"); hovering a comparison shows the full JSON.
- **Cards.** One per hypothesis and confirmatory arm: badge = the report's `supported`; the plot draws model minus
  corpus and model minus best baseline with the 95% interval (green only on a supported card). Descriptive arms and the
  control fold out below. calib1890 adds the ragtime test (`calibration_B`: direction check, per-target cards).
- **Listening room.** The report's `examples` per arm: list (a) "Unselected · the first ten by sample_id" first, then
  list (b) "Chosen by detector score (hindsight)", in the report's order; nothing is added or re-ranked. Samples are
  read tolerantly from the paths the report gives; a missing file shows as such. If an example row names a training
  piece (`closest_training_id` or `copy_source`) or an evaluation-only reference (`reference_id`) and `--corpus` gives a
  JSONL holding it, the card links to a side-by-side view; the current report format names neither.
- **Honesty panel.** eval/training_facts.json items (deviations, implementation notes, limitations) in full, the
  reports' notes, and per report: frozen runs, pieces read, copies disqualified, analysis population, eval code sha.
- **Speed.** Pieces render in parallel (`--jobs`, default half the cores up to 16; page order is unchanged) and a piece
  taking over `--piece-timeout` seconds (default 600) is kept as a text card with that reason. The same flags apply
  to `gallery`, `samples`, `pools` and `results`.
- Layout preview without results: `uv run python tests/story_fixture.py <dir>` writes two synthetic reports (eval's
  render example dressed up with arms A/B/C); build with `--prereg <dir>/prereg.json --banner "Layout preview ..."`.

### Results page (eval lane report)

```bash
uv run studio results ../eval/results/<run> [--prereg ../eval/prereg.json] [--out out/results/<run>/index.html]
```

Reads the eval lane's `report.json`, `report.md` and `tables/*.csv` and draws, in the studio's look:
- **F5** the S1-S6 (and H6) checklist grid, with the criterion texts taken from report.md;
- **F1** a forest plot per arm: model minus training corpus and model minus best baseline, with 95% intervals.
  Each hypothesis row has its own scale, centred on zero, because the metrics have different units;
- **F2** the trend: corpus decade means, the fitted line to the window end, its upper 95% there, and arm means
  with intervals;
- **F3** co-occurrence and coherence shares by group;
- **F4** 16-beat originality with intervals, and the copy-disqualified share;
- **examples** per arm: list (a) "unselected" first, then list (b) labelled "chosen by detector score (hindsight)",
  in a separate dashed box with a note that it is not typical output (Prereg Amendment 2). Examples whose files
  exist are rendered in the house sound; missing files are listed as missing;
- **provenance**: protocol version, amendments, frozen-text check, code sha, population sizes, the run's notes.

Honesty rules built in:
- The status lines (for example "NOT a pre-registered analysis", with reasons) and the verdicts are copied verbatim
  into the hero.
- Every number is copied from the tables; the page computes no statistic and selects nothing.
- A null result and a positive one use the same layout, the same neutral colours and plain words: a filled or open
  circle with "yes", "no", "supported" or "not supported". There is no red or green.
- Every figure has a table view and per-mark tooltips.

Fixture: `tests/fixtures/results-demo/` (a copy of the eval lane's synthetic `render_example`; not a result).

### House sound (owner listening pass, 2026-11-21: "the audio sounds great")

These settings are fixed as the house sound. Corpus galleries and the model's samples use them by default, so keep
them unless the owner asks for a change:
- FluidSynth with the GeneralUser GS SoundFont;
- loudness normalized to -18 LUFS with a -1.5 dBTP ceiling, encoded as Opus at 48 kb/s;
- reverb `room` by default (`hall` or `church` per piece in the showcase);
- piano for any staff without an instrument name, so a generated sample (bare interleaved ABC) plays as piano;
- the per-piece instruments in `showcase/showcase.jsonl` (voice patch for songs, organ for the chorale, and so on).

### ABC correctness

music21 10.5.2's ABC reader has two known bugs (both reported by the model lane, 2026-11-21):
- it ignores inline key, metre, unit-length and tempo changes (`[K:F]`, `[M:3/4]`, `[L:…]`, `[Q:…]`);
- it does not carry an explicit accidental to later notes of the same pitch in the bar.

`load.normalize_abc` works around both before music21 parses the text. It moves inline fields onto their own lines
and restates the header key, metre and unit length at each voice block, because music21 otherwise leaks one voice's
key change into the next voice. It also writes carried accidentals out explicitly, including on a note tied over
the bar line. Tests cover each case (`tests/test_smoke.py`). Ties: Verovio's timemap lists both halves of a tie, so
the synth uses a merged note list (`Engraving.audio_notes`) and a tied note sounds once, while every drawn notehead
still lights up.

music21 also rewrites barring in two places, both now switched off for ABC (`load.abc_to_musicxml`): on import,
`abcFormat.translate.reBar` splits an overfull bar into two measures under the header metre, and on export
`makeTies` moves an overfull bar's overflow into the next bar as tied notes stacked on that bar's own notes. Either
one pushes a voice out of step with the others. With both off every written bar stays one bar; a note too long for
one notehead is still drawn as tied noteheads. On 120 val records of data build v1.4.2 (2026-11-22) this changed 13
pieces. Measured against each piece's kern source: 7 now match it exactly in notes and bars (e.g. a Marenzio
madrigal went from 892 notes / 51 bars to the source's 779 / 39); bar counts moved to or toward the source in 12 and
stayed put in 1; note counts moved to or toward it in 11, stayed put in 1, and in a Chopin piece fell by 2 (3,256 to
3,254, source 3,340). The showcase is unchanged note for note.

### The v2 page (`studio story --phase1-report ...`)

The same story page, for v2 (a second, separately pre-registered experiment). Give v2's reports with `--report` and
phase one's final reports with `--phase1-report EXP=DIR`; the page then adds:
- a hero table of phase one beside v2, per experiment and arm, each verdict in its own report's words, and the
  replication target (declared in advance) with v2's result;
- "What changed" (the v2 report's `changes`: observation, consequence);
- on every hypothesis card, phase one's comparison against its corpus as a grey row (pinned to the edge, and said so,
  when it lies beyond the v2 scale) and its supported/not line;
- "Arm E lineages": one panel per hypothesis (or calibration target), one thin line per lineage, the report's
  per-generation means, the corpus level, and the report's E vs E0 / corpus / n-gram tests;
- "The 2x2 ablation" (exploratory): recipe x corpus, arm A means with 95% intervals.

The keys it reads are listed in `tests/v2_fixture.py`, which also writes a synthetic fixture (numbers mean nothing):

```bash
uv run python tests/v2_fixture.py $TMPDIR/v2fx
uv run studio story --report main1909=$TMPDIR/v2fx/v2-main1909 --report calib1890=$TMPDIR/v2fx/v2-calib1890 \
  --phase1-report main1909=$E/report-v1.4.2-main1909 --phase1-report calib1890=$E/report-v1.4.2-calib1890 \
  --frozen-dir $TMPDIR/none --banner "Fixture: the v2 numbers on this page are synthetic and mean nothing." \
  --out out/v2-fixture/index.html
```

### Renders for the automated audio judge (`studio excerpts`, S6-auto)

The owner replaced the human panel with automated judges (2026-11-23); rater bundles (`studio panel`) are kept but
paused. Judge 2 (MTG's MAEST Discogs-400) hears identical renders made by this command, through the panel's path
(v2 Amendment 3, `docs/v2/amendments.json` A3: fluidsynth 2.6.0 + MuseScore_General.sf2, bank 0 program 0, velocity 80,
no reverb or chorus, quarter = 100, first 30 s, mono, -20 LUFS, 16 kHz 16-bit WAV; arm B from its first generated bar).
The command refuses any other spec (except with `--unfrozen-ok`, fixtures only):

```bash
uv run studio excerpts --list <eval's list.jsonl> --wav-rate 16000 --out out/excerpts
```

- **List** (eval's; eval chooses the rows, e.g. the first 100 by sample_id within the analysis population, per arm):
  one JSON row per excerpt, `{run, sample_id[, arm, experiment, group]}` for a generated piece or
  `{corpus, id[, ...]}` for a real one (inline ABC in that JSONL).
- **Guards.** Every run is refused if its name says pilot or an intermediate arm E generation, or if any index row is
  `"unseen": true`; listed pieces must match eval's freeze manifest (`--unfrozen-ok` for fixtures only). The render
  code (`studio/src`, `pyproject.toml`, `uv.lock`) must be committed: a dirty tree is refused, so the manifest's
  commit names the code that rendered (eval's runner checks it).
- **Output.** `audio/<run>__<sample_id>.mp3` (44.1 kHz) and `.wav` (lossless, mono, 16-bit, `--wav-rate`; MAEST takes
  16 kHz mono, confirmed by eval), both from one loudness-normalised signal; `key.json` with parameters, SoundFont
  sha-256, `synth`, `velocity`, `render_code` {commit, clean}, the list's sha-256, and per excerpt `played_s`,
  `duration_s`, `score_start_ms` and the WAV's sha-256; `renders.jsonl` with one row per WAV, `{key, wav, sha256, synth,
  soundfont_sha256, velocity}`, the fields eval's `s6_judge2.py` checks.
- **Levels test.** `test_render_levels_follow_the_soundfont_and_renders_are_identical` re-measures the level table of
  `scripts/check_renderer.py` through this render path: every key louder with velocity (1 dB allowed at a layer seam),
  C2-C7 within 12 dB from velocity 64 up, and two renders of the same notes byte-identical.

The v2 page follows eval's report schema (`eval/v2/REPORT_SCHEMA.md`; fixture in `tests/v2_fixture.py`). Its
"automated judges" chapter shows per experiment the S6 status per arm and the judges that passed, then per judge the
model pin, the validation gate per set (V1 / V2 / Vcalib: AUC with CI, counts, passed) and judge 1's year MAE, the
per-arm means and judge 1's medians beside held-out pieces, the n-gram baseline and post-1911 references (judge 1 with
the criterion's threshold line), the comparisons (arm E against E0 and the n-gram lineage, on lineage medians), "met",
reported ragtime probabilities and style labels. Other v2 keys: `phase_one` (fallback for the phase-one column when no
`--phase1-report` is given), `report_facts` (in "What changed"), `arm_E.criteria` and the Hodges-Lehmann / W+ tests,
`sensitivities` (own chapter), `ablation.heldout`, and provenance `protocol` / `data_builds`.

### The world of 1909 (`studio atlas`)

An interactive atlas of a build's main1909 training corpus (default: data build v1.4.2, 15,044 pieces): a map, a
timeline and the charter's ingredients. Owner-approved 2026-11-24. Run from `studio/`:

```bash
uv run studio atlas --out out/atlas            # ~1 h the first time (engraving 15k scores); cached after that
uv run studio atlas --out out/atlas --page-only   # rewrite the page only (seconds)
```

- **Map.** Every train piece is a point. Its position comes only from eval's arm C descriptors
  (`mtselect.select.descriptors`, imported read-only from the eval lane's `eval/src`; commit and file sha-256s go in
  `meta.json`): pitch-class, interval and onset histograms plus density, under arm C's L1 distance, projected by a
  seeded UMAP (umap-learn 0.5.11, BSD-3, Tutte Institute, Canada). Date, composer and tags never touch the layout.
  The page colours points by year, source, region (of the source collection, a static table in `atlas.py`),
  composer or repertoire tag (up to three categories at once, the rest grey), filters them by years, tag and search,
  and has a list view. Hover shows a piece's details; a click opens it.
- **Timeline.** Every piece as a grain at its year; pieces per decade, stacked by the highlighted categories; one row
  per repertoire tag.
- **Ingredients.** For each repertoire the charter names, the corpus count and the first four pieces by
  `sha256("<seed>:<tag>:<id>")` (seed 20261124). Historical text and sources are in `src/studio/atlas_text.json`,
  checked by the fact-checker agent.
- **Click to play.** The scores are engraved ahead of time to MEI through the studio's own loader (ABC → music21 →
  MusicXML → Verovio). Each piece then renders in the browser with Verovio's JS toolkit 6.4.1 (the same version;
  LGPL-3.0, copied to `vendor/`). Playback uses per-key piano samples of the panel SoundFont (MuseScore_General),
  rendered by fluidsynth with reverb and chorus off at a fixed velocity, and the sounding notes light up. All assets
  load through script tags, so the page also opens from `file://`, though engraving works best when served.
- **The page** (design spec 3.1, section 5, 2026-11-24): the landing is the night sky at 100svh. It shows:
  - the stars, faint where a filter leaves them out and dim where they have no Play;
  - century contours (per century, a smoothed 64 by 64 count drawn where it encloses about 70% of its pieces);
  - at most four lean-in notes (counts of a tag or source and of its pieces near its densest spot), kept 32 px
    clear of the header, the key, the survey line and the drawer;
  - the survey line (search, which also takes "1880s", "1880-1889" or "1880"; a per-year ruler 1500-1909 with
    brass handles and From/To year fields; the count "N of 15,044 in this filter");
  - the facets (Repertoire, Region, Source popovers; Can be heard), Map/List and In/Out/Reset.

  The cloud is fitted beside or under the header, whichever is larger. A star plays its incipit on hover, after a
  first click; a click opens the drawer and plays the piece. The drawer is a sheet on its era's paper (era by year)
  with the plate (title in the era's face, the first four bars engraved), the ring and a strip, the form fingerprint
  (bar against bar, from the notes and bars), the credit line and "Show on the map". A withheld piece shows a blind
  plate and "Score kept off the public site: <reason>". Below the sky, on the site paper: timeline, ingredients
  (led by the first pick that can be heard) and about. Fonts: Newsreader, IBM Plex Mono and the era faces
  (web/fonts/atlas/, OFL-1.1, from the design lane). Titles that arrive as collection paths read as titles
  ("Traumbild (2 Lieder, Op.28, no. 1)").
- **Notes for Play and hover** come from the build: Verovio's own MIDI of each published MEI (`atlas.midi_notes`,
  onsets within 2 ms of the timemap; bars from the timemap), cached in `.cache/notes/` and published as
  `notes/<k>.js` (about 160 kB files) and `incipit/<k>.js` (first 8 s, per 1,000 pieces). Only for pieces whose score
  is published; `site.verify` checks.
- **Can be heard** (usability run 2026-11-24, task 2). Every piece carries a `play` flag: its score, and so its sound,
  is published in this build (`mei/kept.json`, written by `pack_mei`; in a public build, open pieces that engraved).
  A "Can be heard" facet, on by default, keeps the map, timeline, count and list to those pieces; the count says how
  many more the other filters hold, and turning the facet off lists them. The list shows ● or ○ on every row, sorts
  by year and within a year puts playable pieces first (a licence fact, not a judgement), then takes the first 400.
  A withheld piece's drawer says "No Play", the reason (research-only, non-commercial, licence not confirmed, or a
  licence text that reads restricted), the licence verbatim and a link to the source. Ingredient picks keep their
  seeded rule; a pick that cannot play shows ○ instead of ▶. `site.verify` fails if a ● and a published score differ.
- **Loading** (same date, finding 5). The page loads `atlas-index.js` (meta, text and the columns the map, list and
  filters need, gzip+base64; no ids) and, when a drawer opens, that piece's `detail/<k>.js` (1,000 pieces each: id,
  year source, key, metre, voices, notes, licence text). `atlas-data.js` keeps the whole data in its old form
  (`window.__ATLAS`, now with `play`) for the hero and design tools that read it; the page never loads it. Measure
  with `node tools/atlas-load.mjs <chrome> <base url> [desktop]` against `python3 -I tools/serve_range.py DIR PORT`
  (the design lane's mid-phone profile, no gzip). Once the list is drawn, the page fetches Verovio (about 7 MB) at idle
  and low priority, so a first Play need not wait for it. It skips this when the browser asks to save data or reports
  a 2G connection.
- **Never read**: eval's outputs or feature tables, detector output, classifier scores or model output.
  `atlas.check_inputs` refuses such paths, and the descriptor import refuses to run if a detector, theory,
  classifier, stats or report module comes in with it (tested).
- **Renderer note** (2026-11-24, `scripts/check_renderer.py`): tinysoundfont 0.3.7 plays MuseScore_General's piano
  wrongly. Velocities 71–100 come out about 20 dB down at C4, and the treble is 25–35 dB too quiet at every
  velocity. The atlas, the panel and the judge-2 renders therefore use fluidsynth 2.6.0 (v2 Amendment 3, 2026-11-24).

### The public site (`studio site --public`)

```bash
uv run studio site --public --out out-public                        # home, public atlas, showcase + public-build.json
uv run studio site --public --model-samples none --out out-public   # the same without the phase-one samples
uv run studio site --public --with-model-samples --model-from out   # also the other model pages under model-samples/
```

**Building the public site from a clean checkout or an archive.** git does not carry every input. The build checks
each one before it writes anything; if any is missing it stops and lists each missing path with how to get it
(`site.required_inputs`). The inputs:

- `out/atlas/.cache/mei`: the private atlas's engraving cache (`uv run studio atlas`, the private build).
- `tools/node_modules/` (`cd tools && npm ci`): Verovio's JS toolkit (`verovio/dist/verovio-toolkit-wasm.js`), and
  `playwright-core` for the home thumbnails.
- `soundfonts/`: the SoundFont (`bash scripts/fetch-soundfont.sh`).
- `sources/raw/`: the downloaded scores that showcase records point at (`path` in `showcase/showcase.jsonl`).
- Outside the repository:
  - the data build's `train.jsonl` and `manifest.json`;
  - the evaluation code (descriptors);
  - the three evaluation reports for the results story;
  - the phase-one samples run (`--samples-run`).
- `.browsers/` (the headless Chromium, or `STUDIO_CHROME`) and `node`: the home thumbnails, and the browser checks in `tools/`.

`public-build.json` records `git` and `git_clean` only when `studio/` sits in its own repository, the one that tracks
this code. A tree with no `.git` of its own records `"git": "unknown"` and `"git_clean": false`, and never takes the
sha of a parent folder's repository. To build an archive with provenance, stamp it yourself or build from a checkout.

- **Phase-one samples are public by default** (owner decision 2026-11-24, relayed by the director). The showcase, the
  Experiment landing, carries the ten past the 1909 line as "What the model made": the first ten by sample_id of the
  main1909 arm A seed 0 run (`--samples-run`, default the model lane's `runs/gen-v1.4.2-main1909-A-s0`; any other
  run is refused). Each card reads "Sample k of 10" and "Research output · one of ten · not picked for quality" (the
  release fails any model-sample page without "research output", `scrub.yaml` `model_output.label`). Each opens to
  its score and audio and compares, by a fixed rule, with the showcase's latest piece before the line (Solace, 1909).
  The page's `#made` scrolls to the section (for the home page's after-world). The panel's note gives the full label
  (research output, phase one, arm A, training seed 0, best checkpoint (step 788), temperature 1, no prompt, the
  first ten by sample_id as the pre-registration fixes, not picked for quality), and its text links the release's
  DATA_LICENSES caveat ("Model samples on the site", at the published repository) and `model-samples/phase-one/`:
  the ten on one page, under the release's model-output group, with the label as a banner and on every card.
- The ten are on the showcase page itself, which the release does not gate by path. An export with
  `--no-model-samples` must therefore use a studio tree built with `--model-samples none`.
- `public-build.json` lists them under `model_samples` (state, decision, label, run, ids, `kind: generated`), not
  under `pieces`: they have no source licence class. `verify()` checks the showcase holds exactly the open pieces
  plus those ids.
- **The phase-one results story** (`story/`, director 2026-11-24: phase one is final) is built from the eval lane's
  three phase-one reports (main1909, calib1890, control; `site.STORY_REPORTS`), the data build's manifest and the
  model runs' training curves, linked to the showcase and not to the pools (not public). Every example sample is
  labelled by the list it is first named in: "Research output · one of the first ten by sample_id · not picked for
  quality" or "Research output · chosen by detector score (hindsight), not by ear". Report paths are made
  repository-relative. The build refuses a story whose `results_status` is not final (a missing report, or a report
  whose own status line begins "NOT"), and `verify()` refuses one that carries a pending marker ("Generated music;
  analysis pending", the v2 kicker), an unlabelled sample, a corpus piece, or ids that differ from
  `public-build.json` `results_story`. `--no-story` leaves it out. The v2 story and the pools stay out until their
  reports are final.
- **The Experiment landing** (`experiment/index.html`, design spec 3.1 section 6; `studio.experiment`), written from
  the same tree's atlas data and showcase index. Six screens:
  1. The question over the corpus's stars (year across, length up). The vermilion double bar starts under the question
     and runs as the page's spine, with "Hear what the model wrote ↓" in the empty night right of it.
  2. The cutoff: the corpus by decade.
  3. The four rules, as a roll punched from Solace's opening twelve bars.
  4. The ten samples as roll ends 01 to 10, in sample_id order. One is open at a time; ← and → or a click step
     through them ("Sample 3 of 10"). Then the side by side: a real piece (Solace by default, any open showcase piece
     on choice) beside the open sample, each as notation, pitch against time and sound, on one 16 s clock with the
     same light in both. The real piece's voices take their colour only at the light; the model's notes stay
     vermilion.
  5. Where it stands (below).
  6. Three ways on: the showcase, Compare, and the research notes (the story).
- **Where it stands** (owner 2026-11-26 via the director: build in public; `studio.stages`, text in
  `site/stages.json`): phase one complete and final, v2 running, Experiment C pre-registered and queued, one block
  with the same words on the Experiment landing (screen 5), the showcase's story landing (after the samples) and the
  results story (chapter 9, "What comes next"; `studio story --stages`). The words are the writeup lane's public status
  text (`writeup/public/STATUS.md` on main), quoted or condensed; v2's `now` is a dated one-liner to update from its
  current line. `stages.check` refuses the release's held-results strings, a link to model output or a results file,
  and a v2 or Experiment C stage marked complete; `site.verify_stages` fails a build whose three pages lack the block.
  The block records the sha256 of the writeup lane's `writeup/public/STATUS.md` it was written from (`_status`):
  `stages.check` fails with "STATUS changed: re-read and update" when main's file differs (read with `git show main:`),
  and `verify_stages` fails a tree where main's STATUS.md cannot be read.
  No v2 or Experiment C samples, scores or outputs go on any page.

  Scores, notes and audio are read at run time from the showcase's own files (`showcase/` in the assembled site, where
  the release moves it under `experiment/`, else `../showcase/`), so nothing is copied. Links the page builds follow
  the folder it found. It is not written when the showcase holds no samples (`--model-samples none`). `verify()`
  checks that its samples are exactly public-build.json's, labelled. Check it with
  `node tools/ex-check.mjs <chrome> <base url> [desktop|720|phone] [shots]`.
- **Width and home links** (director 2026-11-26: the results story was 483 px wide on a 390 phone through every gate,
  and the home's Experiment C card pointed at a page that does not exist). `tools/qa-regress.mjs` runs W-WIDTH
  (`tools/width.mjs`, after the course's Q-WIDTH) on every public studio page at 1440, 390 and 320 with folds open:
  - nothing past the screen edge outside a sideways scroller; clipped decoration is allowed, clipped text is not;
  - no grid or flex item wider than its container;
  - no table wider than its wrapper, or with rows its wrapper or its own clip hides (a table must fit a phone: the
    story's wide tables read as one labelled block per row there, `.st-rowcards`);
  - no unbreakable text running past the edge.

  H-LINKS opens every home card that is a link and finds its page and its #anchor. `site.verify()` checks the same
  links statically (`home.card_links`). `tests/test_width.py` holds a fixture for each case.
- **The results story's gate** (design's gate on 1badd15, the story's first; 2026-11-26). qa-regress, on every public
  studio page in both themes: SD1 score thumbnails 3:1 (`tools/ink.mjs`); SM2/SM3/SM9 the sample label, the story's
  links and the verdict badges 4.5:1, the play discs 3:1. W-WIDTH also walks every piece view (`#/p/<id>`) and a
  compare view of the story and the showcase (SM7, SM8: nothing past the screen, the player on it) and checks figure
  text at 9 px or more where a figure is not in a sideways scroller (SM6). At 1440 on the story: SM1 (the charter,
  prompt categories, calibration targets, hypotheses and freeze manifests are in the page; `site.build_story` refuses
  a story without them, and `cli._repo_root` reads the tree itself where there is no git), SM4 (no prompt caption meets
  the notation; `tools/piece.mjs`), SM5 (a short sample's time never passes its total: the player's length is the
  longer of the score and the audio), and a sample whose score asks for a pitch no notation writes
  (`engrave.unwritable`: an octave outside MEI's 0-9) shows its text and the reason, computed from the score, and keeps
  its audio. A piece the reader could not engrave gives its reason in words (`page.plain_error`), never the exception.
  Also on every public page and theme: a sweep of every text (4.5:1, 3:1 large or a lone symbol) and figure mark
  (3:1), each measured against the ground painted under it, a screen at a time, animations settled (`contrastSweep`);
  figure labels never overlap (SM13); no text cut by a box that hides its overflow (SM15, an ellipsis or a visually
  hidden header excepted); at 390 and 320 the story's chapter bar marks the chapter in view and shows its chip (SM11);
  each hypothesis plot sits on a fixed, printed scale (SM12: shares on ±1, their whole range; H2 on a symmetric-log axis
  to ±100 syncopations per bar, "log scale" on its card), with each estimate and interval printed beside its mark.
  `tests/test_gate_tools.py`, `tests/test_story_gate2.py`, `tests/test_story_nogit.py` (the story built from a
  git-archive copy).
- **Notehead spacing on the strips** (course QA, design's hunt of course 15493d1: on ch 4 at 390 px the Nachtmusik's
  repeated notes merged into one smear). The guide's and the kit's staff strips show 9 s, except where that would put
  two noteheads that could touch (a third or less apart, at different onsets) under 11 px apart (`NOTE_PX`): there the
  strip spreads the passage and moves faster through it (`stripMap` in modules.js; drag and click follow the same
  map). qa-regress NH (`tools/heads.mjs`) moves every visible guide through its whole recording, 400 ms at a time, and
  fails a strip where two heads whose boxes overlap in height stand under 11 px apart (heads of one chord are not
  compared). `tests/test_heads.py`.
- `--model-samples none` keeps the earlier state: no sample, and the text says the model's pieces are not on the public
  site. Any `model-samples/` an earlier build left is removed on every build.
- `--with-model-samples` still copies the story, pools, preview, progress and v2 pages under `model-samples/` (the
  release's `--with model-samples` group) and links the panel to the pools page's arm A tab; it refuses pages over
  10 MB or holding an absolute path.

### The listening panel (`studio panel`, S6; paused)

One static page per rater for the double-blind panel (v2 plan section 6; PREREGISTRATION S6). Run from `studio/`:

```bash
E=<eval worktree>/runs; D=<data worktree>/data/build/v1.4.2
uv run studio panel --report phase1:main1909=$E/report-v1.4.2-main1909 --report phase1:calib1890=$E/report-v1.4.2-calib1890 \
  --ngram phase1:main1909=$E --ngram phase1:calib1890=$E --placeholders v2:main1909,calib1890 --anchors-pre $D/test.jsonl --anchors-post $D/eval_only/reference_post1911.jsonl
```

- **Excerpts.** Per confirmatory arm (phase one A, B, C; v2 A, B, C, E, E0), the report's own unselected list
  (`examples.arms[arm].first_by_id`), in its order. Every model pool is checked against eval's freeze manifest
  first. Anchors are the first `--anchors-n` (15) by sha256(seed:id) among held-out test pieces dated <= 1909 and
  among eval-only references dated 1912-1935 (these double as the early-jazz foils), counting only pieces whose whole
  score lasts at least 30 s at the panel tempo (`--anchor-min-s`; a length rule, not a content rule, stated in
  key.json `anchor_rule`): no content criterion. key.json gives every excerpt's `played_s` (seconds of music played)
  for use as a covariate. `--ngram
  PHASE:EXP=RUNS_DIR` adds the order-4 n-gram baseline as its own stratum: its unprompted pools pooled over seeds,
  the first 10 by (sample_id, run), freeze-checked. `--placeholders` stands in fixture pieces for
  pools that do not exist yet and marks the build "Test build: not for participants".
- **Hard rule.** A path naming a pilot pool is refused, and arm E/E0 runs must carry the generation given by
  `--final-generation`; intermediate generations are refused before any file is read.
- **Sound** (REPORT.md section 6, renderer per v2 Amendment 3). fluidsynth 2.6.0 with MuseScore_General.sf2 from the Hugging Face
  mirror (MuScriptor/assets @ 61787c70, MIT; `bash scripts/fetch-soundfont.sh --panel`; sha-256 in the key; the build
  stops if it is missing, it is never substituted), one piano (GM 0), one velocity (80), no reverb or chorus, tempo marks removed and one tempo for all (quarter = 100), mono, loudness-normalised (-20 LUFS), the
  first 30 s with a 2 s fade when cut. A prompted sample (arm B) starts at its first generated bar.
- **Design.** Raters = max(20, ceil(N x 6 / 40)). Passes over all excerpts (strata interleaved, order within each
  stratum re-drawn per pass) are cut into blocks of 40; a block never repeats an excerpt. Every excerpt is rated
  floor or ceil(R x 40 / N) times; each rater's play order is shuffled on its own seed.
- **Blinding.** Excerpts and audio files carry random 5-letter codes only. Each rater bundle holds only that rater's
  audio. The page names no project, goal, period or style; the build fails if a page contains any word on
  `panel.FORBIDDEN`. The page fetches nothing (CSP `default-src 'none'`).
- **Output** (`out/panel/`): `raters/Rnn/` (+ `.zip`) to send, `assignment.json`, `audio/`, and `key.json`
  (analyst only: code to source, parameters, design, excerpts that could not be rendered and why).
- **Answers.** The page keeps answers in the browser (localStorage) and saves `answers-Rnn.json`: per piece the
  year, the free text, plays, seconds heard; at the end "What do you think this study was about?". Merge them:
  `uv run studio panel-collect answers-*.json --key out/panel/key.json --out ratings.csv`.
- **Check a bundle** in headless Chromium (no network, every file plays, answers survive a reload and save):
  `cd tools && node panel-check.mjs ../out/panel/raters/R01/index.html ../out/shots/panel`.

## Using the pages

- **Space**: play or pause. **← / →**: back or forward 5 s. **Home**: back to the start.
- Click a note in the score or the piano roll to jump there. Drag the minimap in the bottom bar to scrub (the tip
  shows the time and bar number).
- Tempo 0.5× to 1.25× keeps pitch. **Sound** switches between renderings when a piece has several. **Follow** turns
  automatic score scrolling on or off (scrolling the score by hand pauses it for a few seconds).
- The theme toggle in the header switches light and dark and is remembered.

## How it works

```
score file ──load.py──▶ MusicXML / kern / MEI ──engrave.py (Verovio)──▶ SVG + timemap + MIDI pitches
                         (ABC and MIDI go through music21;                      │
                          interleaved ABC is first split into voice blocks)     ▼
                                                notes [id, on_ms, off_ms, pitch, staff]
                                                     │                          │
                                       synth.py (FluidSynth or tinysoundfont,     │
                                       small synthetic hall, ffmpeg loudnorm,   │
                                       Opus 48 kb/s)                            │
                                                     ▼                          ▼
                                     page.py: one HTML file = fonts + app.css + app.js + index JSON
                                              + per-piece gzip/base64 payload + base64 audio
```

- One clock: the audio is synthesized from the same note list the page highlights, so they cannot drift.
  Verovio's timemap plays repeats and endings, so repeated passages sound and light up again.
- The score is one tall Verovio page (Leipzig font) scaled to the panel. Ink follows the theme (sepia on paper,
  cream on dark). The current bar gets a soft band, sounding notes turn crimson (light) or gold (dark), and the
  score scrolls one system at a time.
- Galleries decode a piece only when it is opened (gzip via `DecompressionStream`), so a dozen pieces stay about
  1.5 MB each, mostly audio.
- Synthesized instruments stand in for voices; lyrics, when the encoding has them, are engraved but not sung.
- Piece pages show a falling-note roll that drops onto an animated keyboard in the piece's own range: keys go
  down and light in the staff's colour. The keyboard idea comes from showtime (github.com/FavioVazquez/showtime, MIT)'s piano mechanism.
- Light pages load a piece's score and notes only when it is opened, and stream its audio from a file only when it
  plays. In single-file pages the app script comes before the data blobs, so the page still paints before they
  are parsed.
- `prefers-reduced-motion` turns off animation, smooth scrolling and transitions. The layout holds at 390 px
  width.

## Development

```bash
uv run pytest -q                         # smoke tests (input paths, repeats, page build)
cd tools && npm install                  # playwright-core from npm (dev only)
PLAYWRIGHT_BROWSERS_PATH=../.browsers node node_modules/playwright-core/cli.js install chromium-headless-shell  # sandbox off
node tools/shot.mjs out/showcase/index.html shot.png [--theme dark] [--hash /p/<id>] [--eval "studio.player.play()"] [--full]
```

`shot.mjs` prints any page errors. The Python Playwright package does not work on this box: its bundled Node needs
`libatomic`, which is missing.

## Provenance and licenses

- Verovio 6.4.1 (RISM Digital Center, Switzerland; LGPL-3.0), engraving. FluidSynth 2.6 (system package, LGPL-2.1, Peter Hanappe et al.), synthesis. tinysoundfont 0.3.7 (Nathan Whitehead, MIT;
  wraps TinySoundFont by Bernhard Schelling, Switzerland), synthesis. music21 10.5.2 (BSD-3-Clause, Cuthbert et
  al., US), ABC and MIDI import and the showcase encodings.
- SoundFonts (not committed): GeneralUser GS 2.0.3 (S. Christian Collins, US; GeneralUser GS License v2.0) and
  FluidR3Mono (Frank Wen; MIT, from the MuseScore repository). Pins are in `scripts/fetch-soundfont.sh`. They are
  instrument samples, not music, and never touch the corpus.
- Atlas: umap-learn 0.5.11 (BSD-3-Clause, Leland McInnes et al., Tutte Institute, Canada), pyarrow (Apache-2.0),
  Verovio JS toolkit 6.4.1 (npm `verovio`, LGPL-3.0, RISM Digital Center, Switzerland).
- Fonts: Fraunces, Inter and JetBrains Mono (SIL OFL 1.1; license texts in `src/studio/web/fonts/`).
- Design tokens (palette, type pairing, radii), the single-file export approach and the sample-accurate
  tinysoundfont loop are adapted from the owner's open-source showtime (github.com/FavioVazquez/showtime, MIT). Each file names the source file it
  adapted. No music, catalogs or audio from showtime are used.
- Extra showcase sources (`scripts/fetch-sources.sh`): Mutopia Project (public domain): Sousa, *The Stars and
  Stripes Forever* (John Church edition, 1897) and Joplin, *Solace* (1909). Both are read from Mutopia's LilyPond
  sources by `studio.lily` (python-ly's LilyPond-to-MusicXML export dropped first and second endings, and Mutopia's
  MIDI carries no spelling: it gave Sousa 362 G-sharps and 134 C-sharps where the print has A-flats and D-flats). Joplin, *Maple Leaf Rag* (Mutopia no. 23, typeset by Chris Sawer from a reproduction of the
  1899 Stark edition, public domain) is engraved from Mutopia's LilyPond source by `studio.lily`, a small reader
  for plain piano engravings: it keeps the source's spelling (A-flat, F-flat, C-flat, which a MIDI cannot carry),
  the pickup bar and every bar check, and writes the repeats out as LilyPond's MIDI plays them. Checked note for
  note against Mutopia's `maple.mid`: all 2,566 sounding notes agree in onset and pitch. It replaces the music21
  corpus encoding, which states no licence. The reader also takes `\include` files (Solace is seven), music
  variables, two-voice passages (`<< { } \\ { } >>`, ties held per named voice as LilyPond does), grace notes and
  tuplets. Checked against Mutopia's MIDI as sets of (onset, pitch): Solace 2,134 notes and 30 grace notes, Sousa
  2,507 and 2, with nothing missing or extra (a note two voices strike together sounds once in LilyPond's MIDI;
  grace notes are matched by pitch within a beat).
- Monteverdi, *T’amo mia vita*, SV 104 (Mutopia labels it SV 105) (Book 5, 1605): Mutopia no. 1772, typeset by Björn Sothmann from Amadino's
  1608 reprint, **CC BY-SA 3.0**. Read by `studio.lily` with its five lyric lines underlaid (each voice's syllable
  count must equal its sung notes); all 751 notes agree with Mutopia's MIDI (751 attacks counted per voice; 573 distinct
  (onset, pitch) once the 178 doublings, mostly the continuo under the Basso, are merged; Verovio draws 774 note heads,
  the 751 plus tied continuations, identical before and after the f70cfe8 reader rewrite). Its page states the licence and the
  typesetter, and the engraving and audio derived from it are shared under the same licence (the record's `license`
  text, copied verbatim into `public-build.json`). The music21 corpus's *La giovinetta pianta* stays in the private
  showcase only (its encoding states no licence). *Roll, Jordan, Roll* is transcribed into ABC from Marcus Brinkmann's 2007 LilyPond edition of
  *Slave Songs of the United States* (CC BY-SA 2.0+), in `showcase/scores/`.
- Gottschalk, *Le Bananier*, Op. 5 (c. 1845–46): `showcase/scores/le-bananier-opening.abc` is our note-for-note
  transcription of the opening section (bars 1–13). We read it from Robin Schreiber's 2018 re-engraving on IMSLP
  (#511507, CC0 1.0), which the owner downloaded on 2026-11-21; the PDF's sha256 is in the file and in
  `showcase.jsonl`. The PDF is not committed and the build does not need it. Showcase material only, never training
  data.
- The other showcase encodings come from music21's bundled corpus. Each record carries its encoder and license where the
  file states one. See `showcase/showcase.jsonl` for the dates, their sources and the caveats (for example, the
  source edition of the *Lift Every Voice and Sing* encoding is not stated).
