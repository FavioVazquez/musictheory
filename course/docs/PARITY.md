# Chapter parity with the pilot (chapter 11)

Owner review, 2026-11-24: the newer chapters should be as complete as the pilot, "From ragtime to jazz". This table
lists every element the pilot has and where each built chapter stands. Counts come from each chapter's
`chapter.json` and `text.md` (counted on 2026-11-24 from the committed files). "n/a" carries its reason.

| element | ch 11 | ch 0 | ch 1 | ch 8 | ch 12 | ch 13 |
|---|---|---|---|---|---|---|
| hero figure | yes | yes | yes | yes | yes | yes |
| opening timeline events | 12 | 15 | 12 | 13 | 10 | 13 |
| story scenes | 2 | 5 | 5 | 5 | 5 | 8 |
| figures in the story | 5 | 4 | 6 | 10 | 6 | 6 |
| guided records | 4 | 4 | 3 | 4 | 4 | 0 |
| listening moments | 31 | 35 | 30 | 32 | 34 | 0 |
| tap quizzes | 2 | 2 | 2 | 1 | 3 | 0 |
| synced scores (any) | 1 | 1 | 2 | 1 | 0 | 0 |
| score synced to a real recording | 1 | 1 | 0 | 1 | 0 | 0 |
| two-way demos | 2 | 3 | 3 | 3 | 3 | 0 |
| band instruments | 8 | 10 | 8 | 9 | 9 | 0 |
| instruments with a real excerpt | 8 | 10 | 1 | 8 | 9 | 0 |
| turning points | 3 | 4 | 4 | 4 | 3 | 6 |
| deeper items | 2 | 2 | 2 | 2 | 2 | 1 |
| key works | 7 | 6 | 11 | 9 | 10 | 14 |
| bridges | 3 | 2 | 3 | 2 | 3 | 2 |
| meanwhile items | 24 | 18 | 25 | 22 | 25 | 25 |
| meanwhile items with images | 14 | 15 | 21 | 19 | 12 | 5 |
| glossary terms | 12 | 18 | 15 | 14 | 15 | 12 |
| sources | 64 | 57 | 79 | 74 | 60 | 118 |

(Chapter 11 writes its six scenes in two text blocks, so its scene count reads 2.)

## Not applicable, and why

- **Score synced to a real recording.**
  - Chapter 1: the only open encodings of its repertoire (Mutopia) are synced as our own renders; no open encoding of
    Caccini's "Amarilli" exists to sync to the 1923 record.
  - Chapter 12: its pieces (Handy, Bradford, Oliver and Armstrong, Austin) have no open engraving that is public domain in both
    the US and the EU (scores are rendered only when the composer died more than 70 years ago), so no score is shown.
  - Chapter 13: plays no music.
- **Instruments with a real excerpt (chapter 1).** The course ships only recordings that are public domain in the US
  or released as CC0 / Public Domain Mark; no such recording features the cornett, sackbut, viol, theorbo or chamber
  organ. The voice has its excerpt; the other instruments say they are General MIDI stand-ins.
- **Chapter 13 (context only).** No guided records, demos, explorer or quizzes by design (MAP.md: "no reproduced
  music"). Most art after 1925 is still in copyright, so most of its timeline items are described without images.
- **Instrument without an excerpt (chapter 8, bass drum).** No period record exposes it clearly; its card says so.

## Rules that keep it so

- The build fails if a chapter's opening timeline has fewer than 10 events or leaves a gap over 15% of its span
  (at least 3 years) (`check_era_line` in `src/course/build.py`).
- `scripts/check-layout.sh` fails if any scene's margin column (notes, figures) runs past its text by more than the
  tolerance at 1440 and 1280 px.
- Drafting briefs ask for this table's elements (content/SCHEMA.md and the lane's briefs).
