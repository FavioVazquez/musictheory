# Full-site sweep, rehearsal: release dry run 3 (2026-11-28)

Design lane. This is the director's rehearsal for the final full-site sweep: release's **assembled export** (dry run 3),
every page at 1440, 390 and 320, light and dark. Blocker and major only, with the minors listed for their lanes.

## What was swept

- **The export:** `out/_b_release_dry3/preview` (release dry run 3, built 2026-11-28; site `public-build.json` git
  e4825715, git_clean). It is served from my own copy: serve_range on 8939 (Range) and http.server on 8938 (no Range).
- **It is byte-identical to its gated inputs, except at the assembly points:**
  - the course media the dry run dropped (17 files: 5 guide records, 11 explorer clips and 1 photo; the list is with
    release, to be fixed for the final);
  - the new `listen/credits.html`;
  - experiment's `showcase_base`.
- **Pages, 22:**
  - home;
  - the course hub and its 14 chapters;
  - `listen/credits.html`;
  - Explore;
  - Experiment, Showcase and the Story;
  - phase-one samples.
- **Not in this sweep:**
  - the repo view (`/repo/`, `/raw/`), apart from the leak scan and the link check;
  - Spanish (`/es/`), which is not in dry run 3.

## Coverage, stated plainly

| Part | Covered | Not covered |
|---|---|---|
| Captures | Every page, at 1440, 390 and 320, light and dark: 132 runs, one capture per viewport height from top to end (5,948 captures), theme preset and asserted per page. | Home, Explore and Experiment have no theme code, so their dark runs equal light (checked: same mean brightness at every width); they are hunted once. |
| Blind hunt | 26 hunters, QA.md's prompt verbatim plus the dark paragraph, known list, no-write rule. 753 images: every stop of every non-chapter page at every width (light, plus dark where a theme exists); every chapter at 320 light (every stop) and 320 dark (every other stop); the first two and last two stops of every chapter at 390 and 1440 in both themes. Phone captures were read on contact sheets of 4 or 5 tiles at 1× CSS size. | Chapter bodies at 390 and 1440: byte-identical to course 22a8b64, gated in full (bd47e39 and earlier sheets). credits.html (reported, then dropped by ruling). |
| Width (QA.md 320 rule) | `scrollWidth` at every stop of every page at 1440, 390 and 320 (132 runs); the clipped-text probe (glyph boxes past their clipping box) at 320 and 390 on 21 pages, in the loaded, scrolled, every-fold-open and every-credit-open states. | credits.html is the only page that scrolls sideways. |
| Interaction | qa-interact on every page: one view per viewport height at 1440 (588 views, plus the planned states of home, Explore, Experiment and Showcase), and the top three views at 390 (63) for the bar. | Partial, stopped at 08:30Z to free the cores for the English final: 8 of 42 plans ran, at 1440, to views 18–31 (the Story, and chapters 0, 3, 4, 5, 6, 7 and 10): 4,301 controls. Not reached: the other 6 chapters, the hub, home, Explore, Experiment, Showcase, phase-one, and all of the 390 plans. The final's sweep runs them all. |
| Feature checks | course check-qa (22a8b64) on the 14 chapters under `/site/listen`, Range on and off; the studio kit (f3757c5) per chapter on both. | Nothing left out. |
| Links and leaks | Static link check of every page (href, src, srcset, poster, data paths) against the disk; GitHub links resolved against the repo snapshot; the leak scan of the repo tree. | Off-site links are not fetched in the static check (the interaction sweep fetches the ones on screen). |

## Blockers

None.

## Majors

1. **The story's calibration card on phones (studio).**
   - At 320 and 390, in both themes, the mono row label "Calib. B" runs 16 px into its value, so it reads "Calib.
     Barm A: no · …".
   - Measured: the label's glyphs end at x 102 inside its span, which ends at x 86. The label holds a no-break space, so
     it cannot wrap. 1440 fits.
   - Four hunters reported it independently. Sent to the studio.
2. **Home at 320: the caption block at the bottom does not fit (hero).** At every piece stop, the title column is
   squeezed to about 90 px between the big year and "Turn the sound on", and it collides:
   - **1899:** the title "Maple Leaf Rag / Scott Joplin" is drawn over the caption's last lines.
   - **1896:** "Moszkowski" runs into "Turn the sound on".
   - **After 1909:** the title's first words sit hidden under the sample panel.
   - 390 fits. No hero gate had hunted 320 before (QA.md has gated 320 width only since today). Sent to the hero with
     the likely fix: no text label beside the sound button under 381 px, alongside the compact control.
3. **The course hub at 1440: about 880 px of empty main column (course).**
   - The hub's grid puts the left rail (1,656 px tall) and the era line in one row, so the chapter captions start at page
     y 1942, while the line ends at y 1059.
   - A visitor scrolls past a full screen with only the chapter list on the left.
   - 1024 has no gap; phones use another layout. Pre-existing: the hub is byte-identical to course 22a8b64. Sent to the
     course; its fix (rows `auto 1fr`, rail spanning both, check Q-HUBGAP) lands after the two-language build.
4. **`listen/credits.html` (release): resolved by ruling.**
   - The page scrolled sideways at every width (1,734 px at 1440, 2,630 at 320).
   - It had 6,207 rows: 2,664 duplicates and 5,258 per-key General MIDI rows.
   - It had no site chrome and no dark mode, and nothing linked to it.
   - The director dropped it; release ships a deduplicated CREDITS.md and CREDITS.es.md instead (release f32dbba and
     5f7d8aa, pending merge: 522 entries from 6,234 rows, GM renders one row per program, 170 KB; a credits.html in any
     build now fails the export). I'll look at /repo/CREDITS.md.html in the next dry run.

## Minors (for the owning lanes; none blocks)

- **Course, every chapter, light mode:** the aid boxes' paper texture 404s (`<chapter>/assets/papers/*.jpg`). Chromium
  resolves the kit's `var(--era-texture)` against `studio-modules/modules.css`. Sent.
- **Course, 320:**
  - Disclosure labels that wrap to two lines are centred, with their ▸ left behind at the far left: "Chords only (one dot
    per bar: the root)", "Whole-tone scale: every step the same size", "Gavotte (4 quick beats a bar, felt in two)", "Six
    notes: G-F♯-F-E-E♭-D (Purcell)", "Expected: the climb, then the home chord", "The habanera rhythm: long, short,
    even, even".
  - The band panel's "THE CHORDS, BAR BY BAR (IT LOOPS)" wraps with about 2 px of leading, in 7 chapters.
  - Form-bar labels at about 6 px cap height (Spanish tinge, chapter 13).
  - The classical-style scene 3 heading ornament squeezed to about 6 px.
- **Course hub:** the Lithographed Cover plate's low ringed note dips into the plate's blue band, and the Ragtime Cover's
  roll band covers the plate's left frame rule (1440, 390, 320).
- **Course chapter heroes at 1440:**
  - in chapters 6, 7, 8 and 13 the photo caption starts 75 px right of the image and of "LOOK CLOSER";
  - the pale strip behind "CHAPTER 6/7/8" ends on a hard edge (chapter 9's is known);
  - chapter 12's hero has no record strip (intended, per the course: none of its four records has an engraved score
    to sync; spec 3.6);
  - chapter 7's sidenotes are clamped to one line.
- **Course, dark, 1440:** an empty band of about 64 px under RECORDINGS AND IMAGES (the desktop twin of the known phone
  gap).
- **Studio:**
  - phase-one reads "1 composers";
  - on the Showcase at 1440, the next timeline card's edge peeks past the right edge;
  - at 390 dark, the Showcase has a darker strip under the header with a hard glow edge, and SEARCH sits about 5 px
    under the intro;
  - Experiment's sample-start rules run into the model's dots at 1440, and the Solace plate has a 90 px empty tail;
  - in the Story's list (b), card 4 ends mid-tuplet.
- **Explore:** at 1440, the timeline's 1909 double rule is drawn over the 1900s bars and the 1900 axis label is
  missing; at 390, the tag-row labels sit 4–5 px under the pre-1600 dashes.
- **Home:**
  - the 1440 footer rule starts at x 0, not at the text margin;
  - at 1440 stop-014 there's a small grey bar left of the cutoff;
  - at 320, a star dot sits by the "·" in chapter 13's hero.
- **Not defects:**
  - the phase-one and showcase GitHub links 404 only because the repository is not public yet; all 8 targets exist in
    the export's repo tree;
  - the MAPLE LEAF RAG ghosting and the mid-scale sample card, re-seen at new stop numbers, are the known items.

## Hunt accounting

- **Calls:** about 90 defect lines from 26 hunters, after the known list.
- **Confirmed by me:** the 3 majors above, each in its capture and with a measure.
- **Dropped as false or by design (4 kinds):** the hero's light line behind "TO 1909"; record strips bare before the
  playhead; the chapter 13 hero's "no 1909 line"; cover-strip notes past the playhead at about 2:1 (the not-yet-played
  state).
- **Graded down to minor:** two hunter "majors": the empty hub column, which is in fact major H-3, and chapter 12's hero
  strip.

## Checks

- **Width:** only credits.html scrolls sideways (0 elsewhere, at every stop). The clipped-text probe found "Calib. B"
  (major 1) and the known clamps: form-bar letters in tight blocks, clamped credits, the ABC lines in scrollers.
- **Failed requests:**
  - the dropped course media (17 files; the pages request 3 of them on load, the rest when played);
  - the paper textures (above);
  - `/favicon.ico` on the course pages (minor; the site has favicon.svg);
  - no console errors besides these.
- **Course check-qa** on `/site/listen` (22a8b64's suite): 2,584 PASS, 0 FAIL, with Range on and off.
- **Kit (f3757c5) per chapter, Range on and off:** 10 chapters pass in full. Ch 2, 3, 5 and 10 fail only C30b
  (a seek the recording cannot serve yet), because their guide records are among the dropped media (armide-passacaille,
  spring, sym5 and erlkonig, pavane): every failing guide is one whose record is missing, and no other guide fails.
- **Interaction (partial, above):** 4,239 OK, 58 UNVERIFIED (off-site hosts that refuse automated clients: britannica.com, loc.gov, metmuseum.org, open.ac.uk), 4 DEAD. None of the 4 is a real fault: three are Story controls under the sticky header at the edge of view-030 (scored as covered at that scroll stop), and one is an off-site link (frederick.mml.ox.ac.uk) that timed out through the proxy, so it is UNVERIFIED for a person to open. The in-site links on screen all answered 200.
- **Leak scan (sent earlier):** "" appears in 14 repo files and a machine path in one eval file. Release's
  ruling:
  - the frozen pre-registration files and FRAME.md ship byte for byte (the owner may reverse this on Sunday);
  - the pilot-pool file is held;
  - every other mention is scrubbed (release 35c844a and 91d97f5).

## Verdict

- **Dry run 3:** no blocker; 3 majors open at this export (the Story's Calib. B on phones, home's caption block at 320, the hub's empty column at 1440), plus credits.html, now dropped. Fixes: studio fc63582 (Calib. B), course's hub fix after its two-language build, release's credits ruling; the hero's is not yet answered. The 17 dropped course media are restored per release (35c844a); I check them file by file on the final.
- **For the English final** (delta check by Saturday 22:00 UTC): the 3 majors' fixes, release's scrub and held file,
  the dropped credits page, and the course's processed audio (9fb7e68, gated separately).
- **For the Spanish delta** (Sunday 06:00–12:00 UTC): the same harness on `/es/`, with the picker spec's checks.
