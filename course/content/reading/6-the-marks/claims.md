# Claims: Reading music, lesson 6 (Chopin, Waltz in C-sharp minor, Op. 64 No. 2: the marks)

Written 2026-11-29; review fixes (reviews/L6.md) applied 2026-11-29; re-checked 2026-11-29 against the corrected
engraving (studio 414579c, score.svg sha256 1a73d197…, sync.json sha256 c0260a71…): accents, hairpins, every cited time
(MEASURE.md, "Re-checked for studio 414579c"). One claim per line with its source id (lesson.json `sources`). "score" claims are read from the
engraving `work/reading/waltz-op64-2/index/score.svg` (Verovio; studio 414579c), parsed per g.measure, cross-checked
with the corrected MusicXML it was engraved from and with the first-edition scan (IMSLP #400822; bars 0-3 and 39 viewed
on the scan, the rest from the studio's edition check, handoff/lanes/studio-reading/chopin-edition-check.md in the
studio worktree). Times are in MEASURE.md. Web sources opened 2026-11-29.

## History

- Chopin composed the Op. 64 waltzes in 1846-47. [imslp-op64]
- The first French edition was published in Paris by Brandus, [1847], plate B. et Cie. 4743 ("first French edition": Breitkopf and Wessel issued first editions too; wording as in lesson 7). [imslp-op64, brandus-1847]
- Our score was engraved from a PDMX MuseScore/MusicXML transcription, corrected bar by bar against the first French edition; its fingerings were removed, and its "Più mosso" at bar 33 deleted. [score-chopin-op64-2-pdmx] (studio build.json and tools/reading/fix_waltz.py: "the transcriber's fingerings ... removed"; edition check item 7: delete "Più mosso" at 33)
- The PDMX collection on Zenodo (record 15571083) is CC BY 4.0 (Long, Novack, McAuley, Berg-Kirkpatrick, 2025); this file's licence in the PDMX metadata is CC0 (no licence conflict). [score-chopin-op64-2-pdmx] (fact-check 2026-11-29; studio build.json 6c0423c: "cc-zero", licence_conflict False)
- Some later editions print "Più mosso" at bar 33; the first French edition does not. [brandus-1847, score-chopin-op64-2-pdmx] (edition check §3: "Bar 33 has no 'Più mosso'"; the PDMX transcription had it; fact-check 2026-11-29: Wikipedia labels B "più mosso". "Some", not "most": the fact-check's wording)
- Olga Gurevich recorded the waltz for Musopen's "Set Chopin Free" project, about 2014. [media row rec-chopin-op64-2-gurevich; web source: Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Chopin_-_Waltz_No._7_in_C-sharp_minor,_Op._64_No._2_(Olga_Gurevich).flac]

## Terms (general)

- Tempo words are most commonly in Italian, because Italian was the language of most composers when these descriptions became commonplace (text: "the language in which these words first became standard"). [wiki-tempo]
- più = more; lento = slow; Più lento = more slowly (derived from the two glossary entries). [wiki-glossary]
- Tempo giusto: at the right speed, in strict tempo ("at a consistent speed, at the 'right' speed, in strict tempo"; glossary: "strict, exact, right"). [wiki-tempo, wiki-glossary]
- Poco ritenuto: held back a little, at once rather than gradually (Tempo: ritenuto "slightly slower, but achieved more immediately than rallentando or ritardando", "temporarily holding back"; glossary: "Suddenly slower, held back"; poco: "little"). [wiki-tempo, wiki-glossary] (opened 2026-11-29, Tempo oldid 1387373427)
- Più mosso: "more movement; faster". [wiki-tempo, wiki-glossary]
- Tempo primo: resume the original (first) tempo. [wiki-tempo, wiki-glossary]
- Più lento "means slower than the music just before, not a number of beats a minute" (più = more: a comparison; tempo words are given instead of or beside a metronome mark). [wiki-glossary, wiki-tempo]
- Rubato: Italian for "stolen time"; a slight speeding up and slowing down at the soloist's discretion. [wiki-rubato]
- Chopin is often mentioned in the context of rubato. [wiki-rubato]
- His pupil Carl Mikuli wrote that in Chopin's rubato "one hand, the accompanying hand, always played in strict tempo" while the singing hand hesitated or entered ahead of the beat. [mikuli-1879] (Mikuli's preface, Leipzig: Kistner, 1879, as quoted in Wikipedia "Tempo rubato", Quotations section, ref. 26; opened 2026-11-29, oldid 1385900637)
- A modern study (Rosenblum, as cited by Wikipedia) says the accompaniment stayed "at least relatively, if not strictly, in time". [wiki-rubato] (intro, ref. 7)
- Chopin wrote the term rubato in fourteen different works. [wiki-rubato]
- Dynamics: the variation in loudness; pp pianissimo very quiet, p piano soft, f forte loud, ff fortissimo very loud. [wiki-dynamics]
- Dynamic markings are always relative, never a precise level of loudness ("Dynamic markings are always relative."). [wiki-dynamics] Not claimed: that a dynamic holds until the next mark (the reviewer's wording; not found on the Dynamics page, 2026-11-29): the text says only that the score prints no other letter.
- Hairpins (read left to right): crescendo, two lines opening to the right; diminuendo/decrescendo, open on the left closing to the right; the words crescendo and diminuendo are also used. [wiki-dynamics]
- A slur: notes it embraces played without separation (legato), usually of different pitches; a tie joins adjacent notes of the same pitch into one longer note; a curve between two same-pitch notes can still be a slur, and then the second is played again (as lesson 3 says of the Fifth's edition). [wiki-slur, wiki-glossary]
- Legato: joined, smoothly connected. [wiki-glossary]
- Accent mark: "indicates a louder dynamic and a stronger attack to apply to a single note"; the horizontal wedge > is the most common accent mark (text: "play that note louder than the notes around it"). [wiki-accent] (opened 2026-11-29, oldid 1386235373)
- Staccato: Italian for "detached"; a dot above or below the note; a shortened note separated from the next. [wiki-staccato]
- The sustain (damper) pedal is to the right of the other pedals and raises all the dampers so the strings keep vibrating after the keys are released. [wiki-piano-pedals]
- "Ped." marks where the sustain pedal goes down, an asterisk where it is lifted; "A common symbol for this is a horizontal line below the grand staff, which lifts up and down with the pedal." [wiki-sustain] Our engraving's release sign (SMuFL E655) is drawn star-like, not as ✱: the text calls it "a star-like sign" / "the release sign".
- Variable pedal mark: "Initial depress and final release are indicated by the short vertical lines"; the horizontal line keeps the pedal down; "The inverted 'V' (Λ) shape indicates the pedal is to be momentarily released, then depressed again." (text: upright strokes, a line, a ^ notch for a quick change). [wiki-symbols] (opened 2026-11-29, oldid 1375796548). No history or dates for the signs are claimed.
- Fingers are numbered 1 to 5 on each hand, thumb 1 to little finger 5. [wiki-fingering]

## What the score shows (score.svg, checked against the first edition)

- The tempo words, all above the upper staff (g.dir): "Tempo giusto." at bar 0, "Più lento." at 65, "poco ritenuto." at 93, "Più mosso." at 98 and 162, "Tempo primo." at 130; six in all; no "Più mosso" at bar 33. [brandus-1847] (edition check §3; SVG g.dir texts per measure)
- No "rubato" is printed; the only words over the music are those six tempo markings. [brandus-1847] (edition check §3; the MusicXML has no other words)
- The only dynamic letters are three pp (hairpins are dynamics too), at bars 49, 114 and 178; no opening dynamic. [brandus-1847] (SVG: 3 g.dynam, glyph E52B, in bars 49, 114, 178; edition check §3)
- pp is drawn between the staves (g.dynam y between the two staves of bar 49).
- Each pp comes just after the right hand's climb to its highest note (bars 48, 113, 177: C♯7 under the octave sign). [score]
- An octave sign, drawn as a plain "8" (SMuFL E510) with a dashed line ending in a short hook (not "8va"), starts in bar 47 and in bar 192; the notes under it are printed an octave lower than they sound. [score-chopin-op64-2-pdmx] (SVG g.octave E510 inside bars 47 and 192; lesson 7 teaches it)
- The score draws the edition's hairpins, all 77 (27 crescendo, 50 diminuendo), each from the first beat of its first bar to the last beat of its last bar; the transcription's own hairpins were replaced (the ones at bars 5-6 and 19-20 are gone; bars 130-161 now have the edition's). [brandus-1847, score-chopin-op64-2-pdmx] (SVG 414579c: 77 g.hairpin + 8 "spanning" continuation pieces across line breaks; bars read from the polyline x against each line's bar lines; the list matches the edition check's hairpin list item by item. Not stated in the text beyond the bars it names.)
- Hairpins under bars 9-16: crescendo in bar 10, crescendo from bar 12 into 13 (to the end of bar 13, the line's last bar), diminuendo from bar 14 to 16. [brandus-1847] (SVG 414579c polylines: bar 10 point 10440 → open 12762; bar 12 point 15237 → open 20585; bar 14 open 1979 → point 11397; edition check lists cresc 10, 12->13, dim 14->16) No hairpin in bars 9, 11 (the text names only 10, 12-13, 14-16).
- The opening has hairpins from its first note: a diminuendo from the pickup (bar 0) to bar 2, then crescendos in bars 3, 4, 7 and 8; and no dynamic letter (deeper-dynamics: "a closing one runs from the pickup to bar 2"). [brandus-1847] (SVG 414579c g.hairpin qu6xavf, owned by bar 0, open end x 2213 → point x 7930 in bar 2; edition check: "dim 0->2 (starts under the end of the pickup and ends at the start of bar 2)"; the render pair's score.svg draws the same five hairpins in bars 0-8)
- Bars 41-44: a diminuendo hairpin in each bar; bar 45: a diminuendo from bar 45 to bar 48 (continues onto the next line, which starts at bar 47). [brandus-1847] (SVG 414579c: one dim owned by each of 41-44; bar 45's runs to the line end, continuation piece pmnywg0 over bars 47-48; edition check: "each of 41-44", "45->48")
- The first note (bar 0, G♯4) is tied to the G♯4 of bar 1 and starts a slur that ends on bar 2's first right-hand note. [brandus-1847] (SVG bar 0: g.slur + g.tie, tie data-startid szmrlyf → ld8vgjr (414579c ids; mdz0wpn → g4ralvq before); MusicXML m0 slur-start + tied-start, m2 slur-stop; scan p. 2 viewed)
- Bars 34-38 each have one slur, from the bar's first eighth note to its last. [score] (MusicXML slur start at onset 0 and stop at onset 60 of 72 in m34-m38; SVG one g.slur in each)
- A slur from the second note of bar 39 (G♯3) to the last note of bar 41. [score] (MusicXML m39 slur-start at G♯3, m41 slur-stop; the scan shows the long slur starting in bar 39)
- About a hundred slurs in the score (MusicXML: 206 slur start/stop elements = 103 slurs; SVG 414579c: 103 g.slur + 20 continuation pieces across lines). [score]
- Bars 39-41: the right hand drops to G♯3 and climbs more than two octaves, to A5 in bar 41 (G♯3 to A5 = two octaves and a semitone). [score]
- An accent (>) under the second note of bar 39, the low G♯3 the climb starts from, and under the same note in bars 104 and 168, where the same climb begins (bar 104: G♯4 G♯3 D♯4 G♯4 A4 G♯4, as bar 39). [brandus-1847] (SVG 414579c g.artic E4A1 inside the g.note of the second right-hand note, data-pname g, data-oct 3, in each bar: bar 39 u167xq94, bar 104 h1b78imu, bar 168 s2fo2pq; the accent glyph sits below its notehead (y 29326 vs 29169 in bar 39); sync: bar 39's G♯3 at 53.923 s, midi 56, staff 1; the first edition prints it on the G♯3: scan p. 3 viewed; edition check §3 "an accent on the G♯3") Text: "under the second note of bar 39, the low G♯" (scene 4 prose, highlight answer, cue 53.772, artic highlight answer). The earlier engraving (studio 6c0423c) drew it under the first note; corrected in 414579c.
- The same climb repeats later in each B section (bars 55, 120, 184) without an accent. [brandus-1847] (SVG: no g.artic in bars 55, 120, 184; notation review 2026-11-29)
- Staccato dots over the high C♯ (written C♯6 under the octave sign, sounding C♯7) in bars 48, 64, 113, 129, 177 and 193, and over a left-hand chord in bar 94 (G4, B♭4, E5, beat 3). [brandus-1847] (SVG g.artic E4A2 = staccato above; edition check §1 bar 64 "C♯7 (8va) with a staccato dot", §3 8va list, §4 bar 193)
- The high C♯7 is the highest note of the waltz (midi 97, the maximum of all 1899 sync rows). [score]
- Bar 48 right hand: C♯7 quarter, a quarter rest, then G♯4 on beat 3, leading into bar 49. [score; scan p. 3]
- Bar 48 left hand: low C♯3 on beat 1 (sync row auxtxyz in 414579c, midi 49, 61.515), then the chord G♯3 E4 on beat 2 (62.241); the bar's Ped. holds the C♯ under that chord. [brandus-1847, wiki-piano-pedals; sync] Not claimed: that the pedal makes the high C♯7 ring on (the notation review: its string has no damper, so the pedal does not change it). The "no damper" explanation is left out: not found on Wikipedia Piano, Piano pedals or Action (piano) (checked 2026-11-29).
- The C♯7 of bar 193 is the right hand's last note. [score]
- 10 articulation marks in all: 3 accents + 7 staccatos. [score]
- Pedal: almost every bar has Ped. on the first beat and the release sign about the third beat, before the next bar; written out every time. [brandus-1847] (edition check §3)
- No pedal in bar 4 (also 0, 12, 16, 18, 22 among others; 34 bars in all, "some thirty"). [brandus-1847] (SVG: no g.pedal in those measures; edition check §3 list)
- Bar 45 has Ped. and its ✱ comes in bar 46. [brandus-1847] (SVG bar 45 E650, bar 46 E655; edition check "45 -> ✱ in 46")
- Bar 49 has no pedal mark; bars 50-61 each have Ped. and ✱. [brandus-1847] (SVG; edition check list)
- Bars 41-44 each have Ped. and ✱. [brandus-1847] (SVG)
- Bar 48 and bar 193 each have Ped. and ✱. [brandus-1847] (SVG; edition check: neither is in the no-pedal list)
- Our score draws every pedal mark of the edition (SVG 307 g.pedal; the corrected MusicXML wrote the pedal out from the edition check's list). [score-chopin-op64-2-pdmx]
- Bars 1-8 are each written to fill the same time (one full bar each; 3/4 is lesson 7's to name). [score]

## The recording and the render (MEASURE.md)

- Bars 53-60 take about 6 s (6.130); bars 65-72 about 9 s (9.055); per bar they average 0.766 s ("0.77") and 1.132 s ("1.13"). [sync]
- Bars 130-137 take 12.0 s; bars 1-8 11.8 s. [sync]
- Gurevich's bars 1-8 range from 1.25 s (bar 6) to 1.78 s (bar 1); bars 0-8 take 12.4 s; the render's take 12.5 s, 1.5 s per bar. [sync; pedal.json]
- Bar 32 lasts 2.6 s, bar 33 1.5 s, bar 34 just over 1 s (1.057); bars 35-47 each last under a second (0.806-0.981; bar 48 is 1.045), quicker than the opening (bars 1-16: 1.16-1.78 s). [sync]
- Bar 94 lasts 1.5 s, bar 97 more than 2 s (2.269), bars 92, 93, 95, 96 about 1 s each (0.940, 1.004, 0.876, 1.063), all inside the practice clip 108.7-116.5 (bars 92-97). Offered as her reading, not as caused by the mark. [sync]
- Bars 9-16 grow to their loudest at bars 12-13 and fade through 16; bars 45-50 are softest at bars 48-49 and grow at 50. [measured RMS, MEASURE.md]
- In bars 0-2 the first note sounds once and is held into bar 1 while E5 enters above at 0.766 s. "Once" is read from the tie in the score; on the recording E5 and the bass C♯2 enter at the same moment, so a fresh attack on G♯4 could not be told apart by level, and none is claimed beyond the score. [score; sync]
- The render pair: same notes, speed (120 quarter notes a minute) and loudness (-23 LUFS each); with pedal, CC64 down at each Ped. (seven), none in bar 4. [pedal.json, loudness.json]
- With the pedal, bar 1's low C♯2 rings on under the next chord; without, it stops; bar 4 sounds the same in both. [measured low-band energy, MEASURE.md]
- Each pp is one bar after the high C♯ and starts the second half of a B section (B sections 33-64, 98-129, 162-193; pp at 49 = 33+16, 114 = 98+16, 178 = 162+16; high C♯ in bars 48, 113, 177). [score; sections as lesson 7]
- The first French edition prints a few fingering numbers (bars 78 and 79, for instance). [brandus-1847] (notation review 2026-11-29, item 18, from the scan; not re-viewed by this pass)
- The render's piano is a different sound from Gurevich's piano (studio render; the text tells the reader to compare timing only). [render]

## Practice round, tie or slur (added 2026-11-29, course-review TRANSFER.md should-fix 7)

- Bar 9 RH: slur from A4 to G♯4; G♯4 tied to G♯4 at the start of bar 10 (MusicXML tie-start/tie-stop); a new slur starts
  on bar 10's second G♯. score.svg (studio 414579c): bar 9 one slur and one tie, bar 10 one slur. Clip 12.55-16.5
  (bar 9 at 12.579, bar 12 at 16.562). [score-chopin-op64-2-pdmx]

## Deeper: slow to fast, and a number (week 1, 2026-11-29)

- Common tempo words, slowest to fastest: Largo, Adagio, Andante, Moderato, Allegro, Presto; rough BPM ranges overlap
  and vary; Largo was faster than Adagio in the Baroque, slower today. [wiki-tempo] Fact-check 2026-12-01 (page
  opened): "Largo – slow and broad (40–66 bpm)", "Adagio – slow with great expression (44–76 bpm)", "Andante – at a
  walking pace, moderately slow (56–108 bpm)", "Moderato – at a moderate speed (108–120 bpm)", "Allegro – fast and
  bright (120–156 bpm)", "Presto – very fast (168–200 bpm)"; "very rough approximations for 4/4 time, and vary widely
  according to composers and works"; "a modern Largo is slower than Adagio, but in the Baroque period it was faster."
  Correction (course-review d684816, 2026-12-01, history opened): "44–76" for Adagio came from a single edit, rev
  1388739727 (29 Nov 2026 21:36, temporary account, no summary), the only edit after rev 1387373427 (Belbury, 23 Nov
  2026), whose line reads "Adagio – slow with great expression (44–66 bpm)"; anonymous number edits in that list were
  reverted on 4 Oct ("Redundant/wrong numbers") and 21 Jul ("nonsensical"). wiki-tempo is pinned to
  oldid=1387373427 (here and on the basics page), and the text keeps one range for both, "Largo and Adagio sit around
  40 to 66" (Largo 40-66, Adagio 44-66 in that revision). The rest of the list and the Baroque sentence are word for
  word the same in both revisions.
- Rewritten (director 2026-12-01: numbers from a stable published reference; say plainly they vary by source): the
  text now gives an open textbook's figures, attributed, and says books disagree. [libre-tempo] LibreTexts, Music
  Appreciation II, 4.2 "Tempo Markings and Changes" (Lumen Learning, CC BY-SA 4.0, last modified 19 Dec 2024; page
  opened 2026-12-01): "Largo—broadly (45–50 BPM)", "Adagio—slow and stately (literally, “at ease”) (55–65 BPM)",
  "Andante—at a walking pace (73–77 BPM)", "Moderato—moderately (86–97 BPM)", "Allegro—fast, quickly and bright
  (109–132 BPM)", "Presto—very fast (168–177 BPM)"; and "the same tempo marking can mean quite different things to
  different composers". "Another common list" = wiki-tempo at oldid 1387373427: Moderato 108–120, Allegro 120–156,
  plus its caveat "very rough approximations ... vary widely according to composers and works" and the Baroque
  sentence. The two sources' disagreement (Moderato 86–97 against 108–120) is the text's point.
- Licence (director 2026-12-01): libre-tempo is CC BY-SA 4.0. The lesson takes only its tempo figures, as cited facts;
  no sentence of its prose is copied or closely paraphrased (the lesson's sentences and the glosses Largo "broad",
  Adagio "slow", Andante "at a walking pace" are our own words, the glosses following wiki-tempo's list; the
  quotes above are evidence here, not page text). The credit line in lesson.json names Lumen Learning, LibreTexts and
  CC BY-SA 4.0, with the page URL and its date.
- A metronome mark (♩ = 120) gives quarter-note beats a minute; 120 = two a second. (Teaching statement.)
- Our waltz score has no metronome mark. [score-chopin-op64-2-pdmx; MEASURE.md]
- Not in the text, pending a source in lesson.json: Maelzel's metronome patent of 1815 (course source wiki-metronome,
  used in how-to-listen, not listed in this lesson's sources).
