<!--
Reading music: the basics. One reference page, no story: every sign the track teaches, in the order a beginner
needs, each with a plate (studio, see plates.md) and a link to the lesson scene where it appears in a real piece.
Blocks start with "@@ <id>"; within a block every paragraph is an i18n key (text.<block>.<n>), so add only at block
ends. Token proposed to the course lane (spec §6): {{plate ID | see=LESSON-LINK | caption}}; "see=" uses the
lessons' source-relative links (../<lesson>/text.md#scene-N), which reading.site_links turns into page links.
Citation ids are lesson.json "sources" ids already used by the lessons. Written 2026-11-29 (reading-music lane), week 1.
-->

@@ hero
Every sign this track teaches, on one page, in the order a beginner needs them. Each comes with a small example you
can hear and a link to the lesson where you meet it in a real piece. Come back whenever a score shows you something
you do not recognise.

@@ basics-howto
### How to use this page

Read a group, play its examples, then open the lesson it points to and find the same sign in the music. The lessons
teach by ear first; this page is the summary to keep beside them. To make the names stick, practise a few minutes
every day: there is a short routine at the end of the page.

@@ group-staff
### A. The page and the staff

#### The staff

Music is written on five lines, the **staff**. Notes sit on the lines or in the four spaces between them. Higher on
the staff means higher in sound.[[wiki-staff]]

{{plate p-staff | see=../1-the-staff/text.md#scene-2 | Five lines, four spaces, counted from the bottom.}}

#### Bars

Vertical lines cut the staff into **bars** (also called measures), each holding the same number of beats. A double
bar line marks the end of a section; a thin and a thick line together end the piece.[[wiki-staff,wiki-symbols]]

{{plate p-bars | see=../1-the-staff/text.md#scene-4 | A bar line, a double bar line, a final bar line.}}

#### Steps and leaps

A note on the next line or space up or down is a step; anything farther is a leap. Before naming any note, follow the
shape: up, down, or the same.

{{plate p-steps-leaps | see=../1-the-staff/text.md#scene-3 | Three steps up, then three leaps up.}}

#### Reading a page

Read a line of music left to right, then go down to the next line, as with text. At the top of a piece: its title,
the composer, a tempo word, then at the start of each line the clef, the key signature and (first line only) the
time signature.

{{plate p-system | see=../1-the-staff/text.md#scene-4 | Across the first line, then back to the start of the next.}}

{{plate p-top-of-page | see=../7-chopin-waltz/text.md#scene-1 | The first line of Chopin's waltz.}}

@@ group-names
### B. Note names

#### Seven letters

Notes are named with seven letters, A B C D E F G, then the names start again. On a piano each name is a key: C sits
just left of each pair of black keys.[[wiki-c-note]]

{{plate p-keyboard | see=../2-note-names/text.md#scene-1 | White keys C to E, middle C marked.}}

#### Treble clef

The **treble clef** is a G clef: its curl circles the second line, and that line is the G above middle C. Every other
note follows from it, a step per line or space.[[wiki-clef]]

{{plate p-treble-names | see=../2-note-names/text.md#scene-2 | The treble staff, every line and space named.}}

#### Bass clef

The **bass clef** is an F clef: its two dots sit either side of the fourth line, the F below middle C.[[wiki-clef]]

{{plate p-bass-names | see=../2-note-names/text.md#scene-4 | The bass staff, every line and space named.}}

#### Remembering the lines and spaces

Two ways help at first. Phrases: treble lines E G B D F, "Every Good Boy Does Fine"; treble spaces F A C E, "FACE";
bass lines G B D F A, "Good Boys Do Fine Always"; bass spaces A C E G, "All Cows Eat Grass".[[wiki-clef]] Or landmarks: learn a
few notes by sight (treble G on the clef's curl, F on the top line; bass F between the dots, G on the bottom line;
middle C) and count by step from the nearest one. Either way, the goal is to stop counting: practice turns each
place into a name you simply see.

{{plate p-treble-lines | see=../2-note-names/text.md#scene-4 | Treble lines: E G B D F.}}

{{plate p-treble-spaces | see=../2-note-names/text.md#scene-4 | Treble spaces: F A C E.}}

{{plate p-bass-lines | see=../2-note-names/text.md#scene-4 | Bass lines: G B D F A.}}

{{plate p-bass-spaces | see=../2-note-names/text.md#scene-4 | Bass spaces: A C E G.}}

{{plate p-landmarks | see=../2-note-names/text.md#scene-4 | Five landmarks on the grand staff.}}

#### Ledger lines and middle C

Notes above or below the staff get short extra lines of their own, **ledger lines**. Middle C sits on one ledger line
below the treble staff, or one above the bass staff: the same key either way.[[wiki-ledger,wiki-c-note]]

{{plate p-ledger | see=../2-note-names/text.md#scene-3 | One and two ledger lines above and below each staff.}}

#### Two staves for the piano

Piano music uses two staves joined by a brace, the grand staff: usually treble for the right hand, bass for the left.
Notes one above the other sound together.[[omt-grand-staff]]

{{plate p-grand-c | see=../5-piano-score/text.md#scene-2 | The grand staff: middle C written in each staff, the same key.}}

#### Octave numbers

Writers often add a number to a note name to say which one: middle C is C4, the next C up is C5.[[wiki-spn]]

{{plate p-octave-nums | see=../2-note-names/text.md#deeper-clefs | C2 to C6.}}

#### Clef changes and the octave sign

A small clef in the middle of a staff changes the clef from there on. An 8 (or 8va) with a dashed line over notes means: play
them an octave higher than written.[[wiki-clef,wiki-octave]]

{{plate p-clef-change | see=../7-chopin-waltz/text.md#scene-3 | A small treble clef inside the lower staff.}}

{{plate p-8va | see=../7-chopin-waltz/text.md#scene-3 | An octave sign over a climb.}}

{{drills Practise naming notes | treble-N1 treble clef | bass-N1 bass clef | grand-N1 both staves | treble-N2 ledger lines | treble-N4 sharps and flats}}

@@ group-rhythm
### C. Rhythm

#### The parts of a note

A note has a head; most have a stem; short notes add a flag, or a beam that joins several. Where the head sits gives
the pitch; what the note looks like gives the length.[[wiki-symbols]]

{{plate p-note-parts | see=../3-rhythm/text.md#scene-2 | Head, stem, flag, beam.}}

#### Note values

In 4/4 a whole note lasts four beats, a half note two, a quarter note one, an eighth note half a beat, a sixteenth a
quarter of a beat. Each value is half the one before: one whole equals two halves, four quarters, eight eighths.[[wiki-timesig]]

{{plate p-value-tree | see=../3-rhythm/text.md#scene-2 | From the whole note down to sixteenths.}}

#### Rests

Every note value has a rest of the same length: a silence you count. The whole rest hangs below the fourth line;
the half rest sits on the middle line.[[wiki-symbols]]

{{plate p-rests | see=../3-rhythm/text.md#scene-3 | Whole, half, quarter, eighth and sixteenth rests.}}

#### Dots and ties

A dot after a note adds half its value: in 4/4, a dotted half lasts three beats, a dotted quarter one and a half. A tie, a
curve joining two notes of the same pitch, makes one sound that lasts for both. A slur looks alike but joins different
notes.[[wiki-symbols,wiki-slur]]

{{plate p-dots | see=../3-rhythm/text.md#scene-5 | Three dotted values.}}

{{plate p-tie-slur | see=../6-the-marks/text.md#scene-4 | A tie, then a slur.}}

#### Beams and stems

Beams group short notes by beat, so you can see where each beat starts. Stems point up for notes below the middle
line and down for notes on or above it; the direction changes nothing in the sound. When two voices share a staff,
the stems show which voice is which instead.[[wiki-symbols]]

{{plate p-beams | see=../7-chopin-waltz/text.md#scene-3 | Beams by beat in 4/4 and in 6/8.}}

{{plate p-stems | see=../5-piano-score/text.md#deeper-voices | Stems turn at the middle line; two voices on one staff.}}

#### Time signatures

The two numbers after the clef: the top one says how many in a bar, the bottom one of which note value (4 a
quarter, 8 an eighth, 2 a half). Usually that note is the beat; 6/8 is the exception (and so are 9/8 and 12/8), below. A large C means 4/4; a C with a line through it means 2/2.[[wiki-timesig]]

{{plate p-timesigs | see=../3-rhythm/text.md#scene-1 | 4/4, C, 3/4, 2/4, 2/2, cut time, 3/8, 6/8.}}

#### 6/8

In 6/8 there are six eighth notes in a bar, but you feel two beats, each a dotted quarter: ONE two three, FOUR five
six. Beams show it, in two groups of three.[[wiki-timesig]]

{{plate p-68 | see=../8-unseen-page/text.md#scene-2 | A bar of 6/8, counted six and felt in two.}}

#### Pickups

Notes before the first full bar lead into its first beat: a pickup, or upbeat.[[wiki-anacrusis]]

{{plate p-pickup | see=../4-keys/text.md#scene-3 | Für Elise: two notes before the ONE.}}

#### Triplets and the fermata

A small 3 over three notes squeezes them into the time of two. A fermata, a curve over a dot, says: hold this note
longer than written.[[wiki-symbols,wiki-tuplet]]

{{plate p-triplet | see=../7-chopin-waltz/text.md#deeper-tuplets | Two eighths in a beat, then three.}}

{{plate p-fermata | see=../3-rhythm/text.md#scene-3 | A held last note.}}

#### Counting aloud

Count the beats aloud and split them when the notes are faster: "ONE and two and" for eighths, "ONE e and a" for
sixteenths. Clap the rhythm while counting before you play or press play.

{{plate p-count | see=../3-rhythm/text.md#deeper-counting | One bar counted aloud.}}

{{drills Practise reading rhythms: tap them against a count | rhythm-R1 whole, half and quarter notes | rhythm-R3 dotted notes | rhythm-R5 sixteenths | rhythm-R6 6/8}}

@@ group-keys
### D. Sharps, flats and keys

#### Half steps and whole steps

From one key on the piano to the very next, black or white, is a **half step**. Two half steps make a whole step. E-F
and B-C are half steps with no black key between.[[omt-halfsteps]]

{{plate p-steps-kbd | see=../4-keys/text.md#scene-1 | Half steps and a whole step on the keyboard.}}

#### Sharp, flat, natural

A sharp (♯) raises a note a half step, a flat (♭) lowers it, a natural (♮) cancels either. A sign written beside a
note also holds for later notes on the same line or space, on that staff, until the bar line.[[wiki-accidental]]

{{plate p-accidentals | see=../4-keys/text.md#scene-2 | Signs inside a bar, and a fresh bar.}}

#### The major scale

A major scale climbs eight notes from its home note to the next of the same name in the pattern whole, whole, half,
whole, whole, whole, half. From C it uses only white keys; from G it needs F♯.[[omt-major]]

{{plate p-scale-c | see=../4-keys/text.md#scene-4 | C major, with its steps marked.}}

{{plate p-scale-g | see=../4-keys/text.md#scene-4 | G major: the pattern needs F♯.}}

#### Key signatures

The sharps or flats right after the clef apply to every note of that name, in every octave, for the whole piece or
until the key signature changes.[[wiki-keysig]]

{{plate p-keysigs | see=../4-keys/text.md#scene-4 | Five key signatures and their keys.}}

#### The order of sharps and flats

Sharps always come in the order F C G D A E B, flats in the reverse, B E A D G C F. With sharps, the major key is a
half step above the last sharp; with flats, it is the next-to-last flat (one flat: F major).[[wiki-keysig]]

{{plate p-sharps-order | see=../4-keys/text.md#deeper-order | The seven sharps in order.}}

{{plate p-flats-order | see=../4-keys/text.md#deeper-order | The seven flats in order.}}

{{drills Practise naming keys from their signatures | keys-K1 up to three sharps or flats | keys-K2 all of them | keys-K3 minor keys | treble-N5 notes in a key}}

#### Major and minor

Each key signature serves a major key and its relative minor. The last note, and the lowest note of the last chord,
usually tell you the home note.[[wiki-keysig,omt-minor]]

{{plate p-major-minor | see=../4-keys/text.md#scene-5 | C major and A minor, the same signature.}}

#### Double sharps and double flats

𝄪 raises a note two half steps, 𝄫 lowers it two: F𝄪 is played as G, B𝄫 as A.[[wiki-accidental]]

{{plate p-double | see=../7-chopin-waltz/text.md#scene-2 | F double sharp and B double flat in the waltz.}}

#### Intervals

The distance between two notes is counted in letters, both ends included: C to E is a 3rd, C to G a 5th, C to the
next C an octave. On the staff, line to line or space to space is an odd number (3rd, 5th, 7th); line to space is
even (2nd, 4th, 6th).[[wiki-interval,mt21c-intervals]]

{{plate p-intervals | see=../1-the-staff/text.md#deeper-intervals | Every interval from C, stacked and in turn.}}

#### Chords

Notes written one above another sound together: a chord. Played one after another, the same notes make a broken chord.

{{plate p-chord | see=../5-piano-score/text.md#scene-3 | A C major chord, stacked and broken.}}

@@ group-marks
### E. How to play it

#### Tempo

Words above the staff say how fast, mostly in Italian: from slow to fast, Largo, Adagio, Andante, Moderato, Allegro,
Presto. A metronome mark such as ♩ = 120 is exact: 120 beats a minute, two a second.[[wiki-tempo]]

{{plate p-tempo | see=../6-the-marks/text.md#deeper-tempo | Allegro, ♩ = 120.}}

#### Dynamics

Letters under the staff say how loud: pp, p, mp, mf, f, ff, from very soft to very loud. A hairpin opening (<) means
get louder; closing (>), get softer.[[wiki-dynamics]]

{{plate p-dynamics | see=../6-the-marks/text.md#scene-3 | pp to ff, then two hairpins.}}

#### Slurs, staccato, accents

A slur joins notes smoothly (legato). A dot over or under a note, staccato, makes it short. An accent (>) makes one
note louder. A short line (tenuto) asks you to hold the note its full length.[[wiki-slur,wiki-staccato,wiki-accent]]
An accent and a closing hairpin are both drawn >, but an accent is small and sits on one note, while a hairpin is
long and runs under several, getting softer across them.[[wiki-accent,wiki-dynamics]]

{{plate p-artic | see=../6-the-marks/text.md#scene-4 | Slur, staccato, accent, tenuto.}}

{{plate p-accent-hairpin | see=../6-the-marks/text.md#scene-4 | An accent on one note, a hairpin across four.}}

#### Pedal

Ped. under the bass staff: press the sustain pedal; the star or the end of the bracket: let it up.[[wiki-piano-pedals]]

{{plate p-pedal | see=../6-the-marks/text.md#scene-5 | Pedal down, up, down.}}

#### Fingering and ornaments

Small numbers over notes are fingerings, 1 for the thumb to 5 for the little finger. Ornaments decorate a note: a
small grace note just before it, a mordent (a quick turn to the note above and back), a trill (a fast alternation
with the note above).[[wiki-fingering,wiki-mordent,wiki-acciaccatura]]

{{plate p-fingering | see=../6-the-marks/text.md#deeper-fingering | Fingers 1 to 5.}}

{{plate p-ornaments | see=../7-chopin-waltz/text.md#deeper-tuplets | Grace note, mordent, trill.}}

@@ group-roadmap
### F. The road map

#### Repeats and endings

Two dots before a double bar line send you back, to the matching repeat sign facing the other way or to the start.
Brackets marked 1 and 2 are first and second endings: play the first the first time, then skip to the second.[[wiki-repeat]]

{{plate p-repeat | see=../4-keys/text.md#scene-3 | Für Elise, bars 7 to 10.}}

#### D.C., D.S., Fine and Coda

Some pieces send you back with words. D.C. (da capo) means from the beginning; D.S. (dal segno), from the sign 𝄋.
"al Fine": stop at the word Fine. "al Coda": play to the coda sign 𝄌, then jump to the section marked Coda.[[wiki-dal-segno]]

{{plate p-dc-ds | see=../7-chopin-waltz/text.md#scene-5 | Two road maps and the order you play them in.}}

#### Form

Sections that come back get the same letter: A B A is a section, a different one, and the first again.[[wiki-form]]

@@ group-scores
### G. Kinds of score

#### Piano score, full score, part

A piano score has two staves. A full score has one staff for every instrument, stacked: a string quartet has four,
an orchestra a dozen or more. Each player reads a part: only their own staff, with the bars they rest counted.

{{plate p-full-score | see=../3-rhythm/text.md#scene-4 | The opening of Beethoven's Fifth: twelve staves.}}

{{plate p-part | see=../3-rhythm/text.md#scene-4 | Mozart's first violin part, alone.}}

#### Lead sheet and tab

A lead sheet gives only the tune on one staff, with chord names above it; players make up the rest. It is a later
format than the music in these lessons, from the twentieth century, and mostly used in jazz and popular music. The
example puts it on a much older tune, lesson 1's, which goes back to the 1760s;[[henle-hn165]] the chord names are
ours. Tab, for guitar, shows strings and frets instead of notes: it says where to put your fingers, not what the
note is.

{{plate p-lead-sheet | see=../1-the-staff/text.md#scene-1 | Lesson 1's tune as a lead sheet: the melody and its chord names.}}

@@ group-practice
### H. How to practise reading

#### Ten minutes a day

Reading is a habit more than a fact. A few minutes every day work better than an hour once a week. Choose music
easier than what you can play, and read something new each day, so that you read instead of remembering.

#### Before you play: scan

Before the first note, look at the whole page for half a minute: the clef and key signature, the time signature, the
tempo word, any repeats or D.S., where the music changes. Find two or three landmarks to come back to.

#### Clap, count, then play slowly

Clap the rhythm of a line while counting aloud. Then play or sing it slowly, with a metronome if you have one, and
raise the speed only when it goes without stopping. If you go wrong, keep going: the beat matters more than any one
note.

#### Practise here

The exercises in each lesson ask you to read before you hear. Turn "Note names" off, answer, then press play to check.
Lesson 7 ends with bars to read cold, before you hear them, and the last lesson gives you a whole page you have never
seen, to read on your own.

{{drills For daily practice (notes you miss come back more often, and your progress stays on your own device) | treble-N1 naming notes | keys-K1 naming keys | rhythm-R1 reading rhythms}}

@@ group-further
### Go further

Free places to learn to read music, with lessons that explain each sign at more length than this page:

- [An introduction to music theory](https://www.open.edu/openlearn/history-the-arts/music/an-introduction-music-theory/content-section-0), The Open University (OpenLearn): a free course of about eight hours, from the staff and clefs to note values, rests and time signatures. No sign-up needed to read it; a free account adds quizzes and progress tracking.
- [Lessons](https://www.musictheory.net/lessons) and [exercises](https://www.musictheory.net/exercises), musictheory.net: short illustrated lessons on the staff, note values, rests and time signatures, and drills for reading notes. Free; the site also sells its apps.
- [Music Fundamentals](https://human.libretexts.org/Bookshelves/Music/Music_Theory/Music_Fundamentals_%28Ewell_and_Schmidt-Jones%29), Terry B. Ewell and Catherine Schmidt-Jones (LibreTexts): a free open textbook on pitch, rhythm and metre, scales and keys, for when you want each rule written out.
- [Open Music Theory](https://openmusictheory.github.io/contents.html) (first edition), edited by Kris Shaffer and Robin Wharton from material by Kris Shaffer, Bryn Hughes and Brian Moseley: a free open textbook whose first chapters cover notation, rhythm and metre.
