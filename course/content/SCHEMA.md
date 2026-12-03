# How a chapter is written (content schema, course lane, 2026-11-24)

A chapter is data plus prose in `course/content/<slug>/`; `course/src/course/build.py` turns it into
`course/out/<slug>/index.html`. The pilot, `content/ragtime-to-jazz/`, is the worked example of every field below.
The course plan (goals, concepts, key works per chapter) is `course/MAP.md`; the rules there are binding.

## Files of a chapter

| File | What |
|---|---|
| `content/<slug>/text.md` | The prose, in blocks (see below). Canonical copy of every sentence on the page except listening moments, instrument texts, timeline cards and glossary entries |
| `content/<slug>/chapter.json` | Everything else: page fields, tracks with measured listening moments, demos, instruments, timeline, sources, glossary |
| `content/<slug>/ensemble.py` | Optional: the explorer's playable ensemble piece (see "Instrument explorer") |
| `content/<slug>/claims.md` | Every factual claim on the page, one per line, with the source id(s) that support it. The fact-checker works from this |
| `content/<slug>/MEASURE.md` | How each listening-moment time was measured (method, numbers), one entry per track |
| `scripts/media/<slug>.tsv` | The chapter's downloads (recordings, images, scores), one row each, same columns as `scripts/recordings.tsv` |

## text.md

Blocks start with a line `@@ <id>`. Inside a block: paragraphs, `### ` headings, `**bold**`, `*italic*`, citations
`[[source-id]]` or `[[id1,id2]]` (ids from chapter.json `sources`), and figure lines
`![alt text](img:<media id> "caption")` (a block of only figure lines becomes a figure column beside the prose).
Required blocks: `hero` (one or two short paragraphs: the chapter's world), `story-intro`, `story-1` ... `story-N`
(scenes, each starting with `### N. Title`; 3 to 6 scenes), `listen-intro`, `band-intro` (if there is an explorer),
`meanwhile-intro`, and one block per demo, bridge and deeper item named in chapter.json.

### Teaching tokens (TEACHING.md rules; the build checks them)

Sound, visuals and tasks live inside the scenes. Tokens in `{{ }}`; a token alone on its line is a block, a `hear`
token may also sit inside a sentence. TRACK is a track id from chapter.json; times are seconds in the track as
played (the guide's clock); `demo-NAME` is a demo variant's name (`demo-duple`, `demo-major`).

- `{{hear TRACK 12.5-20 | the band crashes in}}`: a button that plays that span (3-15 s, comparisons 5-15 s; fades; one
  sound at a time).
  `{{hear demo-NAME | label}}` plays a demo whole. Never autoplays.
  `{{hear ch:SLUG/TRACK 10-22 | label}}` plays another chapter's record (times on that chapter's guide clock); while
  that chapter is not built the label shows as text with no sound. A `{{visual}}` takes the same `ch:SLUG/TRACK` ref
  (form, wave; contour when that record has a synced score; beats where its measured downbeats cover the span); while
  that chapter is not built the aid shows its listening target only.
  A `hear` ends its sentence ("Hear it again: {{hear ...}}") or stands on its own line; never mid-clause (checked).
- `{{ask Two steps or three? | Two: LEFT-right ...}}`: a question; its answer stays hidden until the hear clip just
  before it has played through, or the reader presses Show. Use right after a `hear` (the scene's Decide step).
- `{{choose Which comes back? | the first tune* | a new tune | The first tune returns at 0:41 ...}}`: buttons, the
  starred one is right, the last part is the feedback (names something specific; nothing is scored).
- `{{visual KIND ARGS | Listen for: the big dots | They fall every two beats: LEFT-right}}`: the scene's visual aid,
  tied to the hear clip just before it (lights up while it plays). The first part after `|` is the listening target,
  shown above the aid (required); the second is the answer, shown once the clip has played (design spec 3.4). KIND:
  - `beats demo-NAME` or `beats TRACK 5.3-15.8 group=2`: dots for the beats in groups, the ONE larger, lit on each
    beat (demo tempo exact; a track's beats from its measured downbeats, quiz targets or `beats` in chapter.json);
  - `contour demo-NAME` or `contour TRACK 0-12 [staff=1]` (a track with a synced score; staff=1 the top staff only):
    the tune's shape as a line, lit as it plays;
  - `form TRACK` or `form TRACK 0-60`: the strains and sections as coloured blocks that fill as the music passes;
  - `wave TRACK 0-20 @5.3:band in @9.6:first ONE`: the waveform with marked moments;
  - `ab demo-A demo-B`: a before / after toggle (same start, same loudness, labels name the changed thing).
  - `spot TRACK 5.3-15.8 group=2`: the studio's SpotIt: the reader taps each ONE and sees the taps against the
    measured downbeats (an interactive aid).
- `{{demo ID}}`: the chapter.json demo pair's widget, inside the scene.

Cadence (design spec 3.4 §10.3, checked): a visual aid in every scene; an interactive aid (`ab`, `demo`) in at least
one scene in three; never more than about 150 words (two screens) without something to hear, see or do.

Folds: side history that would interrupt a scene's listening goes in a fold, on its own lines:
`:::more Who made the first records` ... `:::`. It stays on the page, closed; check-teaching does not count it in a
scene's word runs.

Blocks: `@@ how-it-works` (chapter 0 only: how a chapter works and how to use the player), `@@ think-aloud` (once per
chapter: a listener's thoughts over one record, with `hear` tokens), `@@ now-you-can-hear` (every chapter: exactly
three `- ` items, each with a `hear` token or a link to where on the page it was heard). Figure captions end with a
"Look at ..." sentence saying what to look at.

Voice: plain, concrete, about the music; short sentences; the reader is curious and not a musician. Feel first, then
name the cause. No present-day framing, no demographic threads: people appear where their music and role put them.

## chapter.json

```jsonc
{
  "id": "<slug>", "number": 12,
  "page": {
    "title": "The blues and <em>the first jazz age</em>",   // <em> marks the accent words
    "span": [1912, 1925], "kicker": "1912–1925",
    "description": "one sentence for search engines",
    "promise": "one sentence for the course index: what you will be able to hear",
    "hero": {"img": "<media id>", "alt": "...", "caption": "html, with the source"},
    "stats": [[4, "guided recordings, 1914–1925"], [9, "instruments to play"]],
    "era_line": [{"year": 1914, "label": "St. Louis Blues", "pos": 18}],   // pos: % along the span; at least 10
                                        // events, no gap over 15% of the span (min 3 years); each a checked fact
    "story_heading": "Five scenes, thirteen years",
    "listen_heading": "Four records, 1920–1925",
    "ideas_heading": "Blue notes, the twelve bars and swing",
    "ideas_intro": "one or two sentences (plain text)",
    "band_heading": "Play a jazz band of 1923",
    "meanwhile_heading": "The same years, elsewhere"
  },
  "tracks": [ ... ],            // 3 to 6 guided recordings, see below (6 allowed since 2026-11-27)
  "demos": [ ... ],             // 2 or 3 concept demos, see below
  "band": { ... },              // optional instrument explorer, see below
  "turning_points": [{"year": 1920, "title": "...", "text": "html with [[cites]]"}],   // 2 to 4
  "deeper": [{"title": "...", "block": "<text.md block id>"}],                       // collapsed by default
  "key_works": [{"work": "...", "who": "...", "year": "...", "note": "why hear it next"}],
  "bridges": [{"kicker": "Bridge · 1923", "title": "...", "block": "<text.md block id>"}],  // 2 or 3
  "meanwhile_from": 1912, "meanwhile_to": 1925,
  "meanwhile_lanes": [{"id": "music", "label": "Music"}, {"id": "painting", "label": "Painting"},
                      {"id": "literature", "label": "Literature"}, {"id": "invention", "label": "Invention"}],
  "meanwhile": [{"id": "...", "lane": "painting", "year": 1913, "when": "optional display date", "title": "html",
                 "text": "one or two sentences with [[cites]]", "img": "<media id, optional>", "alt": "...",
                 "bridge": false}],   // 15 to 25 items across the lanes
  // A Meanwhile card may play one clip: "hear": "<track id> A-B" (a clip of this chapter's own track) or, for a work
  // the chapter has no track for, "real": {"source": "<media id>", "start": s, "end": s, "label": "..."} (course.build
  // cuts media/mw-<id>.mp3, 3-15 s, plain gain; the source needs a SOURCES row with a publishable licence and a creator,
  // and the card shows "Sound: <creator>, <licence>."; check-gate screens it and check-credits checks licence, credit
  // and label). Not both on one card (director, 2026-11-27: chapter 10's Jeux d'eau).
  "glossary": [{"term": "...", "html": "one-sentence definition"}],   // 8 to 15 terms
  "sources": [{"id": "brit-blues", "text": "Britannica, \"Blues\".", "url": "https://..."}]
}
```

### Page fields for the cover (optional, design spec 3)

The page's cover is the chapter's world, chosen from `page.span[0]` (I up to 1650, II up to 1750, III up to 1820,
IV up to 1880, V after; chapter 0 sits on the site paper, a chapter starting in 1925 or later on the night sky). The
title splits into two lines at its `<em>`. A chapter whose span crosses 1909 gets the vermilion double bar on its strip.

```jsonc
"music_by": "Scott Joplin, James Reese Europe, W. C. Handy and the Original Dixieland Jass Band",  // the cover's credit line
"roundel": {"img": "<media id>", "alt": "...", "caption": "Scott Joplin, published in 1907"},  // portrait in a roundel; without it the cover shows `hero`
"play_label": "Play the Maple Leaf Rag",   // the cover's first action (plays track 1); default "Play <title of track 1>"
"go_label": "Begin the story",            // the first action of a chapter without tracks
"span_text": "After 1925"                 // the header's centre line, when the span reads badly (default "1895 to 1917")
```

The strip under the cover belongs to track 1, the record the cover's Play plays: with a synced score (`score` or
`render`) it carries that score and its light follows it; without one it keeps its staff and era band, draws no notes
(never notes that are not sounding), and its light crosses the strip on the record's own clock (director 2026-11-30;
Q-HEADSTRIP). A sky chapter (1925 on) has no strip. `era_line`
gives the years under it. Story scenes come from the `### N. Title` headings and become the scene rail (`#scene-N`).
Each source is set as a sidenote beside the paragraph that first cites it.

### Tracks (the listening guide)

```jsonc
{
  "id": "crazy-blues", "source": "<media id of the recording>",
  "title": "Crazy Blues", "performer": "Mamie Smith and her Jazz Hounds", "year": "1920",
  "composer": "Perry Bradford", "composed": "1920",
  "start": 0.0, "end": null,          // optional excerpt window in seconds of the raw file
  "loudness_exception": "why",      // rare: a click inside needed music stops plain gain short of -23 LUFS (build reports it)
  "gate_exception": {"reason": "why this record stays", "owner_heard": "2026-11-25"},  // rare: see below
  "lede": "two sentences: what this record is and why it matters [[cites]]",
  "rec": "credit line: performer, label and number, matrix, recording date, archive, licence",
  "sections": [{"k": "i", "label": "Introduction", "short": "intro", "t0": 0.0, "t1": 7.9},
               {"k": "A", "label": "Chorus 1", "t0": 7.9, "t1": 41.2}],
  "cues": [{"t": 12.4, "title": "short, what to hear", "text": "what to hear and when, one or two sentences [[cites]]"}],
  "quiz": {"prompt_html": "...", "targets": [80000, 97960], "tolerance_ms": 600, "label": "Tap at a break"}  // optional
}
```

**How many tracks** (director, 2026-11-27). A chapter has 3 to 6 guided tracks (it was 3 to 5 until chapter 9 needed
a sixth, a render of La paloma that its first scene plays). The context chapter, what-came-after, has none: it plays the
other chapters' records. `scripts/check-tracks.py` fails any other chapter outside 3 to 6.

**Rendered tracks.** Where no suitable public-domain or CC0 recording exists (common before 1900), a guided track
can be our own render of an open score, with the engraved score lit note by note. List the score in the media list
(kind `score`, e.g. a Mutopia `.ly`, `.mid` or MusicXML file; open in the US and the EU, see "Media"), download it,
then render it (whole piece; use `start`/`end` to excerpt):
`STUDIO=<studio checkout> bash course/scripts/render-score.sh course/assets/raw/<host>/<id>.<ext> <slug> <track id> [--reverb room] [--tempo-bpm N] [--instrument NAME]`.
It writes `course/work/<slug>/<track id>/index/` (audio-0.ogg, score.svg, notes.json). In chapter.json give the track
`"render": "work/<slug>/<track id>"` and `"source": "<score media id>"`; its listening-moment times come straight
from notes.json (`measures`: [id, bar label, onset ms], so bar 9 starts at its onset), no audio analysis needed.
Prefer real recordings where they exist; label a render plainly in `rec` ("Our render of the Mutopia edition,
General MIDI sounds").

- `gate_exception` (optional): a recording whose built file fails the strict gate bar (hiss above the musical cutoff
  over -42.6 dB, `scripts/check-gate.py`) stays only when the owner has heard it and approved it: `reason` says why
  (e.g. its period sound is the teaching point), `owner_heard` is the date (YYYY-MM-DD). The check prints it as
  EXCEPTION on every run instead of FAIL. A malformed one (no reason, no date) still fails.
- `k` is the form letter: `A`-`E` for strains, choruses or themes, `i` intro, `x` other (interlude, coda, verse).
- Times are seconds in the raw file. **Every time is measured, never guessed** (see "Measuring").
- Every cue names exactly what to hear and when ("at 1:20 the band stops and the clarinet plays alone for two bars").
  Cues follow "cue, listen, name": one thing to listen for, then the name of what was heard. 5 to 10 cues per track.

### Demos ("Hear the ideas")

A demo plays the same idea two ways (one variable changed) with a dot grid of where each melody note falls.

```jsonc
{"id": "blue-note", "title": "Blue notes", "block": "idea-blue-note",
 "pair": [
   {"name": "plain", "label": "Major third", "tempo": 92, "beats": 8, "beat_group": 4, "program": 0,
    "melody": [[0, 0.5, 72, 90], [0.5, 0.5, 76, 90]],     // [beat, length in beats, MIDI pitch, velocity]
    "accomp": [[0, 1, 48, 70]]},                          // optional, not drawn
   {"name": "blue", "label": "Blue third", ...}]}
```

`beat_group` is the beats per bar used to draw strong beats (2 for a march, 3 for a waltz, 4 for a blues). `"show_accents": true` draws a variant's loud melody notes (20 or more above its median velocity) taller in a contour or A/B figure, for a demo about where the accent falls. `"envelope": "struck"` marks a variant played on a struck instrument whose sound dies away (celesta, bells, piano): the demo grid draws its notes as tapering bars, with a legend key, so a demo that changes only the instrument still draws two different figures (QA C15; chapter 10's strings or celesta, 2026-11-27). Both
versions use the same tempo and length. Demos are rendered by the build with General MIDI sounds (MuseScore_General).

### Instrument explorer (optional, where the chapter has an ensemble)

```jsonc
"band": {
  "title": "A jazz band, about 1923", "ensemble": "ensemble.py",
  "instruments": [{"id": "cornet", "name": "Cornet", "family": "brass", "gm_program": 56, "group": "Front line",
                   "range": [52, 82], "range_text": "Sounds about E3 to B♭5", "range_cite": "<source id>",
                   "written": "B-flat instrument: sounds a major second lower than written",   // optional
                   "role": "html: its job in this ensemble [[cite]]", "more": "html: more about it [[cite]]",
                   "img": "<media id>", "img_alt": "...",
                   "real": {"source": "<recording media id>", "start": 24, "end": 44, "label": "Herbert L. Clarke, 1904"}}],
  "presets": [{"label": "Full band", "parts": ["cornet", "clarinet"]}]
}
```

`family` is one of strings, woodwind, brass, percussion, keyboard, voice, plucked. `gm_program` is the General MIDI
program (0-127) or `"drums"`. `ensemble.py` defines `TEMPO` (quarter notes per minute), `BARS`, `BEATS_PER_BAR`,
`CHORDS` (one label per bar) and `parts()` returning `{instrument id: [(beat, length, midi, velocity), ...]}`, one
entry per instrument id, a short original piece in the style (8 to 16 bars), written for the course. `real` is a
10-20 s excerpt of a public-domain recording where the instrument is clearly heard. A clip whose built file fails
the strict gate bar may carry `"gate_exception": {"reason": "...", "owner_heard": "YYYY-MM-DD"}` inside its `real`
object, as a track does (see "Tracks").

## Media (scripts/media/<slug>.tsv)

Tab-separated: `id  kind  title  creator  date  licence  source_page  file_url`, kind `audio`, `image` or `score`.
Ids are lowercase with hyphens, unique across the course (prefix recordings `rec-`, images by subject).

- **Recordings** (owner ruling, 2026-11-25, "option 1"; TEACHING.md "Recordings"):
  - Licences: public domain in the US (published before 1926; say so in the licence text, e.g. "Public domain
    (US: published before 1926)"), or a modern recording under CC0, the Public Domain Mark, CC BY or CC BY-SA. For a
    modern file the licence must come from the rights holder (their own channel or site; on Commons a passed licence
    review or an archive snapshot), quoted with its URL in the row; CC BY-SA follows the release's share-alike rules.
  - Good faith (owner rulings 2026-11-26; TEACHING.md "Recordings"): where the full chain of rights cannot be proven,
    a recording may still be used if dated, archived evidence shows a CC or PD licence published by a plausible rights
    holder (the publisher's own channel or site, an archive, or a broadcaster). The row's licence text says "used in
    good faith" and cites that evidence with dates; the credit is exactly what the licence asks (for CC BY: performers,
    channel or publisher, original URL, licence and link; add "excerpt; plain gain only"); a private evidence note
    (course/work/) keeps the snapshots; and it is one media row, so a one-line change of the track's source swaps it
    back. Not covered: a file whose own source says "all rights reserved", NC or ND; a commercial recording relabelled
    by a third party; a licence from someone with no plausible claim.
  - Which: music before ragtime (chapters 0-7, and an earlier piece borrowed elsewhere) and the instrument explorer's
    clips use clean modern recordings by default; an early record stays only where its period sound is the teaching
    point, the text says so, and it passes the gate bar or the owner has heard it. Ragtime, blues and early jazz keep
    period records, in the cleanest transfer available; a transfer filtered by its archive is allowed (say "transfer
    filtered by its archive").
  - Every recording passes the strict gate bar (hiss above the musical cutoff at or under -42.6 dB;
    `scripts/check-gate.py`, TEACHING.md "Recordings"), or carries a declared `gate_exception` the owner approved by
    ear (reason and date; see "Tracks" and "Instrument explorer").
  - No processing of our own by default: plain gain only. The exception: a method the owner picked by ear, or approved
    as a rule, listed in scripts/processed.tsv and rendered by scripts/process-audio.py into assets/processed/; the use
    points at the processed id, its tag shows where it plays and a track's `rec` says what was done (TEACHING.md
    "Recordings"; Q-PROCESSED, Q-PROCTAG). Since 2026-11-28 the rule covers pre-1925 disc and cylinder transfers whose
    static above the cutoff measures -65 dB or louder (B++A: the denoiser, then a low-pass at 1.15 x the cutoff).
  - A track's quiz may carry `"held": "reason (who, date)"` while its times are disputed: the build does not ship it,
    and check-teaching names it in rule 7's note until the hold is lifted.
  - EFF Open Audio License 1.0 counts as BY-SA-class (director ruling 2026-11-26; licence class OAL): credit as the
    source states it, with the "(O)" notice. The licence asks for attribution in the file's own tags, so for every MP3
    cut from an OAL source (track or explorer clip) the build copies the source's tags into the MP3's ID3 unchanged
    (metadata only; build.py TAGGED), and `scripts/check-tags.py` fails if they differ.
  - Hosts: Wikimedia Commons, Library of Congress (National Jukebox, loc.gov audio), archive.org, Musopen. Record the
    label, issue number, matrix and recording date (or performers, venue and date) in the title or `rec` line.
- **Images**: public domain, CC0, CC BY or CC BY-SA (credit the author for BY). Wikimedia Commons, Library of
  Congress, museum open access (Met, Art Institute of Chicago, National Gallery of Art, Rijksmuseum). No images that
  caricature people (many period sheet-music covers do); prefer the music, instruments, places and people as
  themselves.
- **Scores** (for a synced score in a guide): only if public domain in the US (published before 1931) and in the EU
  (composer died more than 70 years ago). Mutopia (PD or CC) preferred.
- Download with `bash course/scripts/fetch-assets.sh course/scripts/media/<slug>.tsv` (public data hosts: run with
  the sandbox off). It saves `course/assets/raw/<host>/<id>.<ext>` and prints the sha256.

## Measuring listening moments

Run analysis with the course environment, single-threaded and niced:
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 10 uv run --project course python -I your_script.py`. Tools that
worked in the pilot (see `course/README.md`, "How the timings were made", and `course/src/course/align.py`):

- **Beats and bars**: `librosa.beat.beat_track` on the onset envelope (`hop_length=256`, `start_bpm` near the
  heard tempo, `tightness=400`); check the inter-beat interval is steady.
- **Sections**: bar-level chroma (`librosa.feature.chroma_cqt` averaged per bar) and its self-similarity: repeated
  strains or choruses show as off-diagonal stripes; a chorus of a twelve-bar blues is 12 bars.
- **Breaks and stop time**: where the low band (below about 200 Hz) energy drops for one or two bars.
- **Solos and entries**: spectral centroid and band energies (a clarinet's high register, a trombone's slides),
  confirmed against the tracked bars.
- **Pitch** (blue notes, a sung melody): `librosa.pyin` on the vocal or lead band.

Write the method and the numbers for each track into MEASURE.md. If a moment cannot be measured, leave it out.

## Sources and fact-checking

Every historical or theory claim carries a citation. Prefer Library of Congress, Britannica, Grove (via its public
abstracts), National Park Service, Smithsonian, university and museum pages, and scholarly books with page numbers.
List every claim in claims.md as `- claim text [source-id]`. The fact-checker agent checks each against the source
before the chapter is committed; anything it cannot confirm is rewritten or removed.

## Teaching moves

Use the moves in `course/MAP.md` ("Teaching moves") and the project's private notes on how teachers explain music:
ideas only, never quotes, frames or audio.
