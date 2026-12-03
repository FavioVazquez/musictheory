# Shared modules: interface (studio builds the modules, course supplies the data)

Owner of this file and of the modules: the studio lane. Owner of every data file passed to them: the course lane.
Split settled by the director, 2026-11-24. Versions are in each spec's `"schema"` field. A change that only adds
optional fields keeps the version. Anything else bumps it, and the module keeps reading the old version.

Every class the modules set starts with `sm-` (`sm-lg-…` for the guide, `sm-ie-…` for the explorer), so they never
collide with a host page's own classes. Style them through tokens.css, not by targeting module classes.

Both modules ship in one classic script, `modules.js`, which sets `window.StudioModules`. It needs no build step and
fetches nothing beyond the URLs you pass. It is a classic script rather than an ES module because browsers refuse
module scripts on pages opened from disk. Every colour, font and spacing value comes from `tokens.css`, so a
re-skin touches one file. Get the files with `uv run studio modules --out DIR`, which writes `DIR/studio-modules/`:
tokens.css, modules.css, modules.js, fonts.css and fonts/ with their licences.

```html
<link rel="stylesheet" href="studio-modules/fonts.css">
<link rel="stylesheet" href="studio-modules/tokens.css">
<link rel="stylesheet" href="studio-modules/modules.css">
<script src="studio-modules/modules.js"></script>
<script>
  const g = new StudioModules.ListeningGuide(document.querySelector('#guide'), spec);  // spec: the JSON below
  g.on('annotation', a => console.log(a.label));
</script>
```

URLs inside a spec are relative to the page. Pass the spec object itself; fetching it is the page's job, and an
inline object also works on a page opened from disk. `score.svg` may be an inline SVG string, a URL, or a URL whose SVG a script
`<url>.js` registers as `window.__score["<url>"] = "<svg…"`, which works on a page opened from disk. To avoid a
404 when only the wrapper ships, give the wrapper's own URL (`"svg": "media/x.svg.js"`): the module then loads it
directly. A plain `.svg` URL is fetched first when the page is served, and the wrapper is tried only after that. `audio.peaks` is no longer drawn (the player has no waveform) and is ignored.

## Language (i18n/1, 2026-11-28)

The modules write their own words (button labels, aria-labels, legends, status lines such as "No score for this record",
the sound control, pitch and percussion names) in English or Spanish. `modules.js` starts with `MT_I18N` (the studio's
web/i18n.js) and carries both languages' tables (Spanish once the studio's catalogue has it; until then every
text is English). The page decides:

- `window.MT_LANG`, if set, wins (`"es"` or `"en"`);
- else the page's `<html lang>`: any value starting with `es` (`es`, `es-ES`, `es-MX`, ...) is Spanish;
  anything else is English.

Set it before you construct a module (each text is looked up as it is written, so a later change
shows only in texts written after it). Numbers the modules
show go through `MT_I18N.num` (5,134 in English, 5.134 in Spanish); times stay m:ss. Everything in a spec (titles,
labels, `*_html`, captions, credits, alt texts) is the course's and is shown as given, so pass it already in the
page's language. A key a language lacks falls back to English and is logged (`console.error("i18n: no es text for
…")`).

## ListeningGuide: one recording, with its guide

```jsonc
{
  "schema": "listening-guide/1",
  "id": "maple-leaf-1916",                       // unique on the page
  "title": "Maple Leaf Rag",
  "performer": "…", "recorded": "1916", "composer": "Scott Joplin", "composed": "1899",
  "audio": {"src": "audio/maple-leaf.mp3", "duration_ms": 182000},   // any format the browser plays
  "credit_html": "Recording: … (public domain). Transfer: …",          // shown under the player, required
  "annotations": [                                // timed notes, in recording ms; sorted by t_ms
    {"t_ms": 0, "end_ms": 21500, "label": "A strain", "kind": "section", "html": "The first strain …"},
    {"t_ms": 8200, "label": "Listen", "kind": "moment", "html": "The left hand’s stride …"}
  ],
  "score": {                                      // optional: a score excerpt that follows the recording
    "svg": "scores/maple-leaf-a.svg",             // studio render --assets score.svg (or an inline SVG string)
    "notes": [["note-0001", 0, 410, 67, 1]],      // [id, on_ms, off_ms, midi pitch, staff], times in RECORDING ms
    "measures": [["measure-0001", "1", 0]],       // [id, number, on_ms], RECORDING ms
    "window_ms": [0, 21500]                       // the span of the recording the excerpt covers
  }
}
```

- `kind` is `section` (shown as a band on the timeline), `moment` (a pin) or `note` (text only). The default is
  `moment`.
- The `score.notes` and `measures` rows have the shape of `studio render --assets` `notes.json`
  (`{"notes": [[id, on_ms, off_ms, pitch, staff]], "measures": [[id, n, on_ms]]}`, integer ms of the synth render).
  The course lane remaps those times onto the recording (DTW) before passing them in. Ids must match the SVG's
  `g.note` / `g.measure` `data-id` (the svgHtml5 output that `render --assets` writes).
- What it draws (design spec 3, section 3, "Player"; rebuilt 2026-11-24):
  - a 40 px **ring** with the word "Play" or "Stop", the title and a Plex Mono line (composer, date · performer,
    date), and the time at the right;
  - the **staff strip**: five lines on the era's paper with a light playhead a third of the way in, showing 9 s of
    the recording. Where 9 s would put two noteheads that could touch (a third or less apart, at different onsets)
    under 11 px apart, the strip spreads that passage out and moves faster through it, easing in and out; the
    sparse passages keep 9 s (course QA on ch 4 at 390 px, 2026-11-26). With `score.notes` the notes are drawn by
    time and pitch (bars from `score.measures`). Notes to
    come are faint, sounding ones are inked and played ones stay dark. Without synced notes the strip shows the
    sections (letter and label) and the listening moments as ticks on the lines: no waveform, no invented notes.
    Drag the strip to scrub, click to jump;
  - the **overlays** row: "Degrees" (only when `score.keys` and `score.notes` are given) writes the scale degree
    of the melody note under the light (the highest sounding note), and "Tap when you hear it" (only with `quiz`)
    opens the quiz; its button reads the current quiz's `label` ("Tap each new strain"; A3). Before Degrees is first
    used its meaning shows as the button's tooltip (hover, keyboard focus), then as the line under the row while on. "Chords" is not drawn until its Roman numerals are derived correctly;
  - the **form bar**: every section in proportion with its letter, a click to jump, the current one inked; under it
    a key, "Same letter, same tune." (when a section has a letter); an unlettered block (`form: "x"`) says "ending"
    when it is the last section, else "link" (or `form_role: "link" | "ending"` on the section), a dot where its
    block cannot hold the word, and then the key adds "A dot is a link or an ending." (course review A2, 2026-11-28);
  - the current annotation, the listening notes, and the score excerpt highlighted and scrolled in sync (outside
    `window_ms` the score dims), plus the keyboard (space, arrows, T for a tap).
- Events: `guide.on('time', ms => …)`, `guide.on('annotation', a => …)`. Methods: `play()`, `pause()`,
  `seek(ms)`, `destroy()`.
- Sound rules (director's ruling, 2026-11-24; final; they replace the earlier fade figures):
  - **One sound bus per page**, `window.MTSound` (web/sound.js, bundled at the top of modules.js; the studio's own
    pages carry the same file). Its volume starts at 0.7 of full and is then the visitor's, saved in localStorage
    (`mt-volume`, `mt-muted`). M toggles mute. A hidden tab mutes, and returning restores the sound only if it was on.
    `MTSound.control()` is the slider and mute button for the shared chrome; a host page puts it in its top bar.
  - **Fades:** every start, cue jump and seek fades in over 0.5 s; pause and stop fade out over 0.15 s; volume, mute
    and the ABToggle switch move in 120 ms. With `audio.onset_ms` (or its earlier name `audio.first_onset_ms`), the
    first musical onset after the disc-surface lead-in, a start before it fades until 0.5 s past it, so the band
    entering after the hiss does not jump in.
  - **One sound at a time:** starting any guide, recording or demo fades out whatever else is sounding on the page.
  - **One loudness target:** −23 LUFS integrated, true peak ≤ −1 dBTP, for recordings (the course matches its files)
    and for live demos. The InstrumentExplorer's per-note gain is multiplied by its program's calibrated master
    (samples index `calib[program].master`, from `studio instrument-samples`, measured on the instrument's own demo
    notes, or a fixed passage, as the module plays them). Behind it sits a peak-only safety limiter, never a compressor.
  - Sound never starts before a user gesture.
  - On a served page the fades and volume run through a Web Audio gain, because iOS ignores media volume; on a page
    opened from disk the element's volume ramps. prefers-reduced-motion does not change any audio.

Optional fields added 2026-11-24 (course lane; additive, still listening-guide/1):
- `lede_html`: a short introduction above the player.
- `annotations[].form`: on `kind: "section"`, the strain letter (`"A"`..`"E"`, `"i"` intro, `"x"` other). It colours
  the section bands and draws a form strip (e.g. A A B B A C C D D) above the timeline.
- `score.label_html`: a caption for the score excerpt.
- `score_kind` (or `score.kind`): `"piano"` | `"ensemble"`. Under every synced score, before `label_html`, the kit
  writes a two-line legend for a reader who cannot read music (course review A1, 2026-11-28): "You don't need to read
  this. Time runs left to right; ..." and, by kind, the piano's two staves or "One line per voice or instrument, top to
  bottom". No kind (or another value): the first line only. `studio modules --check SPECS` lists a synced score with
  no kind.
- `legend`: `"read"` (Reading music, director 2026-11-29): the legend's first line is the reading track's own, "Read
  along. The lit notes are the ones sounding now: follow them along the staff, turn on Note names ..." in place of
  "You don't need to read this", and no `legend_more` link (the page is the track it would link to). The second line
  (by kind) is unchanged.
- `score.staves` (A15, 2026-11-28): `[{"name": "Violin 1", "short": "Vn 1"}, ...]`, the staves top to bottom in the
  page's language. The engraving labels its parts on system 1 only; from the first system without labels on, the kit
  names each staff in a gutter it adds to the score's left (about 11 px on screen; `short` below a 520 px box), and
  writes `name` over the engraving's own system-1 labels. Without it the engraving's own labels are used (no short
  form). A system whose staff count differs gets no names; a `piano` score none.

Optional fields added with the spec 3 player (2026-11-24, additive, still listening-guide/1):
- `score.keys`: `[[t_ms, tonic, mode], ...]`, e.g. `[[0, "Ab", "major"], [65817, "Db", "major"], [97988, "Ab", "major"]]`
  (recording ms; tonic as a note name with #/b). These are the keys of `score.notes` as given, the written pitch,
  not the sounding key of a transposing record (Maple Leaf: the band plays a whole step up, the notes are Joplin's
  A-flat). It switches on "Degrees". Without it the overlay is not offered.
- `annotations[].ask_html` (on a moment): a question shown at once ("Two beats or three? Decide before 0:12."). The
  moment's `html`, its answer, stays hidden until the playhead has passed `t_ms` (by play or seek), or until the
  reader presses "Show" (in the list or in the current-moment panel). The reveal fades in, with no animation under
  reduced motion. Moments without `ask_html` behave as before.
- `form_label`: the form bar's label. Absent: "Sections" (the kit's word in the page's language). The code `"strains"`:
  the kit's word for a march's or rag's strains (course review A2, 2026-11-28: the course sets it on marches, rags and
  danzones only). Any other string is shown as it is (the host's own word, in the page's language).
- `era`: the era number of the guide's world; the strip gets `data-era`, so the host page can set `--lg-paper`,
  `--lg-ink` and `--lg-light` (paper, ink, lightest paper) for it. Defaults: a warm tint of the score paper (so the light shows) and the score ink of tokens.css.
- `quiz.targets` for "Tap when you hear it" should be the real accents (e.g. off-beat melody octaves from the score
  timed to the record). On a record without a synced score, Tap is offered only if the spec lists them.

Optional field (agreed 2026-11-24 with the course lane, additive, still listening-guide/1; built 2026-11-24):
- `quiz`: `{"prompt_html", "targets": [t_ms, ...], "tolerance_ms": 400, "label": "Tap"}`. A "tap when you hear it"
  mode: while it plays, the listener taps a button (or presses T) at each event the prompt names. Afterwards the
  timeline shows their taps against the targets, each target marked hit (a tap within tolerance_ms) or missed,
  with a count. The answers show when the recording ends, or on "Show the answers"; "Start again" clears.
  Taps stay in the page (nothing is sent or stored). Several quizzes: `quiz` may be a list (buttons pick the active one,
  by `label`).

## InstrumentExplorer: the instruments of an ensemble

```jsonc
{
  "schema": "instrument-explorer/1",
  "title": "The early jazz band",
  "samples": "samples/{program}/{midi}.js",      // made by `studio instrument-samples` (below)
  "instruments": [
    {
      "id": "cornet", "name": "Cornet", "family": "brass",
      "gm_program": 56,                           // General MIDI program (0-127); drums: "gm_program": "drums"
      "range": [52, 82],                          // sounding range, MIDI
      "written": "B♭, sounds a major second lower", // optional, plain text
      "role_html": "Leads the melody …",
      "demo": [[0, 400, 70], [400, 800, 72]],     // optional: [on_ms, off_ms, midi]; played by the Demo button
      "image": {"src": "img/cornet.jpg", "alt": "…", "credit": "…"},  // optional
      "credit_html": "…"                          // optional
    }
  ],
  "ensemble_demo": {"notes": [[0, 400, 70, "cornet"]]}               // optional: all instruments together
}
```

- What it draws: a card per instrument, a keyboard strip showing the instrument's range against the piano's
  (A0–C8), a Play-a-note keyboard limited to the range, the Demo button, and role text. It can solo or mute an
  instrument in `ensemble_demo`.
- Sounds: `uv run studio instrument-samples --spec explorer.json --out <dir>/samples` (or `--programs 56,71,0 --drums`) renders
  per-key samples of each GM program through the studio's fluidsynth path (MuseScore_General.sf2, fixed velocity,
  no reverb): each instrument's range plus its demo pitches, as short MP3s inside script files
  (`samples/<program>/<midi>.js`, plus `samples/index.js`), so they load on a page opened from disk too.

Optional fields added 2026-11-24 (course lane; additive, still instrument-explorer/1):
- `instruments[].recording`: `{src, label, credit_html}`, a short excerpt (about 20 s) of a real record of the
  instrument, played by a "Hear it on record" button.
- `instruments[].group`: the card's group heading (e.g. "Front line", "Rhythm section", "Singers"), in first-seen order.
- `instruments[].range_text`: plain-text range shown under the keyboard strip; `instruments[].more_html`: a collapsed
  paragraph.
- `ensemble_demo.loop_ms`: loop length (the demo repeats until stopped); `ensemble_demo.chords`:
  `[{t_ms, end_ms, label, job}]`, chord boxes that light up as the demo plays (e.g. a twelve-bar blues). `job`
  (course review A4, 2026-11-28; TEACHING rule 10): the chord's job in the host's language ("home", "away", "leaning
  home"; blues "home", "second chord", "third chord"), shown big with `label` small beneath; a box without `job`
  shows `label` alone (`studio modules --check` lists it);
  `ensemble_demo.presets`: `[{label, ids}]`, buttons that select which instruments sound.
- Not supported: pitch bends (trombone slides) and per-note velocity. Samples are at one fixed velocity.

## Status

| Module | Spec | Module code | Demo page |
|---|---|---|---|
| ListeningGuide | listening-guide/1 (this file) | modules.js (2026-11-24) | `studio modules --demo <chapter>` |
| InstrumentExplorer | instrument-explorer/1 (this file) | modules.js (2026-11-24) | `studio modules --demo <chapter>` (renders the samples) |
| The kit: Strip, FormBlocks, Timeline, ABToggle, Ensemble, SpotIt, Hotspots | strip/1, form-blocks/1, timeline/1, ab-toggle/1, ensemble/1, spot-it/1, hotspots/1 (below) | modules.js (2026-11-24) | `studio modules --demo <chapter>` |
| XRay, LiveFig (showtime pieces) | xray/1, livefig/1 (below) | modules.js + `studio xray-frame` / `studio livefig-frame` (2026-11-24) | tools/xray-check.mjs, tools/livefig-check.mjs |

## The visual-aid kit (kit/1, design spec 3.4 section 10; built 2026-11-24)

Every aid is data in, interface out, like the guide, and follows a **clock** instead of owning a player, so one
recording drives a whole cluster of aids and they stay in step. All of them ship in modules.js
(`StudioModules.Strip`, `FormBlocks`, `Timeline`, `ABToggle`, `Ensemble`, `SpotIt`, `Hotspots`, `clockFor`).

```js
new StudioModules.FormBlocks(el, spec)            // spec.clock: a guide's id on the page (may be created later)
new StudioModules.FormBlocks(el, spec, {clock})   // or the clock object itself (a guide, an ABToggle, clockFor(audio))
```

- **Clock.** Anything with `time` (ms), `duration`, `playing`, `on('time' | 'play' | 'pause' | 'ended', f)`, `play()`,
  `pause()`, `toggle()`, `seek(ms)`. A `ListeningGuide` is one (and is found by its spec `id`), an `ABToggle` is one,
  and `StudioModules.clockFor(audioElement, {id?, onsetMs?, owner?})` makes one over a bare `<audio>`, with the bus's fades.
- **Specs.** One small JSON per aid. `schema` is optional; when given it must start with the aid's version below. Times
  are recording ms, the same units as the guide's annotations, so one timed list can feed several aids.
- **Common fields** (every aid): `clock`, `title`, `era` (sets `data-era`, so the aid sits on the era's
  `--era-paper` in `--era-ink`), `target_html` (the listening target, one line above the aid: "Listen for: …"),
  `answer_html` (shown after playback: when the clock ends, when SpotIt's passage ends, or on "Show the answer"),
  `credit_html`.
- **States.** The aid's root carries `data-state` = `idle` · `playing` · `paused` · `ended`.

| Aid | schema | Fields | What it does |
|---|---|---|---|
| `Strip` | `strip/1` | `notes`, `measures` (or `score: {notes, measures}`), `sections`, `moments` (or guide-shaped `annotations`), `duration_ms` | The guide's staff strip on its own: notes by time and pitch, or (without notes) the sections and moment ticks; never a waveform. One live annotation under it, fading in at its time; ended, every annotation listed as a seek link. Drag to scrub, tap to jump; arrows step the moments. |
| `FormBlocks` | `form-blocks/1` | `sections: [{t_ms, end_ms?, form?, label?}]`, `duration_ms` | The form as blocks (width by duration) that fill with the light as the music passes. A repeat (the same `form` letter again) is marked "again", with a thin arc to its first time, drawn when the repeat starts. Sections are told apart by ink lightness steps. Tap a block to seek; arrows step. Phone: blocks wrap, at least 44 px. |
| `Timeline` | `timeline/1` | `events: [{year, label, place?, html?, t_ms?}]`, `span: [y0, y1]` | Years on a hairline axis, events as dots (44 px targets). The event under the light is inked and its label shown, one at a time; earlier ones are "seen". With a clock and events' `t_ms`, the light follows the recording; otherwise the page's scroll. The track scrolls inside itself with an edge fade on narrow screens. |
| `ABToggle` | `ab-toggle/1` | `a: {label, src, credit_html?}`, `b: {…}`, `variable` (e.g. "Rhythm: straight / ragged"), `sync: "time" \| "restart"` | Two loudness-matched versions, one full-width switch with the variable always named. With "time" both run together and the switch crossfades in 120 ms at the same moment; with "restart" the other starts from the top. It is a clock (`id` names it). Keys: A, B, arrows. |
| `Ensemble` | `ensemble/1` | `players: [{id, label, x?, y?, img?, note_html?}]` (x, y in 0..1 of the stage), `parts: [[on_ms, off_ms, id]]`, `stems?: {id: src}` | The band laid out; each player lights (ink deepening, a 6% paper lift) while their part sounds, with a parts roll under the stage. With a stem for the player and a clock that has an `audio` (a guide, clockFor), a tap solos it: the mix ducks out and the stem comes up in 120 ms, on the clock's time; a second tap restores the mix. Without stems a tap shows the player's note. Phone: a 3-column grid. |
| `SpotIt` | `spot-it/1` | `prompt_html`, `targets: [t_ms]`, `tolerance_ms` (400), `label` ("Tap"), `span_ms?` | "Tap when you hear X": a big pad (or T); each tap leaves a ring on the passage strip. When the passage ends (2 s after the last target, or `span_ms[1]`), the targets show, each hit (a tap within the tolerance) or missed, with a count. Tapping while paused starts the passage. |
| `Hotspots` | `hotspots/1` | `image: {src, alt, credit_html?}` (or `image` + `alt`), `spots: [{x, y, label, text_html, t_ms?, clip?}]` (x, y in 0..1, or percent) | Numbered hairline rings (44 px) on a period image; a ring opens one note at a time, beside its ring on wide screens and below the image on the phone. With a clock, a spot opens at its `t_ms`. `clip: {src, t0_ms, t1_ms}` adds a "Hear it" button that plays the span through the bus. Arrows step, Escape closes. |

- **House rules** (design spec 3.4 section 10.1, colours amended by spec 3.8), common to every aid: era paper and ink
  at full strength (set `data-era` on the page or the aid; tokens.css carries eras 0 to 6); structure lines (staves,
  outlines, axes, ticks) at 40–60% of the ink; filled, visited and past areas on `--era-paper-2`; **the live element
  in the era's accent** (`--era-accent`: the block playing, the player sounding, the event under the light, the side
  playing, a target found; eras II and III, whose accent is the ink, get ink deepening on paper-2); no colour on
  scores and never vermilion or the link blue; an aid's box is the era paper with its texture when the host sets
  `--era-texture: url(…)` (and optionally `--era-texture-size`, default 480px); the 2 px light is the playhead; one annotation live at a time; transitions use `--dur-short` and
  `--ease-out` and nothing moves unless the clock or the reader moves it; 44 px targets on the phone; classes
  `sm-<aid>-…`; space plays and pauses the clock, the arrows step.
- **Reduced motion.** Every aid draws its state at the current time without travel; Strip, Timeline and Hotspots
  also list every annotation under the aid. Sound is unaffected.
- **Demo.** `studio modules --demo <chapter>` builds a Strip, FormBlocks and SpotIt from each guide's own data (on the
  guide's clock) and a Timeline of the guides' years; a chapter adds its own with
  `specs/index.json` `"aids": [{"module": "Hotspots", "file": "hotspots-x.json"}]`.

## showtime pieces: XRay and LiveFig (xray/1, livefig/1; design spec 3.5, section 12; built 2026-11-24)

At most one showtime piece per chapter or page, where the machine or the process *is* the lesson. Each one is a
frame page the studio makes from the hero lane's showtime job, framed by a host module that loads it only on demand.

**XRay**: a filmed machine with its inside drawn on its own events.

```
uv run studio xray-frame --job JOB --out DIR --id player-piano --era 4 [--poster poster.webp] [--mechanism NAME]
```

- The job is a showtime X-ray job: `xray.json`, `showtime.json`, `media/clip.webm|mp4` (≤ 4 MB), the mechanism
  (`mechanism.js`, or a library one by name), optional `notes.json`, and **`xray/verify.json` from `showtime xray
  verify`**. A job whose receipt does not pass (status PASS, every event on its frame, audio within 20 ms) is refused.
- It writes `DIR/<id>/frame.html` (our runtime: the stand-in for showtime's stage, the bridge, the colour map),
  showtime's files **byte for byte** under `DIR/<id>/showtime/<their path in the skill dir>`
  (`showtime/templates/xray/xray.js`, a library mechanism under `showtime/library/xray/<name>/mechanism.js`),
  `LICENSE-showtime.txt`, `showtime-files.json` (the list), the clip, the poster (≤ 150 KB), Plex Mono, and
  `xray-spec.json`. A mechanism the job wrote itself ships as job content under `job/mechanism.js`. That last file is the host spec; add `target_html`, `answer_html`, `parts`, `era`, `id` (to share
  its clock).
- The drawing takes the era's paper, ink and accent (`--era N`) or the night ground and star ink (`--night`): the
  frame maps showtime's own palette colours as they are painted, and its strip legend's "red" reads "lit". showtime's
  code is not changed. The prompt, commands and source hash of the job are not copied.
- **The guard** (director, 2026-11-24): only the vendored open-source showtime (`third_party/showtime@2efdb115bec3`)
  is accepted as the source, never any other copy; `site.verify()` checks every shipped showtime file byte for
  byte against it, and fails on private names and machine paths in a frame page or job file. The commands refuse
  such a job at once.
- **Code the hero lane wrote** (a mechanism that is not showtime's own file, a scene outside showtime's examples)
  ships as job content only with its provenance certificate beside it: `mechanism-provenance.json` in the job, or
  `scene-provenance.json` beside the scene, `{"written_in": "<worktree path or sha>", "originality_check": "pass",
  "checked_at": "<date -u>"}`. It is checked, never copied. A job carrying showtime's own mechanism (byte for byte)
  needs none: that file ships as showtime's.

```js
new StudioModules.XRay(el, spec)   // spec: xray-spec.json plus the course's words
```

| Field | |
|---|---|
| `frame`, `width`, `height`, `duration_ms`, `events` `[[t_ms, kind, band]]`, `receipt`, `verified`, `credit_html`, `drawn`, `poster` `{src, alt}` | from `studio xray-frame` |
| `target_html`, `answer_html`, `title`, `era`, `id` | the course's |
| `parts` `[{label, text_html, t_ms?}]` | the parts list (seek links when timed), shown at the end and under reduced motion |
| `pads` `[{key: "kind" or "band", value, label}]` | optional; default: one pad per kind (or band) when there are two or more |

- **States** (`data-state`): `poster` (the poster and one 44 px Play; nothing else loads), `playing`, `paused` (the
  pads under the picture play the next event of their kind), `ended` (the parts list). The receipt line, the "generic
  mechanism" line and the credit are always shown under the film. `data-pads` is set when there are pads.
- **Clock:** it is one (`time`, `duration`, `playing`, `on`, `play`, `pause`, `seek`), so a Strip or FormBlocks can
  follow it (`clock: <its id>`). The film draws its own events strip; the host adds none (design §12.4a: a host Strip
  only for what the film does not show, such as written-out notes). The film's sound runs in the frame through its own MTSound, at the host's level and
  mute (the bridge forwards them), with the 0.5 s / 0.15 s fades. Starting it fades out any other sound on the page.
- The bridge (`postMessage`, type `mt-xray`): host → frame `{cmd: "play" | "pause" | "seek", t}` and `{cmd: "level",
  volume, muted}`; frame → host `{ev: "ready" | "state" | "ended" | "error", t, playing, duration_ms}`.

**LiveFig**: an isometric figure of a process, run step by step.

```
uv run studio livefig-frame --scene scene.js --out DIR --id how-the-model-learned --night
```

- It writes `DIR/<id>/frame.html` (a CSP that allows only the page's own files; the faces as data URLs), showtime's
  figure runtime byte for byte under `DIR/<id>/showtime/runtime/` (diagram.js, figure-film.js, figure.js and their
  CSS), the scene as `job/scene.js`, `LICENSE-showtime.txt`, `showtime-files.json` and `livefig-spec.json`. The same
  guard applies.
- Showtime's look is mapped onto the era's paper, ink and accent (or the night): its chrome too (no link blue), with no
  shadow, glow or bloom. The "hot" tone takes the era's accent; on the night a `model` tone in vermilion is added,
  for what the model made, and nothing else.
- The idle tour is off and the board is still at rest (showtime's reduced mode); a step the reader runs shows its
  settled state. (Showtime has no mode that moves the flows only while a step runs.)

```js
new StudioModules.LiveFig(el, spec)   // spec: livefig-spec.json plus try_html, title, sources [html], min_height, era
```

- "What to try" (`try_html`) sits above the figure, with a 44 px "‹" and "Step 1 of N ›" and the step's name. The
  sources are listed under it, or "Illustrative sample" when there are none. The frame loads when the figure is within
  400 px of the viewport and sizes itself to its content.
- The bridge (type `mt-livefig`): host → frame `{cmd: "step", i}`; frame → host `{ev: "ready" | "step", step, steps,
  labels}`.

## The sound bus for host pages (`window.MTSound`, sound/2)

modules.js carries web/sound.js at its top, so a course page has the bus as soon as modules.js loads. Route every
sound on the page through it, so the volume, mute, hidden-tab rule, one-at-a-time and the fades hold everywhere:

- **Media** (`<audio>`, `new Audio()`): `MTSound.play(au, {onsetMs})`, `MTSound.pause(au)`, `MTSound.jumped(au,
  {onsetMs})` after a seek; `MTSound.duck(au, k)` scales one element over 120 ms (crossfades, solos).
- **A clip** (a span of a track, for in-scene buttons): `const c = MTSound.playClip(src, t0_ms, t1_ms, {onProgress,
  onEnd, onsetMs})`; it fades in at t0, is silent by t1, then stops. `c.stop()`, `c.done` (a promise), `c.audio`.
- **Web Audio** (decoded buffers, synths): use `MTSound.context()` (the page's one AudioContext) and connect your
  sources through a GainNode of your own into `MTSound.output()` (a GainNode at the bus level, behind a peak-only
  safety limiter). `MTSound.fadeIn(gain, {onsetMs?, startMs?})` and `await MTSound.fadeOut(gain)` give the same 0.5 s /
  0.15 s fades on your gain; stop the source after fadeOut resolves.
- **One sound at a time:** a sound started by `MTSound.play`, `playClip` or a clock has already claimed the bus: do
  **not** call `claim` again for it (a second claim with another owner fades out the sound just started). To be told
  when another sound takes over, pass your own stop as `{owner: stop}` to `play`, `playClip` or `clockFor`
  (`playClip` returns it as `.owner`). For Web Audio sources of your own, call `MTSound.claim(stop)` when you start (a
  function, or `{fadeOut()}`): every other sound fades out, and `stop` is called when another starts.
  `MTSound.release(stop)` when done.
- `MTSound.level()`, `MTSound.on(level => …)`, `MTSound.volume`, `MTSound.muted`, `MTSound.setVolume(v)`,
  `MTSound.setMuted(m)`, `MTSound.toggle()`; `MTSound.version` is `"sound/2"`.
- **The control** (design spec 3.4, section 11): `MTSound.control()` returns the element for the shared bar (put it at
  the right end, after the doors, 24 px from them). It styles itself (a `<style id="mt-sound-css">` added once) in the
  bar's ink (`currentColor`, so star ink on night grounds): a 20 px speaker glyph, a 96 px hairline slider that opens
  to its left on hover or focus, a diagonal hairline when muted (accessible name "Sound off, press to turn on"),
  `aria-valuetext` "70%". On the phone: a 44 px button (a tap mutes), and a long press or the chevron opens a sheet
  under the bar with a 44 px slider and a Mute switch (outside tap or Escape closes it).

## Play controls (A19's rule, 2026-11-28)

Every play control of the kit (the guide's, the A/B's and the X-ray's rings; the explorer's Demo, record and band
buttons) carries `data-sm-play` and `aria-pressed`: pressed, it says so at once (`aria-pressed="true"`, "Loading…" then
"Stop" on the explorer's), and a second press stops it, also while its samples load. tests/test_modules_band_a2.py
holds each to 300 ms both ways.
