# OMR hand check (v2): protocol, committed before any scan is compared

Registered rule (FRAME.md section 2, PREREGISTRATION v2 section 2): a seeded 10% of admitted OMR works, at least 50
(hash order, salt `handcheck`), each compared with its scan by a logged checklist; pitch and rhythm error rates with
bootstrap 95% CIs; the imprint on the title page; the hand check never edits a work.

**Implementation note (director, 2026-11-24, not an amendment: nothing changes).** Only 20 OMR movements pass every
gate, so the rule "10%, at least 50" cannot be met. It is read as min(n, max(50, 10% of n)): all 20 are checked, in
hash order `order("handcheck", id)`. The imprint check also covers every admitted item with an n.d. estimated year in
1900-1909 (none outside the 20 can be admitted).

## Checklist (per movement; one row in `handcheck.csv`)

The checked span is the first 8 complete bars of every staff in the movement (a pickup bar is checked and not
counted among the 8), read from the scan pages Audiveris names in `source-sheet-N`. The OMR side is a bar-by-bar
listing of the same bars from the exported MusicXML (`work/v2/handcheck/<id>/omr_bars.txt`, music21 reading).

1. `same_music`: the listing is the music on the scan pages (same piece and passage, every staff present). yes/no.
2. `clefs_ok`, `key_ok`, `time_ok`: clef, key signature and time signature of every staff as on the scan. yes/no.
3. `scan_notes`: sounding notes on the scan in the checked bars (chord tones count separately; rests not counted).
4. `pitch_errors`: a scan note missing from the listing, a listed note not on the scan, or a note with the wrong pitch
   (letter, octave or alteration after key signature and accidentals): one error each.
5. `rhythm_events`: notes and rests on the scan in the checked bars (a chord counts once).
6. `rhythm_errors`: a wrong written value, a lost or extra dot, tie or tuplet, a missing or extra rest: one error each;
   `bar_length_errors`: checked bars whose listed length differs from the time signature (any staff).
7. `imprint`: the year printed on the title page or in the imprint (or "none"), and whether it agrees with the
   catalogue year used for dating (`imprint_agrees` yes/no/no-title-page).
8. `notes`: free text.

## Fail criterion (fixed before checking)

A movement fails the hand check, and is excluded from the build (reported, never edited), if
`same_music` is no, or its pitch error rate (`pitch_errors / scan_notes`) or rhythm error rate
(`rhythm_errors / rhythm_events`) in the checked bars exceeds 10%.

## Reported

Per movement and pooled: pitch and rhythm error rates with bootstrap 95% CIs (10,000 resamples over movements, seed
20261123), the bar-length error share, failures and their reasons, the imprint agreement share (> 5% disagreement
triggers the check of every OMR item's imprint before the build), and the bar-length diagnostic of PREREGISTRATION v2
(share of admitted OMR bars in which some voice under-fills).
