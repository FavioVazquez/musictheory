<!--
Reading music, lesson 0, "The whole page, at a glance": the lesson's text, the canonical copy.
Blocks start with "@@ <id>". Citation ids are the ids in lesson.json "sources".
v2, diagram first (owner, 2026-12-01: "show people how to read a score, the lines, the notes, and all of that with
diagrams ... the first time you go into conservatory"), in the order of the director's pedagogy brief
(handoff/plans/lesson0-pedagogy-brief.md, 2026-12-01): the beat in the body, the page as a graph, the staff counted
from the bottom, line or space, the clef, a note's parts and lengths, rests as counted silence, bars and the time
signature, the whole page and its reading order. Each scene teaches from labelled plates (the basics page's), pairs
every silent plate with sound, then lights the same sign on a real score. Left out on purpose, pointed at only (brief
section E): key signatures and accidentals, tempo words, dynamics, repeats beyond one road sign, dots and ties, note
names, 6/8. Lesson 1 on practises and names what this lesson introduces.
Tracks, all already timed for this track: k265 (the K. 265 theme render, as lesson 1; 2/4, one bar = 1.304 s);
elise (Steppeler's Für Elise with the Mutopia 931 engraving, as lesson 4). Times: MEASURE.md.
Lesson 0 exceptions in lesson.json (documented in scripts/check-reading.py): max_scenes 6, max_new_terms 6.
p-pulse, p-staff-graph and p-line-space were engraved for this lesson (studio 3badbae, 2026-12-01).
Drafted 2026-12-01 (reading-music lane).
-->

@@ hero
Many first music classes start the same way: before anyone hands you a page, you tap a beat, and only then meet
the five lines. This lesson does the same, with diagrams: the beat, the lines, the notes
and how long they last, the bars, and how to follow a whole page. Each sign is drawn and labelled, heard, and then
found on a real score.

@@ story-intro
You don't need to know any notes for this lesson. Each scene starts from something you hear or do, then a labelled
diagram (press play on the ones that sound), then the same sign on a real score. Nothing has to be learnt by heart:
lesson 1 and the lessons after it come back to each sign, one at a time.

@@ story-1
### 1. Tap first, then draw it

Before any page, the beat. You probably know this tune as "Twinkle, Twinkle, Little Star" (Mozart's version changes a few
notes). Tap the table once for every note, evenly, as it plays:

{{hear k265 0-5.217 | the tune, score played by computer: tap once per note}}

{{choose Did your taps come evenly, like a clock, or speed up and slow down? | evenly, like a clock* | faster and faster | slower and slower | Evenly: the same distance between every two taps. That steady tap is the beat, and every note here falls on one.}}

Here is that tapping drawn. Press play and tap with the ticks:

{{plate p-pulse | One tick under every note, one tap each. The taller ticks mark each ONE, where a group of beats starts: scene 5 comes back to it.}}

What you tapped is the **beat**. Now draw the tune, in your head, as dots: one dot per note, further right for later,
higher up for higher in sound. Press play and watch the dots do it:

{{hear k265 0-5.217 | the tune again: watch the dots}}

{{visual contour k265 0-5.217 | Listen for: the jump between the second and the third dot. | Two dots level, a big jump up to two more, a small rise, a small fall. Left to right is later; higher on the screen is higher in sound.}}

That drawing is already most of a score: a graph, with time running to the right and pitch going up. A score adds a
ruler to it, five lines:

{{plate p-staff-graph | Five lines and four spaces, counted from the bottom. Up is higher in sound; along the bottom, later in time.}}

@@ story-2
### 2. Five lines, counted from the bottom

Listen to three notes that move up one place at a time, then three that jump. Press play on the diagram:

{{plate p-steps-leaps | Three notes moving up one place at a time, then three moving up in jumps: in each group, every note sounds higher than the one before.}}

A note can sit in two kinds of place. Press play on the next diagram: the second note, in the space just above
the first one's line, sounds a little higher.

{{plate p-line-space | One note on a line, the line running through its head; one in a space, between two lines.}}

Now the tune's opening again. Watch where its notes sit:

{{hear k265 0-5.217 | the opening: follow the top staff}}

{{choose The first two notes, then the jump: where does the third note sit, compared with the second? | higher on the page* | lower on the page | in the same place | Higher on the page, as it is higher in sound: the jump you heard is a jump up the lines.}}

The five lines are a **staff**. Lines and spaces are counted from the bottom: line 1 is the lowest. A note sits
either on a line, with the line running through its head, or in a space, between two lines; going up, line and
space take turns.[[openlearn-theory]] One trap: a note's stick may point up or down, and that changes nothing about
how high it sounds. In a single tune it turns at the middle line, to keep the page tidy; when two parts share a staff, up and
down tell them apart.[[openlearn-theory]]

{{plate p-stems | The stick on each note turns at the middle line; on the right, two parts share one staff, one stick up, one down.}}

{{visual highlight k265 staff:1 | Look for: the tune on the top staff, lit as it plays. | The first two notes sit in a space; the jump lands just above the top line; then the tune climbs one place higher still. Higher on the staff is higher in sound.}}

@@ story-3
### 3. The clef: which line is which note

Listen under the tune: is the tune alone?

{{hear k265 0-5.217 | the opening: listen under the tune}}

{{choose Is there anything under the tune? | lower notes, played with it* | nothing: the tune is alone | the same tune, an echo | Lower notes, played with it: a second part, for the left hand, on a second staff below.}}

A piano part needs room for high notes and low ones, so it has two staves, joined by a curly brace. At the start of
each staff stands a sign that says which line is which note: the **clef**. The top staff's clef curls round the second line from the bottom and fixes that line's note; every other line and space follows
from it.[[openlearn-theory]] The bottom staff has a different clef, so the same line there is a different note.
Lesson 2 reads both. Here is one key of the piano, written in each staff:

{{plate p-grand-c | The two staves of a piano part, a grand staff. One key near the middle of the keyboard, written in each staff on a short extra line: different places, the same key.}}

The pair of staves, joined by the brace, is a **grand staff**. Find the two clefs on Mozart's score:

{{visual highlight k265 clef | Look for: the sign at the far left of each staff. | One clef on the top staff, another on the bottom, again at the start of every line.}}

@@ story-4
### 4. A note's parts, its length, and silence

Listen to the end of the tune's first part, and to its last note:

{{hear k265 5.217-10.435 | the end of the tune's first part: it comes down and rests}}

{{choose The last note, compared with the notes before it, is… | longer* | shorter | the same length | Longer: two beats, where most notes before it last one. The tune comes to rest on it.}}

How does the page show that? A note has up to three parts:

{{plate p-note-parts | A note's head, its stem, and the flag or beam that makes it quicker.}}

The oval is the **notehead**: its place on the staff is the note's pitch. The thin line on it, scene 2's stick, is
the **stem**. The
look of the head says how long the note lasts: a filled head with a plain stem, no flag or beam, is a **quarter note**, one
beat in this tune, like every note you tapped; a hollow head with a stem is a **half note**, two beats, like the
tune's last note.[[openlearn-theory]]

{{plate p-value-tree | From the whole note down: one whole note fills the same time as two half notes, or four quarter notes.}}

{{visual highlight k265 bars:5-8 | Look for: the end of the tune's first part. | Filled heads, one beat each, then a long-short pair sharing one beat; at the end, one hollow head, two beats, the note the tune rests on.}}

Music has silences too, and they are counted like notes: each length has its own sign, and the beat goes on through
them.[[openlearn-theory]]

{{plate p-rests | Whole, half, quarter, eighth and sixteenth rests.}}

Hear one: in the first full bar of Beethoven's *Für Elise* the left hand plays nothing.

{{hear elise 0-5.016 | Für Elise, the opening (Sebastian Steppeler, piano, 2011): the left hand waits, then joins}}

That counted silence is a **rest**:

{{visual highlight elise rest | Look for: every sign for silence on the page. | Each lit sign is a rest. In the first full bar, the bottom staff's rest is a small block hanging from a line, as in the diagram: here it means a whole bar of silence, however long the bar is. Most of the others are short ones, between the left hand's quick notes.}}

@@ story-5
### 5. Bars and the time signature

Tap the tune again, and this time make every other tap heavier: ONE two, ONE two.

{{hear k265 0-5.217 | tap ONE two, ONE two}}

{{choose Does ONE two fit the tune, or ONE two three? | ONE two* | ONE two three | ONE two: the notes come in pairs, "twin-kle, lit-tle", with the ONE on the first of each pair.}}

The page marks each group of beats with a vertical line across the staff, and the end of the music with a thicker
one. Press play on the diagram:

{{plate p-bars | A bar line, a double bar line, a final bar line.}}

Each line is a **bar line**, and the stretch from one to the next is a bar. At the very start, after the clef, two
numbers stacked one over the other say how the beats are grouped: the **time signature**. It looks like a fraction
but works differently: the top number is how many beats fill a bar, the bottom one which kind of note is one beat,
4 for a quarter note.[[openlearn-theory,libretexts-timesig]]

{{plate p-timesigs | 4/4, 3/4 and 2/4: four, three or two quarter-note beats in a bar. (The others are for later lessons.)}}

{{visual highlight k265 timesig | Look for: the two numbers right after each clef. | 2 over 4: two quarter-note beats in every bar, ONE two, as you tapped.}}

One more trap: thick lines that join quick notes are not bar lines. A beam usually joins the notes of one beat; a bar
line, across the whole staff, closes a group of beats.[[openlearn-theory]] Press play:

{{plate p-beams | Beams join the notes of one beat; bar lines close each bar. (The second bar's 6/8 is for a later lesson.)}}

@@ story-6
### 6. The whole page, and where to read next

Most pages open the same way. Here is the first line of a waltz by Chopin, every part labelled:

{{plate p-top-of-page | The top of a page: title, composer, a tempo word, then at the start of each staff the clef, a key signature (lesson 4) and the time signature.}}

You know the clef and the time signature now; the tempo word and the key signature wait for later lessons. A page is
read like text: across one line, both staves at once, then down to the start of the next. Listen to the theme's first
part, bars 1 to 8, and follow it bar by bar:

{{hear k265 0-10.435 | bars 1 to 8, score played by computer}}

{{plate p-system | Across the first line, then back to the start of the next.}}

Each line of a score, all its staves together, is a **system**. The small number at the start of a system is the
number of its first bar, 13 in the diagram.

{{visual highlight k265 bars:1-8 | Look for: bars 1 to 8, left to right. | Both staves read together, bar by bar, up to the bar line with two dots that ends this part (a repeat sign: the read-along below explains it).}}

@@ read-aloud
Now follow a real page from start to end, as a pianist's eye does: the first section of Beethoven's *Für Elise*.
Keep your finger on the top staff, just ahead of the light. Leave the small ♯ signs and the markings under the staff
for later lessons: follow the notes and the bar lines.

First, find where the music starts. *Für Elise* does not start on a ONE: its first two quick notes come before the
first bar line and lead into bar 1, where the first ONE falls. The first note is not always beat one.

{{hear elise 0-6.426 | the opening: two quick notes, then the first ONE}}

Second, follow the top staff only, left to right, to the end of the first system, counting ONE two three: three
beats in every bar here. Its time signature is 3 over 8: the 8 means each beat is an eighth note, a quicker note
than the quarter note of scenes 4 and 5.

{{hear elise 0-10.937 | the first system}}

Third, road signs. The two dots before the thick bar line at the end of the system mean: go back and play it again.
The second time, skip the bar under the bracket marked 1 and go on under bracket 2, at the start of the next
system.

{{hear elise 19.557-25.304 | the second time: on to the next system}}

If you get lost, don't look for the exact note: find the next bar line and wait there for a bar to begin. Now follow
the whole first section without stopping.

{{hear elise | the whole first section of Für Elise}}

Lesson 1 goes back to the tune and reads it closely: the exact place of each note on the staff, steps and leaps,
and a whole theme followed to its end.

@@ now-you-can-read
- Tap the beat, and read the page as a graph: later to the right, higher up (scenes 1 and 2): {{hear k265 0-5.217 | the tune}} Lesson 1 follows a tune along the staff.
- Tell a note's length by its head, and hear a rest as counted silence (scene 4): {{hear k265 5.217-10.435 | the long last note}} Lesson 3 counts rhythm closely.
- Find the bars, the time signature and the reading order, and follow a real page (scenes 5 and 6, and the read-along): {{hear elise 0-10.937 | Für Elise, the first system}} Lesson 4 reads this page's sharps and repeats.

@@ practice
Four short rounds. No score is kept, and each round shows its answer.

{{practice read k265 0-5.217 | Before you play: after the first two notes, is the third note higher or lower on the staff? | higher* | lower | the same | Higher: the tune jumps up, and so does its note on the staff. Press play to hear the jump.}}

{{practice read k265 5.217-10.435 | Before you play: bar 8 holds one note with a hollow head. Longer or shorter than the filled ones before it? | longer* | shorter | the same | Longer: a hollow head with a stem is a half note, two beats. Press play and count it.}}

{{practice read k265 0-5.217 | Before you play: what are the two numbers after the clefs? | 2 over 4* | 3 over 4 | 4 over 4 | 2 over 4: two quarter-note beats in every bar. Press play and tap ONE two.}}

{{practice read elise 0-5.016 | Before you play: in the first full bar of Für Elise, which staff has notes, and which has only a rest? | the top staff has notes, the bottom only a rest* | the bottom staff has notes, the top only a rest | both staves have notes | The top staff has the notes; the bottom staff holds only a rest, so the left hand is silent until the next bar. Press play to hear it.}}

@@ deeper-further
Free places to learn to read music, for after this course or alongside it. Each one starts where this lesson does: the staff, the notes and how long they last.

- [An introduction to music theory](https://www.open.edu/openlearn/history-the-arts/music/an-introduction-music-theory/content-section-0), The Open University (OpenLearn): a free course of about eight hours, from the staff and clefs to note values, rests and time signatures. No sign-up needed to read it; a free account adds quizzes and progress tracking.
- [Lessons](https://www.musictheory.net/lessons) and [exercises](https://www.musictheory.net/exercises), musictheory.net: short illustrated lessons on the staff, note values, rests and time signatures, and drills for reading notes. Free; the site also sells its apps.
- [Music Fundamentals](https://human.libretexts.org/Bookshelves/Music/Music_Theory/Music_Fundamentals_%28Ewell_and_Schmidt-Jones%29), Terry B. Ewell and Catherine Schmidt-Jones (LibreTexts): a free open textbook on pitch, rhythm and metre, scales and keys, for when you want each rule written out.
- [Open Music Theory](https://openmusictheory.github.io/contents.html) (first edition), edited by Kris Shaffer and Robin Wharton from material by Kris Shaffer, Bryn Hughes and Brian Moseley: a free open textbook whose first chapters cover notation, rhythm and metre.
