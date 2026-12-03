# Lesson 8, "A page you have never seen": what was measured (reading lane, 2026-11-29)

Sources: course/content/reading/scores/la-native.ly (Mutopia 679, public domain) and wilder-reiter.ly (Mutopia 655,
CC BY-SA 2.5), each with its provenance header. Read through the studio's own loader (studio.load.load_path, used
read-only) into MusicXML, then bar by bar (reading lane's dump-bars.py), and engraved with studio.engrave.engrave to
look at the page (rasterized and viewed). MusicXML as converted 2026-11-29: la-native sha256 4eef7687…, 17 measures
(pickup 0 + 1-16); wilder-reiter sha256 1d88a28e…, 33 measures (pickup + 1-32).

## Studio's guides (2026-11-30, studio 8282d73)

Studio built both guides (studio/out/reading/la-native and wilder-reiter in its worktree; build.json pins the .ly
sha256 of 008286c), with words and marks on. Checked against them (handoff/lanes/reading-music-work/l8-dump.py, the
guides' notes.json bar by bar): every note a round or cue names is there, in the bar named (La Native bars 1, 4, 7, 8,
13-16; Wilder Reiter 1, 3, 9-10, 17-19, 24).
- La Native: Fine over bar 8's last note, D.C. over bar 16's last note, double bar lines at bar 8 and at the end
  (studio 0bfcf0d). The render plays the road map, roadmap "0-16,1-8": bars 0-16, then 1-8 (47.8 s); the page says so
  (track "rec"). Quarter = 91 (eighth = 182, the .ly's MIDI block): a bar is 1.978 s. Bar 14's right-hand fermata is
  drawn below the chord (studio's reader ignores ^ on fermatas; studio offered to fix it).
- Wilder Reiter: the guide keeps the repeat sign, so the bars are the printed ones; the :| inside bar 8 and the || inside
  bar 16 split those bars into 8/8a and 16/16a (8a and 16a hold the upbeat eighth). It plays 0-8 twice, then 8a-24
  (37.7 s). Quarter = 152 (the .ly's MIDI block): a bar is 1.184 s. "vif", staccato dots, slurs and the dynamics (mf,
  sf) are drawn (studio b349921); no round asks about them.

## Clef at the return (2026-11-30, course-review S5)

Course-review (LESSON8-REVIEW, faf633c) saw that the .ly has no `\clef treble` before printed bar 17 although bars
1 and 5 (and 21 in the return) have one for the same A-C chords, and that its `\clef bass` at bar 19 changed
nothing. Two prints checked (scans viewed, 2026-11-30): Peters, Leipzig, plate 7000 (IMSLP #92512, PDF p. 9; the
typesetter's source; sha256 3291ebc9…) and the first edition, Schuberth, Hamburg, 1849, plate 1232 (IMSLP #300406,
PDF p. 10; sha256 31056faa…). Both: after the double bar the lower staff has an eighth rest, then a treble clef;
bars 17-18 in treble; a small bass clef at the end of bar 18; treble again at the end of bar 20 for 21-22; bass for
23-24. The .ly now restores the clef (header records it). Cold round 4 asked for bar 17 in the bass clef; it now
asks for bar 19's chord after the small bass clef (span bars 19-21, 30.987-34.539 s). Studio re-renders the guide
from the corrected .ly (times unchanged: a clef has no duration).

## Seconds (2026-11-30, reading lane)

Converted from the two guides' notes.json with handoff/lanes/reading-music-work/resolve-bars.py (first pass of each
bar; a span ends where the next played bar starts). La Native bar starts: 0 0.0, 1 0.330, 4 6.264, 8 14.176, 9 16.154,
12 22.088, 13 24.066, 15 28.022, 16 30.0, 16 ends 31.978. Wilder Reiter: 1 0.197, 3 2.566, 4 3.750, 9 19.145,
12 22.697, 17 28.618, 20 32.171, 21 33.355. Widened for the 3 s clip minimum (two bars are 2.4 s): practice read bar 1
lower staff bars 1-2 -> 1-3, bars 9-10 -> 9-11, bar 17 bars 17-18 -> 17-19. Scene 3's highlights (bars:8-8,
bars:16-16) are score spans and stay in bars.

## La Native (MusicXML, bar by bar)

| Bar | Upper staff (treble) | Lower staff (bass) | Used in |
|---|---|---|---|
| key/time | fifths 2 (F♯, C♯: D major), 6/8, both staves | same | scene 1, read-aloud |
| 0 | F♯4 16th, G4 16th (pickup, an eighth's worth) | eighth rest | scene 1 highlight, now-you-can-read |
| 1 | A4 e., B4 s, A4 e, A4 e., B4 s, A4 e | D3 F♯3 A3 D3 F♯3 A3 (eighths) | scene 2, practice 1 |
| 3 | as bar 1 | C♯3 E3 A3 C♯3 E3 A3 | scene 4 |
| 4 | E5 E5 A4 A4 F♯4 G4 (six eighths) | C♯3 E3 A3, chord A2+C♯3+A3 eighth, eighth rest, eighth rest | scene 2, scene 4 highlight, practice 2 |
| 7 | F♯5 e., E5 s, D5 e, A4 e., D5 s, C♯5 e | D3 q, F♯3 e, A3 q, A2 e | — |
| 8 | D5 q, D4 e, D4 q. (+ `\bar "||"` and Fine in the .ly) | D3 q., D2 q. | scene 3, practice 4 |
| 13 | grace D5 16th + E5 16th, then F♯5 e., E5 s, D5 e, F♯5 e., E5 s, D5 e | D3 F♯3 A3 D3 F♯3 A3 | scene 5 |
| 14 | G5 e, F♯5 e, E5 e, chord A4+C♯5+E5+A5 q with fermata, G5 e | C♯3 E3 A3 (eighths), chord A2+C♯3+E3+A3 q. with fermata | scene 5 |
| 15 | F♯5 e., E5 s, D5 e, A4 s, D5 e., C♯5 e | D3 q, F♯3 e, A3 q, A2 e | practice 3 |
| 16 | D5 q, D4 e, D4 q. (+ D.C. on the last note in the .ly) | D3 q, D2 e, D2 q. | scene 1 (ends on D), scene 3 |

Staff positions (treble lines E4 G4 B4 D5 F5, spaces F4 A4 C5 E5; bass lines G2 B2 D3 F3 A3, spaces A2 C3 E3 G3):
A4 second space; D3 middle line; F♯3 fourth line; A3 top line; C♯3 second space; E5 top space; F♯4 bottom space; G4
second line; D2 the space just under the first ledger line below the bass staff (E2 on that ledger line). D2 is the
lowest note of the piece (bars 8 and 16). Engraving viewed 2026-11-29: lower-staff eighths beamed in threes; bar 4's
upper eighths beamed in two threes; bar 1's dotted eighth and sixteenth joined by a beam with a short second beam;
two small grace notes before bar 13; fermatas on bar 14's chords in both staves.

## Wilder Reiter (printed numbering: pickup + 24 bars, the first 8 under a repeat sign)

Studio's guide shows the page as printed (repeats="signs", studio 2026-11-29); the loader's MusicXML writes the
repeat out (32 bars), so its bars 17-18 are printed 9-10 and its 25-32 printed 17-24. Rows below give printed bars
(loader bar in brackets).

| Bar | What | Used in |
|---|---|---|
| key/time | fifths 0, 6/8; pickup E4 eighth | cold 1 |
| 1 | lower staff: clef change to treble (G2) at the start of bar 1; chord A3+C4 eighth on beat 1 (A3 on the second ledger line below the treble staff, C4 on the first); upper: A4 E4 A4 C5 A4 C5 | cold 2 |
| 3 | upper: B4, G♯4 with a sharp (acc:sharp), C5, B4, G♯4, E4; lower: clef back to bass | cold 1 |
| 9-10 (17-18) | lower (bass clef): F3 C3 F3 A3 F3 A3 / C4 A3 D4 C4 A3 F3, six eighths a bar; upper: chords C4+F4+A4 and F4+A4 with rests | cold 3 |
| 17 (25) | lower: chord A3+C4 eighth on beat 1. TREBLE clef after the correction of 2026-11-30 (see "Clef at the return"); the Mutopia file as fetched left it in the bass clef | (was cold 4) |
| 19 | lower: chord E3+G♯3+B3 quarter on beat 1, bass clef (the small clef at the end of bar 18): E3 third space, G♯3 fourth space, B3 space above the top line; in treble the same places read C5 E5 G5 | cold 4 |
| 17-24 (25-32) | upper staff identical to bars 1-8 (A4 E4 A4 C5 A4 C5 / E5 C5 F5 E5 C5 A4 / B4 G♯4 C5 B4 G♯4 E4 / ...) | cold 5 |
| 24 (32) | upper: A4 E4 G♯4 A4, eighth rest: ends on A | cold 1 |

The .ly (wilder-reiter.ly) confirms: `\key c \major`, `\time 6/8`, `\partial 8`, lower staff `\clef treble` before bar 1
and `\clef bass` before bar 3; the last section of the lower staff starts without a treble clef (as fetched; corrected 2026-11-30, see "Clef at
the return").
