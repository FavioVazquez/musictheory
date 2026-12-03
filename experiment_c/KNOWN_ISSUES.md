# Experiment C: known issues in the frozen inputs

Each entry is a defect disclosed in C's report or, where its title says "checked", a record of a check that found none. The frozen build (`data/build/c1750-v1`, hashes in its `manifest.json`) and the
protocol (main a208dc7 + Amendments 1-2) stay unchanged; C runs as pre-registered.

## KI-1 (2026-11-27): checked: *ITr is written transposition only; no rows mis-pitched

A record of a check, not a defect: `**kern` stores sounding pitch, so a converter that ignores `*ITr` is correct (director, 2026-11-27). Nothing in C's inputs needs disclosing as an error.

**Question checked (director, 2026-11-27, since retracted).** `data/src/mtdata/kern.py` ignores `*ITr`; would transposing parts (horns, clarinets,
trumpets, treble-8 tenors) then sit at written pitch in the ABC? Experiment C has no vendored copy of the converter.
Its build was derived from v1.4.2 (manifest `derived_from`).

**What was counted.** The 2026-11-27 counts are read-only and use training and evaluation input only, never any C output.
- Every row of the frozen c1750-v1 build whose source is a `.krn` file was checked.
- The source files were read from the data lane's raw tree (`busy-brattain-21ebd2/data/raw`).
- A row counts as affected when its kern source has any `*ITr` other than `*ITrd0c0`.
- The four build files hash as in `manifest.json` (checked 2026-11-27).

| split | rows | kern rows | rows with `*ITr` | notes in those rows |
|---|---:|---:|---:|---:|
| c_train | 3,147 | 3,097 | 22 | 43,221 |
| c_val | 83 | 79 | 5 | 9,599 |
| c_test | 141 | 136 | 2 | 4,656 |
| target (1760-1800, eval only) | 212 | 181 | 0 | 0 |

**Source and composers.** All 29 rows come from `pl-wnifc/humdrum-polish-scores`. The composers are Lechleitner
(12 rows), Budinský (8), Boczkowski (3), Gorczycki (2), M.M. (2), Gallus (1) and Sieprawski (1). The build has no
Brandenburg Concerto rows. The Haydn symphonies (MuseData, 21 rows) are only in the target set, and none of them has
`*ITr`.

**Intervals.** In this corpus `*ITr` is the interval from sounding to written pitch. A row can carry more than one.

| `*ITr` | instrument in | c_train | c_val | c_test |
|---|---|---:|---:|---:|
| d1c2 (written M2 above) | B-flat (clarini, clarinets, a trumpet) | 8 | 2 | 0 |
| d-3c-5 (written P4 below) | F, alto (clarini, litui "in F") | 8 | 1 | 0 |
| d-1c-2 (written M2 below) | D (clarini "in D") | 2 | 1 | 2 |
| d7c12 (written octave above) | tenors (treble-8) | 2 | 0 | 0 |
| d4c7 (written P5 above) | F, low (clarini/litui "in F") | 1 | 1 | 0 |
| d-4c-7 (written P5 below) | G (litui) | 1 | 0 | 0 |

**Finding: none of the 29 rows is mis-pitched.** In these files `*ITr` describes the written part. The notes themselves
are stored at sounding pitch, so a converter that ignores `*ITr` produces the correct sounding ABC. Applying `*ITr`
would be what puts these parts out of key.

How this was checked (`audits/itr/shift.json`):
- Each part was scored by the share of its notes in the scale of the piece's key signature, taken from the other
  parts. This covers 37 non-octave `*ITr` parts with at least 20 notes.
  - As stored, the share is 0.965-1.0 (median 1.0).
  - With the `*ITr` shift applied, it falls to 0.505-1.0 (medians 0.73-0.82).
  - For 0 of the 37 parts does the shift fit better.
- Example: Boczkowski, Veni Sancte Spiritus. Its "Clarino in D" parts carry `*k[f#c#] *D:` like the strings, and
  their notes are e, f♯, a, d.
- The 3 octave-only `*ITr` tenor parts were checked by register.
  - Gorczycki, Sepulto Domino: Tenor I at mean MIDI 60.9 and Tenor II at 57.9, between the bass (51.0) and the alto
    (64.8).
  - Gallus, Regnum mundi: tenor at 58.8.
  - The built ABC voices have the same means, so the ABC copies kern's sounding pitch.
- 18 shorter `*ITr` parts in c_train (under 20 notes) were not scored.

**Unmarked transposing parts** (`audits/itr/unmarked.txt`). These are horn, trumpet and clarinet parts with no `*ITr`.
There are 44 in c_train, 3 in c_test and 116 in the target set's Haydn symphonies.
- For each part, the fit as stored was compared with the best of 13 usual instrument shifts.
- The parts that fit better shifted are in Haydn symphonies 101a, 103b and 104a, plus two c_train cornettino parts.
  - The Haydn parts all prefer the same +3 shift, and their strings prefer it too. The cause is the reference key: each
    movement opens with a minor-key introduction (sym101a: `*k[b-]`, then `*k[f#c#]`). The brass is not the cause.
  - Cornetti are not transposing instruments, and theirs is a small gain from chromatic notes.
- Spot checks found sym099a and sym100a brass spelled at sounding pitch: explicit `e- b- a-` under `*k[]`.

**Effect on C: none expected.** The c_train, c_val and c_test ABC has these parts at sounding pitch, and no target row
is involved. If the converter is changed to apply `*ITr` for other corpora, it must not be applied to these files.
That is the data lane's question; C's build stays frozen either way.

Scripts (read-only; run with `python3 -I audits/itr/<script>.py data/build/c1750-v1 <raw dir>`):
- `count_itr.py`: rows, intervals, sources and composers (`counts.json`);
- `shift.py`: key fit as stored vs with `*ITr` applied (`shift.json`);
- `unmarked.py`: unmarked transposing parts (`unmarked.txt`).
