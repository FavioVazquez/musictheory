<!--
Reading music, lesson 6: "The marks around the notes: Chopin's Waltz in C-sharp minor" (the canonical copy of the
lesson's text). Blocks start with "@@ <id>". Citations [[id]] are ids in lesson.json "sources". Tokens follow
course/content/SCHEMA.md and handoff/plans/reading-music-WRITER-BRIEF.md. Every time on the waltz is in seconds of
Olga Gurevich's recording as played, read from the sync file (work/reading/waltz-op64-2/sync.json, studio 414579c, in
seconds); times on "pedalon"/"pedaloff" are seconds of the studio's render pair (bars 0-8, 120 quarter notes a minute,
bar 1 at 0.5 s). MEASURE.md gives the row behind each one. Every mark and bar is read from the engraving
(work/reading/waltz-op64-2/index/score.svg, Verovio, studio 414579c; g.measure, g.dir, g.dynam, g.hairpin, g.slur, g.tie, g.artic,
g.pedal) and checked against the first French edition (Brandus, 1847). Lesson 7 teaches 3/4, the key signatures, the
double sharp, the runs, the octave sign and the form: this lesson does not.
Written 2026-11-29; review fixes (reviews/L6.md: fact-check, course-review, notation review) applied 2026-11-29;
re-checked against the corrected engraving and sync (studio 414579c: accents, the edition's 77 hairpins) 2026-11-29.
-->

@@ hero
The notes tell a pianist which keys to press and when. The marks around them tell how: words for speed, signs for
loud and soft, curves, dots and pedal marks. Read them in Chopin's Waltz in C-sharp minor as Olga Gurevich plays it.

@@ story-intro
Lessons 1 to 5 taught the notes: where they sit, how long they last, which hand plays them. This lesson reads the rest
of the page, on a waltz Chopin composed in 1846-47 and published in Paris in 1847.[[imslp-op64,brandus-1847]] Every
mark named here is printed in that first French edition and drawn in our score at the bar given. The bar numbers count the
pickup, the single note before the first full bar (lesson 4), as bar 0. <a href="../7-chopin-waltz/text.md">Lesson 7</a> reads
the notes of the whole waltz; here, look around them. "Speed" under the score slows the recording, and a tap on a
note plays it.

@@ story-1
### 1. How fast: words above the staff

Listen for the speed. Play eight bars from the middle of the waltz, then eight bars a little later.

{{hear waltz 65.7-71.92 | bars 53 to 60}}

{{hear waltz 76.3-85.48 | bars 65 to 72}}

{{choose Eight bars each time. Which passage moves more slowly? | the first | the second* | the same speed | The second. Bars 53 to 60 go by in about 6 seconds (1:06 to 1:12); bars 65 to 72, from 1:16, take about 9.}}

The score asks for that change in words. A **tempo marking** is a word or phrase above the staff that says how fast to
play. Most are Italian, the language in which these words first became standard.[[wiki-tempo]] Over bar 65
Chopin prints *Più lento*: more slowly (*più*, more; *lento*, slow).[[wiki-glossary,brandus-1847]] It means slower
than the music just before, not a number of beats a minute.

{{visual highlight waltz tempo | Look for: the words in bold above the upper staff. | Six in all: Tempo giusto over the first note, Più lento at bar 65, poco ritenuto at bar 93, Più mosso at bars 98 and 162, and Tempo primo at bar 130.}}

The others: *Tempo giusto*, over the first note, asks for the right, steady speed, in strict time. *Poco ritenuto*
(bar 93, at 1:50) means held back a little, at once rather than gradually. *Più mosso* (bars 98 and 162, at 1:57 and 3:16) means with more movement:
faster. *Tempo primo* (bar 130, at 2:27) means back to the first speed.[[wiki-tempo,wiki-glossary,brandus-1847]]
Check that last one against a clock: in Gurevich's playing bars 130 to 137 take 12.0 seconds, and bars 1 to 8 took 11.8.

{{hear waltz 146.9-159.03 | bars 130 to 137: the first speed again}}

@@ story-2
### 2. Bending the time

Listen for whether the beat stays even. Play the start of the waltz twice: first Gurevich, then the same bars played
by computer.

{{hear waltz 0-12.58 | bars 0 to 8, Olga Gurevich}}

{{hear pedalon 0-12.5 | bars 0 to 8, score played by computer}}

{{choose Which one gives every bar exactly the same length? | Gurevich | the computer* | both | The computer: every full bar lasts 1.5 seconds. The two take almost the same time for the nine bars, 12.4 and 12.5 seconds, but Gurevich's bars run from 1.25 seconds (bar 6) to 1.78 (bar 1).}}

This comparison changes more than the timing: the computer's piano is a different sound, so listen to the timing
only. Stretching and squeezing the time like this is **rubato**, Italian for "stolen time": the player speeds up a
little here and slows a little there, by their own choice.[[wiki-rubato]] The notes on the page stay the same. Bars 1
to 8 are each written to fill the same time, and no word on the page asks for the bending; even under *Tempo giusto*,
Gurevich bends.[[brandus-1847]]

{{visual wave waltz 0-12.58 @0.766:1 @2.543:2 @3.901:3 @5.312:4 @6.96:5 @8.411:6 @9.665:7 @10.983:8 | Listen for: each new bar as it passes. Are the marks evenly spaced? | No. Bar 1 is the longest, 1.78 seconds; bar 6 the shortest, 1.25. The computer puts its bar lines exactly 1.5 seconds apart.}}

The biggest stretch in the opening comes where the page has no tempo word. Play bars 31 to 34.

{{hear waltz 42.9-49.95 | bars 31 to 34}}

Bar 32, at 0:45, lasts 2.6 seconds; bar 33, where new music starts, lasts 1.5, and bar 34 just over 1. Gurevich holds
back before the change, then moves on: from bar 35 to bar 47 each of her bars lasts under a second, quicker than the
opening, although the first French edition prints no tempo word there. Some later editions print *Più mosso* at bar
33, and so did the transcription our score was made from; we removed it to match the 1847
print.[[brandus-1847,score-chopin-op64-2-pdmx]]

@@ story-3
### 3. Soft, louder, softer

Listen for the loudness. Play bars 45 to 50.

{{hear waltz 58.8-64.22 | bars 45 to 50}}

{{choose Where is it softest? | at the start | around the highest note* | at the very end | Around the highest note: the quick notes fade as they climb, and the softest moment comes at the top note (1:02) and the start of bar 49 (1:03). Then the sound grows again.}}

**Dynamics** are the marks for loud and soft. At bar 49 Chopin prints *pp*, short for *pianissimo*: very
soft.[[wiki-dynamics,brandus-1847]] It is one of only three dynamic letters in the whole first French edition, all
*pp*, at bars 49, 114 and 178; there is none even at the start.[[brandus-1847]] How soft exactly is relative, not a
fixed loudness.[[wiki-dynamics]] This score prints no other letter, so where to grow louder again is left to the
player.[[brandus-1847]]

{{visual highlight waltz dynamic | Look for: two small italic letters between the staves. | pp at bar 49 (1:03), at bar 114 (2:12) and at bar 178 (3:31), each time just after the right hand's climb to its highest note.}}

Now listen for the loudness moving. Play bars 9 to 16.

{{hear waltz 12.4-23.1 | bars 9 to 16}}

{{choose How does the loudness move? | it grows, then fades* | it fades, then grows | it stays the same | It grows to its loudest in bars 12 and 13 (0:17 to 0:19), then fades through bar 16 (0:22).}}

A **hairpin** is a pair of lines under the notes that open or close as you read left to right. Opening means *crescendo*, getting louder;
closing means *diminuendo*, getting softer.[[wiki-dynamics]] Under bar 10, and from bar 12 into bar 13, the hairpins
open; from bar 14 a long one closes to bar 16.[[brandus-1847]]

{{visual highlight waltz hairpin at:10-16 | Look for: the long wedges between the staves under bars 10 to 16. | Under bar 10, and from bar 12 into bar 13, they open to the right: crescendo. From bar 14 to bar 16 one closes: diminuendo.}}

@@ story-4
### 4. Curves and an accent

Listen for the very first note. Play the opening.

{{hear waltz 0-3.9 | bars 0 to 2}}

{{choose How many times is the first note played? | once* | twice | three times | Once. It sounds at the start and is held on into bar 1, while a higher note joins it above, at 0:01.}}

That held note is lesson 3's tie: a short curve from the first note to the same G♯ in bar 1, making one sound. A longer
curve starts at the same note and reaches into bar 2, over notes of different pitches. That is a **slur**: play the
notes under it joined, without a gap, which musicians call *legato*.[[wiki-slur,wiki-glossary]] A tie joins two
neighbouring notes of the same pitch into one sound. A slur groups notes to be played smoothly, usually of different
pitches; a curve between two same-pitch notes can still be a slur, and then the second is played again.[[wiki-slur]]

Now play bars 38 to 41 and follow the right hand.

{{hear waltz 52.7-56.37 | bars 38 to 41}}

{{choose From bar 39, which way does the right hand go? | up* | down | it stays put | Up. Bar 39 drops to a low G♯ at 0:54, then the quick notes climb more than two octaves, to an A at 0:56.}}

{{visual highlight waltz bars:39-41 | Look for: one long curve over the climb, and a small > under the second note of bar 39. | The slur runs from the second note of bar 39, the low G♯, to the end of bar 41: one joined line. The > under that low G♯ is an accent.}}

An **accent**, the sign >, asks you to play that note louder than the notes around it.[[wiki-accent]] Chopin puts one
under the second note of bar 39, the low G♯ the climb starts from, and again under the same note each time this
running section returns (bars 104 and 168). When the climb
repeats later in each section (bars 55, 120 and 184), it has no accent.[[brandus-1847]] The slurs are everywhere in this score: before the climb, bars 34 to 38 have one short slur each,
so every bar is its own joined figure.

{{visual highlight waltz slur | Look for: curves over or under groups of notes. | About a hundred of them, from the long slur over the first note to one in each of bars 34 to 38 and the long one over bars 39 to 41.}}

@@ story-5
### 5. Holding and letting go: the pedal and the dot

Listen for the low notes. Play the first bars of the waltz twice, both by computer, at the same speed and loudness.
Only one thing differs.

{{hear pedalon 0-12.5 | bars 0 to 8, version 1, score played by computer}}

{{hear pedaloff 0-12.5 | bars 0 to 8, version 2, score played by computer}}

{{choose In which version does the low note at the start of a bar keep sounding under the chord after it? | version 1* | version 2 | both | Version 1. Its first low C♯, half a second in, rings on under the next chord; in version 2 it stops when that chord comes. In bar 4 (0:05 to 0:06.5) the two versions sound the same.}}

Version 1 uses the **sustain pedal**, the rightmost of a piano's pedals. It lifts the dampers off the strings, so notes
keep sounding after the fingers let go.[[wiki-piano-pedals]] The score writes Ped. where the foot presses it down and a
star-like sign, the release sign, where the foot lets it up.[[wiki-sustain]] In the first French edition almost every
bar has its own Ped. on the first beat and its release sign before the next bar. Bar 4 has none, so the computer played
it without pedal both times.[[brandus-1847]]

{{visual highlight waltz pedal | Look for: Ped. and the star-like release sign under the lower staff. | Ped. under nearly every first beat, the release sign later in the same bar. A bar without them, like bar 4, stands out as a gap.}}

Now listen for the top of a climb. Play bars 46 to 49.

{{hear waltz 59.7-63.43 | bars 46 to 49}}

{{choose What follows the highest note? | a rest, then a lower note* | more quick notes | a long chord | A rest. The climb reaches a high C♯ at 1:02, the highest note in the waltz; the right hand rests for a beat, then a G♯ far below leads into bar 49.}}

From bar 47 up to the high C♯, the notes are printed an octave lower than they sound, under the octave sign: a small 8
with a dashed line that ends in a short hook (<a href="../7-chopin-waltz/text.md">lesson 7</a> reads
it).[[score-chopin-op64-2-pdmx]] The high C♯ has a dot above it: **staccato**, Italian for "detached": play it short,
separated from what follows.[[wiki-staccato]] Bar 48 also has a Ped.: it holds the left hand's low C♯ under the chord that
follows.[[brandus-1847,wiki-piano-pedals]] The same high C♯, with its octave sign, its dot and its pedal, is the right
hand's last note in the waltz.

{{hear waltz 222.4-227.39 | bars 192 and 193: the last climb and the high C♯}}

{{visual highlight waltz artic | Look for: dots above the notes and > signs below them. | Dots over the high C♯ in bars 48, 64, 113, 129, 177 and 193, and over a left-hand chord in bar 94; and the three accents of scene 4, each under the low G♯, the second note of bars 39, 104 and 168.}}

@@ read-aloud
Here is how a reader follows the marks, over sixteen bars of the running eighth-note section: bars 41 to 56. Keep the
score in view.

First, before the notes, sweep three layers: words above the upper staff, small signs between the staves, pedal marks
under the lower one. In bars 41 to 44 the middle layer has a closing hairpin in every bar, and the bottom layer a Ped.
and a release sign in every bar.

{{hear waltz 55.4-58.92 | bars 41 to 44: one hairpin and one Ped. per bar}}

Second, watch for a mark that breaks the pattern. At bar 45 the hairpin grows long: it closes slowly over four bars,
while the notes climb to the high C♯ with its dot. The Ped. of bar 45 has no release sign until bar 46.

{{hear waltz 58.8-62.56 | bars 45 to 48: the long fade to the top}}

Third, when you get lost, look down. The Ped. marks sit under the first beat of nearly every bar, so each one marks a
bar you can hear starting in the bass. Bar 49 is the exception that helps: no pedal mark at all, and *pp* between the
staves.

{{hear waltz 62.45-68.87 | bars 49 to 56: pp, then a Ped. in every bar again}}

Fourth, check against a landmark. That *pp* is one of only three in the whole piece, so when you find it, you know you
are one bar after the high C♯, where the running eighth notes start again.

@@ now-you-can-read
- <a href="#scene-1">Read the tempo words</a> (Tempo giusto, Più lento, poco ritenuto, Più mosso, Tempo primo), and <a href="#scene-2">hear rubato</a>, the time a player bends with no word on the page asking for it.
- <a href="#scene-3">Read dynamics and hairpins</a>: *pp* for very soft, an opening hairpin for louder, a closing one for softer.
- <a href="#scene-4">Tell a slur from a tie</a> and spot an accent; <a href="#scene-5">follow the pedal</a>, Ped. down and the star-like release sign up, and the staccato dot.

@@ practice
Five short rounds on the waltz. No score is kept, and every answer plays.

{{practice find waltz 142.5-151.59 | Bars 127 to 132 play. A tempo word is printed in them: find it. What does it ask? | Tempo primo, over bar 130 at 2:27: back to the first speed, the speed of bars 1 to 8.}}

{{practice read waltz 3.8-6.96 | Bars 3 and 4, without sound: which bar has no pedal mark? | bar 4* | bar 3 | Bar 4: no Ped. and no release sign under it, while bar 3 has both. Press play to hear the two bars.}}

{{practice read waltz 19.0-23.1 | Bars 14 to 16, without sound: does the hairpin under them open or close? | it closes* | it opens | It closes, from bar 14 to bar 16: a diminuendo. Press play: the sound fades towards bar 16.}}

{{practice find waltz 108.7-116.5 | Bars 92 to 97 play. Find the words poco ritenuto. Which bars does Gurevich stretch most? | The words stand over bar 93 (1:50): hold back a little. Where and how much is her own reading: she stretches bars 94 and 97 most. Bar 94 lasts 1.5 seconds and bar 97 more than 2, against about 1 second each for bars 92, 93, 95 and 96.}}

{{practice read waltz 12.55-16.5 | Bars 9 and 10, without sound: a curve joins the right hand's last note in bar 9 to its first note in bar 10. Tie or slur? | a tie: one G♯, held* | a slur: two G♯s, played smoothly | A tie: it joins two notes of the same pitch, G♯ to G♯, so the G♯ sounds once and holds into bar 10. A slur joins different notes, like the one from A to G♯ in bar 9. Press play to hear it.}}

@@ deeper-pedal
### How the first French edition writes the pedal

The first French edition writes the pedal out bar by bar: Ped. on the first beat, the release sign about the third
beat, the foot up before the next bar. Some thirty bars have no pedal at all, among them bars 0, 4, 12, 16, 18 and 22
of the opening. In a few places the pedal is held across a bar line: Ped. in bar 45, the release sign in
bar 46.[[brandus-1847]] Our score draws every one of these marks. Modern scores often draw the pedal instead as a
bracket under the lower staff: an upright stroke where the foot presses, a line while it is held, and an upright stroke
(or a ^ notch for a quick change) where it lifts.[[wiki-sustain,wiki-symbols]]

@@ deeper-rubato
### Chopin and rubato

Chopin is often mentioned in the same breath as rubato. His pupil Carl Mikuli wrote that in Chopin's rubato the
accompanying hand kept strict time while the singing hand hesitated or came in ahead of the beat.[[mikuli-1879]] A
modern study puts it more cautiously: the accompaniment stayed "at least relatively, if not strictly, in
time".[[wiki-rubato]] He wrote the word *rubato* into fourteen of his works.[[wiki-rubato]] This waltz is not one of
them: the only words its first French edition prints over the music are the six tempo markings of scene 1, so her
bending, beyond what those words ask, is her own reading.[[brandus-1847]]

@@ deeper-dynamics
### From pp to ff

The common dynamics are letters for Italian words: *p* (*piano*) soft, *pp* (*pianissimo*) very soft, *f* (*forte*)
loud, *ff* (*fortissimo*) very loud.[[wiki-dynamics]] A score can also write the hairpins out as words, *crescendo* and
*diminuendo*.[[wiki-dynamics]] The only dynamic letters in this waltz are its three *pp*; the rest is hairpins. The
opening has hairpins from its first note (a closing one runs from the pickup to bar 2) but no dynamic letter, so how
loud it starts is left to the player.[[brandus-1847]]

@@ deeper-fingering
### The numbers our score leaves out

Many piano scores print small numbers beside the notes: the fingering, which finger plays which note. On each hand the
fingers are numbered 1 to 5, from the thumb to the little finger.[[wiki-fingering]] The digital (MuseScore)
transcription our score was made from had fingering numbers in it. We removed them all, so that no one would take a
transcriber's choice for Chopin's.[[score-chopin-op64-2-pdmx]] The first French edition prints only a few fingering
numbers, in bars 78 and 79 for instance.[[brandus-1847]]

@@ deeper-tempo
### Slow to fast, and a number

Beyond the waltz's six markings, a handful of Italian words cover most scores. From slowest to fastest: *Largo*
(broad), *Adagio* (slow), *Andante* (at a walking pace), *Moderato* (moderate), *Allegro* (fast and bright) and
*Presto* (very fast).[[wiki-tempo]] No word has one exact speed, and books disagree on the numbers. One open
textbook gives, in beats a minute, Largo 45 to 50, Adagio 55 to 65, Andante 73 to 77, Moderato 86 to 97, Allegro 109
to 132 and Presto 168 to 177;[[libre-tempo]] another common list puts Moderato at 108 to 120 and Allegro at 120 to
156.[[wiki-tempo]] So read any such numbers as a rough guide, not a rule: they vary from source to source, between
composers and between pieces, and the words have moved over time (in the Baroque a Largo was faster than an Adagio;
today it is slower).[[wiki-tempo]]

A score can also give the speed as a number, a **metronome mark**: a note and a number, such as ♩ = 120, means 120
quarter-note beats a minute, two a second. Set a metronome to that number and it ticks the beat. Our score of the
waltz has no metronome mark, only words, and a word like *Più lento* says how fast compared with the music just
before, not how many beats a minute.[[score-chopin-op64-2-pdmx]]

{{plate p-tempo | Allegro, ♩ = 120.}}
