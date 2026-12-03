# site/hero: provenance of every package, asset and data source

Recorded by the home-hero lane, 2026-11-24. All npm packages came from a mirror of the public registry
(`api/npm/npm-virtual`), versions at least 7 days old, pinned exactly in `package.json` and `package-lock.json`.

## Shipped in the page (runtime)

| Package | Version | Licence | Owner, country | Used for |
|---|---|---|---|---|
| three | 0.187.0 | MIT | three.js authors (mrdoob, ES/UK; community) | WebGL tier: paper, ink, light map, playhead |
| lenis | 1.3.27 | MIT | darkroom.engineering (FR) | smooth scroll |
| @fontsource-variable/newsreader | 5.3.0 | OFL-1.1 | Production Type (FR); packaged by Fontsource | Newsreader variable (opsz, wght): all text, the loudness-driven year |
| @fontsource/ibm-plex-mono | 5.3.0 | OFL-1.1 | IBM (US); packaged by Fontsource | figures and labels |
| EB Garamond, IM Fell English (font files) | Fontsource 5.3.0, copied from the design lane's `design/fonts/` with their OFL.txt | OFL-1.1 | Octavio Pardo et al. (EB Garamond); Igino Marini (IM Fell) | the running titles of worlds I and II |
| Bodoni Moda, Abril Fatface (font files) | Fontsource 5.3.0, copied from the design lane's `design/fonts/` with their OFL.txt | OFL-1.1 | The Bodoni Moda Project Authors (indestructible type*) (Bodoni Moda); TypeTogether (SK/CZ) (Abril Fatface) | the running titles of worlds III and IV |
| Federant, Bigelow Rules (font files) | Fontsource 5.3.0, copied from the design lane's `design/fonts/` with their OFL.txt | OFL-1.1 | Cyreal (Federant); Astigmatic (Bigelow Rules) | the 1909 cover's title and credit lines (art-direction bible, world V) |
| MTSound, the site's sound bus and control (`src/vendor/mt-sound.js`) | studio commit b899459 (its own en and es labels by the page's lang; the compact control, one 44 px button, at the host's narrow query: here under 520 px) | (project code) | this project's studio lane | the bar's sound control and the page's one sound bus; copied unchanged from a commit by `tools/copy-sound.mjs` |
| The page's words (`src/i18n/en.json`, `src/i18n/es.json`) | i18n-es lane, `i18n/home/es.json` at e246c06 (Spanish), with the hero lane's drafts for five keys it added (handoff/lanes/i18n/KEYS-CHANGED.md) | (project text) | this project | English at `/`, Spanish at `/es/`, both pages written from `src/page.html` by `tools/i18n-html.mjs` |

The font files are copied with their licence files into `public/fonts/` (`tools/copy-fonts.mjs`), as the release
export requires a licence file beside every font. GSAP is not used (its licence is not an open-source licence);
no Motion either, nothing needed it yet.

## Build and test tools only (not shipped)

| Package | Version | Licence | Owner, country | Used for |
|---|---|---|---|---|
| vite | 8.3.8 | MIT | VoidZero / Vite team (US/global) | bundling (pulls rolldown MIT, lightningcss MPL-2.0, postcss MIT, and other MIT/ISC/BSD/0BSD/Apache-2.0 helpers; full list in `package-lock.json`) |
| verovio | 6.4.1 | LGPL-3.0-only | RISM Digital Center (CH) | engraving the opening bars to SVG at build time (`tools/build-line.mjs`); the SVG output is not covered by the LGPL |
| playwright-core | 1.65.1 | Apache-2.0 | Microsoft (US) | headless screenshots, frame sequences and timings (`tools/shoot.mjs`) |
| @audio-samples/piano-mp3-velocity8 | 1.0.5 | MIT (code); samples CC BY 3.0 | Jan Forst (packaging); Alexander Holm (samples) | piano samples source |
| studio's own loaders (`studio/src/studio/load.py`, music21 10.5.2 in the studio venv) | read-only import | (project code; music21 BSD-3-Clause) | this project; music21 (Cuthbert et al., US, BSD-3-Clause) | `tools/to-musicxml.py`: Solace's Mutopia MIDI to MusicXML, the phase-one sample's ABC to MusicXML |

System tools used at build time: ffmpeg and Python 3 with numpy (miniforge), for `tools/build-samples.py`.

## Instruments

**VSCO 2 Community Edition**, Versilian Studios (US), CC0 1.0, github.com/sgossner/VSCO-2-CE at commit
`440300901dfe9275fd84e0b7763af1f8443ae62e` (sparse checkout under `.work/`, git-ignored). The organ samples were
recorded by Simon Dalzell of Ivy Audio; the set's `Keys/Organ/Info.txt` grants redistribution and encourages credit
to both, which the page footer gives. Used: Keys/Organ/Quiet (manual and pedal), Strings: Violin, Viola and Cello
Section sustain with vibrato. `tools/build-samples.py` measures each file's pitch, trims it and writes mono AAC to
`public/audio/` (git-ignored, rebuilt).

**Salamander Grand Piano V3**, Alexander Holm, CC BY 3.0 (samples), via the npm package
`@audio-samples/piano-mp3-velocity8` 1.0.5 (code MIT, Jan Forst; from the public registry; build-time only). Velocity layer 8,
one sample every minor third, trimmed and re-encoded to AAC by `tools/build-samples.py --piano`. Credited on the page.

Reverb rooms are generated in the browser (decaying noise), so there is no impulse-response file to licence.

## Scores

From the studio's PUBLIC atlas build only (`studio/out-public/atlas`, built 2026-11-24, `public-build.json` git
`6bb6eea`). `tools/build-line.mjs` refuses any piece that is not `open` with engraving and audio allowed there.
The slice (1591 to 1697) uses six pieces, all from **pl-wnifc/humdrum-polish-scores** (CC BY 4.0, github.com/pl-wnifc/
humdrum-polish-scores), credited on the page and in each piece's row in the list. Engraved by us with Verovio.

1700 to 1898 (deliverable 2, 2026-11-24), eight more pieces, all `open` in the same public build, chosen for four staves
or fewer, few far ledger lines and one piece per world's turn: a Bach chorale, *Aus meines Herzens Grunde* (BWV 269; see
below: engraved from our own typesetting, not the atlas encoding); Arne, *A Favorite Glee*; Beethoven, *Die Liebe des
Nächsten* (Op. 48); Chopin, *Życzenie* (Op. 74); Bizet, *Chanson d'avril* (atlas 9912, 9923, 9967, 9941,
**OpenScore Lieder**, CC0 1.0); Mozart, String Quartet K. 387 (atlas 10478, **OpenScore String Quartets**, CC0 1.0);
*Roll, Jordan, roll* (atlas 14972, Marcus Brinkmann's 2007 digital edition of *Slave Songs of the United States*,
1867, CC BY-SA 2.0 or later); Moszkowski, *Marche* (atlas 14123, pl-wnifc, CC BY 4.0). Where the atlas has only the
composer's death year, the page says so ("by 1791, the year he died") instead of claiming a date of composition.

The Bach chorale (from 2026-11-27, director: the DDMAL encoding is GPL-3.0 and may not ship): the line engraves and
plays **our own typesetting** of BWV 269 as printed in *371 vierstimmige Choralgesänge*, ed. Alfred Dörffel (Leipzig:
Breitkopf & Härtel, Edition Breitkopf V.A. 10, first issued 1871), No. 1, p. 1: public domain (Bach d. 1750, Dörffel
d. 1905; the scan is the Sibley Music Library copy, IMSLP SIBLEY1802.26185, sha1 f0407269de834b1ba0318880c3e867a23f080e0c,
the same file as Internet Archive item `bach-john-sebastian-371-vierstimmige-choral`). Encoding: `own/bwv269-aus-meines-
herzens-grunde-breitkopf.krn` (**CC BY 4.0**, this project; typeset by hand from the print, checked note by note against
the corpus encoding read only: every pitch of all four voices agrees, 300 notes; the print ends on half notes where
the corpus has dotted halves), converted to MEI by `tools/own-mei.py` (the studio venv's Verovio 6.4.1) for the JS
engraver; licence sidecar `own/bwv269-aus-meines-herzens-grunde-breitkopf.krn.license.json`. The atlas point (atlas
0, the same chorale in the training corpus) keeps its place in the sky, so the line still says it learned from it;
the shipped record carries our id, source and licence, never the GPL encoding's.

Also on the line: **Maple Leaf Rag** (atlas 10521, PDMX, CC BY 4.0, open in the public build) and **Solace**
(Mutopia Project no. 482, public domain, 1909 edition; `showcase/joplin-solace` is open in public-build.json). From
2026-11-24 its notes and spelling come from the studio's engraving of Mutopia's LilyPond source
(`studio/src/studio/lily.py`, studio commit f70cfe8; `studio/out/exports/joplin-solace.musicxml`, sha256
1e2db4707c31588b...), so the accidentals are Joplin's as Mutopia typed them (A-flats, not the MIDI's guessed
G-sharps) and the key is C (trio in F). The studio checked all 2,134 notes and 30 grace notes against Mutopia's MIDI.

**The sky** (deliverable 3): `tools/build-sky.mjs` writes one 8-byte record per atlas piece (all 15,044 of the
public build's map: position on the atlas's UMAP of note descriptors, year, a size from the note count). No titles,
ids or incipits are written; restricted pieces are only points. Solace's point is the atlas's own copy (index 5666).

**The stars that play** (2026-11-24): `tools/build-sky-extra.py` reads the studio's PUBLIC atlas build only. Titles,
composers and years of all 15,044 points as that build publishes them; the opening (first 8 s, at most 40 notes, at
100 quarter notes a minute) of each OPEN piece from its public ABC, read with eval's `mteval.piece.parse_abc`
through the studio's own read-only loader (`studio.atlas.load_descriptor_code`); restricted pieces have no opening and
say so. The model's ten samples (list (a), `build-sky-extra.py --list-a`) are placed on the map at the inverse-distance-weighted mean position of their
ten nearest open scores, by eval's `mtselect` descriptors and arm C's L1 distance (the map's own features; the UMAP is
not refitted). Provenance of the descriptor code (commit, file hashes) is written into `sky-model.json`.

**Model output:** exactly the final report's list (a), the first ten coherent pieces, unselected (director's ruling,
2026-11-25; docs/PREREGISTRATION.md Amendment 2): s100004, 05, 06, 11, 12, 15, 20, 21, 32, 42 of arm A, best checkpoint
step 788, temperature 1, no prompt, in the report's order. `tools/list-a-xml.py` reads the ids from
`writeup/sources/phase1/main1909/report.json` (`examples.arms.A.first_by_id`, never recomputed) and each sample's ABC
from the generation run the report names, converted with the studio's own loader; `tools/reduce-samples.py` draws
the seven many-voice samples as two-staff reductions (all voices still sound). `tools/check-list-a.py` fails the
build check if the line, the first sample shown, the map's samples or the recorded rule differ from the report.
`tools/list-a-xml.py` and `tools/build-line.mjs` refuse any id that is not phase-one arm A. No v2 or Experiment C output is read.

The halftone roundel ports the maths of the design lane's `halftone()` (`design/gen/illustrate.mjs`) into a shader;
credited on the page as generative art made with the author's own tools.

## Paper and roll materials

From the design lane's material packs (`design/out/materials/` at 6557e6d on claude/intelligent-dubinsky-dcd8c1), real
scans of period objects, each logged with its institution, rights text (CC0, Public Domain Mark or "no known
restrictions") and sha256 in `design/art/SOURCES.csv`: laid paper (d'Ath, Douai 1626, Bibliothèque Sainte-Geneviève),
plate paper (Zumbach, Leiden 1743, Rijksmuseum RP-P-1938-1383, CC0), wove paper (Beethoven Op. 110, Cappi 1822,
Washington University, PDM), cover stock (Maple Leaf Rag, Stark 1899, Washington University, PDM), backlit roll paper
and 16 punches (roll RP 5194, Biblioteca Nacional de España via archive.org, PDM; dated 1916 or later, used as
material only, none of its music shown). `tools/build-materials.py` keeps luminance detail, relief and grain only;
the colour stays the art-direction tokens'. Output `public/materials/` is git-ignored and rebuilt.

## Not used

The design lane's prototype data (`design/out/concepts/_data`, `_media`) is not copied: most of its showcase
encodings are restricted in the public build (Monteverdi, Corelli, Bach, Mozart, Schubert, Chopin, Schumann,
Ryan, and the music21 Maple Leaf Rag; the line uses the PDMX one), and its audio is the studio's FluidSynth renders, not these instruments.
