# Known issues: v2 corpus, build 10

Frozen builds keep these issues. Nothing here changes a build. `build/v2/manifest.json` stays SHA-256
`9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b` (Amendment 6 pin), and no pinned file is edited.
Findings after the pin are listed here, newest last, each dated. The matching note for v1.4.2 is
`reports/v1.4.2/KNOWN-ISSUES.md`.

## KI-1 (2026-11-27 UTC): checked: `*ITr` is a written transposition and correctly not applied; 18 parts in 12 source files are encoded at written pitch (source slips)

Source: the studio lane's QA (director, 2026-11-27). The training input was counted read-only, not any model output.
Director ruling (2026-11-27): no converter change in any build, disclosure only.

### Finding

- **Most rows are right.** In Humdrum, `**kern` is encoded at sounding pitch, and `*ITr` records how a transposing part
  is written. Examples: horn in F `d4c7`, clarinet in B-flat `d1c2`, a tenor in treble clef `d7c12`. Ignoring `*ITr`
  is therefore correct. In main1909 train, 1,063 of the 1,093 rows with a sounding `*ITr` part test right (other splits
  in the table below).
- **A few rows are off.** In main1909, 11 train rows and 1 val row hold a part that the source encodes at written pitch
  by mistake. In the ABC, that part is off by a transposing interval. The rows are listed under "Source slips" below,
  and the same 12 rows are in calib1890.
- **Why the ABC shows encoded pitch.** `mtdata.build_scores` converts kern to ABC through music21 10.5.2. music21 keeps
  `*ITr` as an unused tandem, so every part reaches the ABC at its encoded pitch. That is right exactly when the encoder
  followed the sounding-pitch convention.

### Method

The test runs per part, in `scripts/v2/itr_count.py`:

- **Harmony (non-octave intervals).** It takes the share of the part's attacks whose pitch class also sounds in a
  non-`*ITr` kern spine on the same line. It compares three cases: notes as encoded, shifted by +ITr, and shifted by
  -ITr. The best of the three must lead by at least 0.15, over at least 20 attacks.
  - 2,975 non-octave `*ITr` parts have attacks to test. Pooled by interval, as encoded fits 0.72-0.95 of attacks.
  - Shifted by the interval (the better of +ITr and -ITr), they fit 0.00-0.42.
- **Register (octave intervals).** Pitch class cannot tell octaves apart, so mean pitch decides.
  - Tenors marked `d7c12`/`d8c12` average MIDI 57-63, the normal sounding tenor range.
  - Double basses marked `d7c12` average about 34-40; piccolos marked `d-7c-12` average about 90.
- **Key signature (tie-break when harmony cannot decide).** A part whose `*k[]` is the concert key moved by the
  interval reads as written. A part whose `*k[]` is the concert key reads as sounding.

Example, Gallus "Regnum mundi" (`pl-kk--kk-i-15--018`, train). The tenor (`*clefG2`, `*ITrd7c12`) opens on F3 and spans
F3-F4. That is right: the "Basso" (C3 clef) also spans F3-F4, and the alto spans F4-G5. The ABC labels this voice
`clef=treble` (the source clef) rather than `treble-8`, so a renderer draws it below the staff. That is a display
matter, not a pitch error.

### Source slips: parts encoded at written pitch

- **Brandenburg Concerto 1, Trio II** (`musedata__humdrum-bach-brandenburg:kern/bwv1046g`, train). Two horns,
  `*ITrd-4c-7`, encoded without a key signature in an F-major movement.
- **11 pl-wnifc files.**
  - Some parts fit only shifted by +ITr, some only by -ITr.
  - Two carry an `*ITr` their instrument does not have (Violino 2do `d1c2`; Corno in C `d4c7`).
  - These are encoding slips, not a convention.
- **The full per-part list.** In `itr/itr_parts.csv` (`class` starting `written`).

### Cross-check against the studio's list (2026-11-27)

The studio's time-aligned scan tries all 12 shifts on v1.4.2 train only. It lists 13 parts as OFF, in 8 rows: v1.4.2
train rows 10857, 11114, 11159, 11312, 11313, 11486, 14432 and 14495 (its file `itr-off.tsv`).

**Both lists (5 files):**
- Lessel, Msza B, Credo (10857).
- Maader, Requiem in Es, Requiem and Dies irae (11312, 11313).
- Stefani, Msza in Es no. 3, Credo (14432).
- Stefani, Polonez z dawnych lat (14495).

For Lessel and both Stefani files, the studio's best shift equals the part's own `*ITr` interval, mod 12. For Maader it
does not: the studio finds a shift of 5 semitones, while this script found -ITr = +3. The parts are off either way; the
size of the error differs between the two tests.

**Studio only (3 files).** These parts are off by an interval other than their `*ITr`, which a ±ITr test cannot see,
and this script's key-signature tie-break read them as sounding. Add them to the slips.
- Elsner, Missa in B op. 47, Gloria (11114). Horn 2, labelled "in Es", carries the F-horn `*ITrd4c7` and sits 2
  semitones high.
- Engel, Symfonia in d, Allegro (11159). Horn 1 in F `d4c7`.
- Rygall, Dum natus esset, aria (11486). Both horns in D `d-1c-2`.

**This script only (7 files):**
- Brandenburg BWV 1046g (5876), by key signature. The studio's aligned scan found too few aligned notes; its earlier
  key-signature pass also read it as written.
- Three files by key signature alone, where harmony could not decide and the studio's scan reads sounding. These are
  the weakest calls in this list:
  - Elsner, Missa in A op. 81, Kyrie (11123), clarinet 1 in A.
  - Kreith, Partita, Presto (11293), clarinet 1.
  - Moniuszko, Jawnuta, tercet no. 8b (14671), horns.
- Two files by harmony, which the studio could not compare (spine splits):
  - Staromiejski, Vesperae de sanctis, Domine (13009), Violino 2do.
  - Moniuszko, Sonety krymskie, Epilog (14527), horns in F.
- Moniuszko, Litania ostrobramska, Rosa mistica: a val row. The studio scanned train only.

**Union.** 15 files: the 12 here plus the studio's 3. None has been checked against the printed sources or by ear.
The director's ruling stands: no correction table, because a per-part fix would be an editorial guess without the
sources. The studio's atlas covers these scores.

### Counts (rows; a row is counted in each split that holds it)

- **Declared** = the source file has a non-zero `*ITr` on a kern spine.
- **With notes** = such a part has at least one note. A declared part that is tacet in the movement changes nothing:
  this accounts for 141 of the 1,234 main1909 train rows.
- The last four columns split the "with notes" rows:
  - **Sounding** = every `*ITr` part tested at sounding pitch, so the ABC is right.
  - **Written** = at least one part is at written pitch, so the ABC is wrong in that part.
  - **Untested** = at least one part could not be decided.
  - **Octave only** = every `*ITr` part is an octave part (|c| = 12).

| Build | Split | Rows | Kern rows | Declared | With notes | Sounding | Written | Untested | Octave only |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v2 build 10 | main1909 train | 20,314 | 11,699 | 1,234 | 1,093 | 1,063 | 11 | 19 | 76 |
| v2 build 10 | main1909 val | 932 | 471 | 45 | 39 | 38 | 1 | 0 | 7 |
| v2 build 10 | main1909 test | 1,109 | 578 | 45 | 42 | 40 | 0 | 2 | 7 |
| v2 build 10 | calib1890 train | 15,778 | 9,124 | 1,214 | 1,073 | 1,044 | 11 | 18 | 72 |
| v2 build 10 | calib1890 val | 679 | 331 | 45 | 39 | 38 | 1 | 0 | 7 |
| v2 build 10 | calib1890 test | 853 | 437 | 45 | 42 | 40 | 0 | 2 | 7 |
| v2 build 10 | eval_only reference_post1911 | 578 | 541 | 0 | 0 | 0 | 0 | 0 | 0 |
| Experiment C c1750-v1 | c1750 train | 3,147 | 3,097 | 22 | 13 | 13 | 0 | 0 | 2 |
| Experiment C c1750-v1 | c1750 val | 83 | 79 | 5 | 5 | 5 | 0 | 0 | 0 |
| Experiment C c1750-v1 | c1750 test | 141 | 136 | 2 | 2 | 2 | 0 | 0 | 0 |
| Experiment C c1750-v1 | eval_only target_1760_1800 | 212 | 181 | 0 | 0 | 0 | 0 | 0 | 0 |

- **The control.** The score-only control trains on the main1909 score stream, so its counts are the main1909 rows.
- **Experiment C.** Its build (manifest `5276c16a...`) is derived from v1.4.2 and keeps v1.4.2's ABC, so it has the
  same converter. Every one of its `*ITr` rows tested at sounding pitch.
- **Sources.** All "with notes" rows are pl-wnifc except the one Brandenburg row (main1909 and calib1890 train).
- **Share of notes.** The 1,093 main1909 train "with notes" rows hold 3.20 M of 15.13 M notes. Only the written-pitch
  parts are off, and those are 18 parts in 12 files.

Rows by interval, main1909 train, "with notes" (a row with two intervals counts under both):

- `d1c2` (up major 2nd) 362, `d-1c-2` 207, `d5c9` (up major 6th) 172, `d6c10` (up minor 7th) 164, `d4c7` (up perfect
  5th) 160, `d2c3` 100, `d3c5` 91, `d-2c-3` 73.
- `d8c12` 60 (a nominal diminished 9th, 12 semitones: the Polish encoders' octave), `d7c12` (octave) 28, `d-3c-5` 21,
  `d5c8` 19, `d-2c-4` 12, `d1c1` 9, `d-4c-7` 8, `d2c4` 5, `d-1c-1` 2, `d-7c-12` 2.
- One each: `d6c9`, `d-6c-10`, `d5c7`, `d8c13`, `d-8c-12`, `d6c11`.

### Effect

- **Training input.** 12 rows in main1909 (11 train, 1 val), and the same 12 in calib1890, hold 18 parts a
  transposing interval off. With the studio's 3 extra files, that is 14 train rows and 1 val row per experiment. This
  is noise in a few horn, trumpet and clarinet lines. It is not a date or leakage issue.
- **Evaluation.** No test row is at written pitch; 2 test rows per experiment are undecided. The eval-only
  references carry no `*ITr`.
- **Frozen builds keep it.** v1.4.2, v2 build 10 and Experiment C's c1750-v1 are not rebuilt.

### Files

- `scripts/v2/itr_count.py`: read-only, runs in about 5 s:
  `.venv/bin/python -I scripts/v2/itr_count.py --out reports/v2/itr --expc <c1750-v1 build dir>`
- `itr/itr_rows.csv`: every "with notes" row by split, with its file verdict. SHA-256
  `b4b40ac0d061fe91d8d2368e2aa4045f10966b6ddf2ac59af42b96798c1faa83`.
- `itr/itr_parts.csv`: every `*ITr` part with its harmony fits, mean pitch, key signatures and class. SHA-256
  `d4ae152eb03c97afe6dad565363339cdacc0f5c4b42970621c05a4a206221ed5`.
- `itr/itr_summary.json`: SHA-256 `6fe769c5c4304af4f3ecbed01d64dcd97601738aaae780ac28c8d8303d94c437`.

### Future builds

No converter change (director ruling, 2026-11-27). Ignoring `*ITr` is correct for kern, and the slips are disclosed
here rather than corrected.
