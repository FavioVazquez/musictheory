<!--
Reading music, lesson 4, "Sharps, flats and keys": the lesson's text, the canonical copy.
Blocks start with "@@ <id>". Citations [[id]] are ids in lesson.json "sources".
Tokens follow content/SCHEMA.md and the reading track's additions (bars: clips, visual highlight, practice).
elise's clips and practice spans are in seconds, converted from bars with studio's fur-elise notes.json (repeat-aware;
see MEASURE.md "Seconds"); only its highlight spans stay in bars ("bars:"). Bar numbers are those of the studio's
engraving, work/reading/fur-elise (the pickup is bar 0; the first ending of the first repeat is bar 8, the second ending
bar 9; the second strain is bars 10-22, its endings bars 23 and 24); see MEASURE.md. k525 and nocturne times are seconds
from notes.json and sync.json.
Drafted 2026-11-29 (date -u).
-->

@@ hero
Beethoven's *Für Elise* begins by rocking between two neighbouring notes, and one of them carries a small sign: a
sharp. In this lesson you learn to read sharps, flats and naturals on a real score, and the key signature that sets
them for a whole piece.

@@ story-intro
Three pieces, each with its own signs. *Für Elise* writes its sharps and naturals right beside the notes. Mozart's
*Eine kleine Nachtmusik* writes one sharp at the start of every line, and Chopin's Nocturne in E-flat writes three
flats there. You need what lessons 1 to 3 gave you: the staff, the note names on the keyboard, and the time
signature. As before, you hear each thing before you see its sign.

@@ story-1
### 1. One key higher: the sharp

Listen for the first two notes. The tune starts by going back and forth between them, like a swing.

{{hear elise 0-5.016 | Für Elise, the opening (Sebastian Steppeler, piano, 2011)}}

{{choose The first two notes: how far apart are they? | the same note | very close: the next key down* | a big jump | Very close: the second note is the very next key down from the first. The tune swings between them, five notes in all, before it drops away to a lower note.}}

The first note is E. The second is not D: it is the black key between D and E, called D-sharp, written D♯. A
**sharp** (♯) is a sign before a note that raises it to the very next key up, often a black key: D♯ is the black key
just above D.[[omt-halfsteps]]

On the staff, D♯ sits on D's own line, the fourth line, with the ♯ just in front of it. The E sits in the space above.
So the swing you heard looks like a seesaw: space, line, space, line, space.

{{visual highlight elise accidental | Listen for: the swing, then look for the small signs just before some notes. | Most of them are sharps, 17 in all, before D♯s and G♯s (the black key just above G), in both hands; one D♯ in bar 15 has none, as scene 2 shows. Four are naturals, in bars 1, 5, 16 and 20 (scene 2 is about them), and one, in the left hand of the last bar, is a flat, which scene 4 explains.}}

What does the sharp change? Below is the opening twice: as Beethoven wrote it, and with every D♯ played as a plain D.
Nothing else changes.

{{demo elise-dsharp}}

Turn on Note names under the score to see D♯ printed under each one. Then tap a D♯ and the E beside it: two keys
side by side on the piano. Hear the opening again, now that you know the name:
{{hear elise 0-5.016 | the opening again: E, D♯, E, D♯, E}}

The distance from one key to the very next, black or white, is a **half step**, also called a semitone: E to D♯
is one. Two half steps make a whole step: from D to E there is a key in between, the black key D♯. Two pairs of
white keys have no black key between them, E and F, B and C, so each of those pairs is a half step too.[[omt-halfsteps]] On the white keys, a step on the staff, one letter to
the next, is a whole step, except E-F and B-C, which are half steps.

{{plate p-steps-kbd | Half steps and a whole step on the keyboard.}}

@@ story-2
### 2. Plain again: the natural, and the bar line

Listen for what follows the swing: the tune drops to B, then turns through D and C to A. Is that D the same as the D♯
in the swing? Try it at half speed.

{{hear elise 0.672-6.426 | bar 1 to bar 4: the swing, then B, D, C and A}}

{{choose That D after the B: D♯ again, or lower? | D♯ again | a little lower: a plain D* | A plain D, the white key just below D♯. Tap the second note of bar 1 and then the fifth to hear the difference.}}

That plain D has a sign of its own. A **natural** (♮) is a sign before a note that cancels a sharp or flat, so the
plain key is played again.[[omt-halfsteps]] Why does the D need one? A sharp, flat or natural written just before a
note is an **accidental**, and it holds for that note until the next bar line.[[wiki-accidental]] After the D♯ in bar
1, any later D on the same line in that bar would still be D♯. The score wants a plain D, so it writes ♮.

{{visual highlight elise bars:1-1 | Listen for: D♯, then plain D, then look at bar 1. | A sharp before the second note (D♯, on the fourth line) and a natural before the fifth (D, on the same line). Same line, two different keys: the signs decide.}}

The bar line works the other way too. The first D♯, before the first bar line, has its sharp. The next one, the second
note of bar 1, needs a sharp of its own, because the bar line wiped out the first.

Later, one bar holds two D♯s in the top staff but only one sharp. Listen for a leap up to a high E, then the swing again:

{{hear elise 29.802-34.487 | the leap, then the swing returns}}

{{visual highlight elise bars:15-15 | Listen for: the swing, then count the sharps in the top staff of bar 15 and the notes on D's line. | In the top staff, one sharp and two D♯s: the second note and the last, both on the fourth line. The sharp before the first still holds for the second, because no bar line has passed. The other sharp in the bar, in the lower staff (in treble clef here), belongs to a D♯ in the left hand: a sharp counts only on its own staff.}}

@@ story-3
### 3. Starting before the ONE: the upbeat

Listen for the first heavy beat, the ONE, and tap along. Does the music start on it?

{{hear elise 0-5.016 | Für Elise: find the first ONE}}

{{choose Where does the first ONE fall? | on the very first note | on the third note* | on the first longer note, A | On the third note, the E after the first D♯. The first two notes lead in. The next ONEs fall on the A and then on the B, the first longer notes.}}

The light beat just before a downbeat is the **upbeat**. Notes played on it that lead into the ONE are called a pickup,
and *Für Elise* starts with one.[[wiki-anacrusis]]

Now look at the time signature: 3 over 8. It means three short beats in a bar, each one an eighth note. The pickup
fills just one of those beats, with two sixteenth notes, so the first bar line comes after only two notes. Bar numbers
start at the first full bar, so bar 1 begins on the third note.[[wiki-anacrusis]] Under the pickup, the left hand
waits on an eighth rest.

{{visual highlight elise timesig | Listen for: the lead-in, then the ONE, then look at the two numbers after each clef. | 3 over 8 on both staves: three eighth-note beats in every full bar. Right after them come the pickup's two notes and the first bar line.}}

Hear it again, and tap ONE on the third note:
{{hear elise 0-5.016 | the pickup, then the ONE}}

You will hear a pickup again in scene 4, in Chopin.

Before Chopin, two more signs in *Für Elise*, at the end of its first line. The last thing in bar 8 is two dots and a
double bar line, thin then thick: a repeat sign. It sends you back to play the passage again from its start, here
the pickup. Over bar 8 is a bracket marked 1, and at the start of the next line, over bar 9, a bracket marked 2: the
**first and second endings**. The first time through, play bar 8 and go back. The second time, skip bar 8 and play
bar 9 instead, which leads on into the next part.[[wiki-repeat,mutopia-931]]

{{plate p-repeat | Für Elise, bars 7 to 10.}}

{{visual highlight elise repeat | Look for: two dots before a thin and a thick bar line at the end of the first line, then the brackets marked 1 and 2. | Lit: every repeat bar line and every ending bracket. The pair this scene is about: bar 8, under bracket 1, ends the first line with the repeat sign (back to the pickup); bar 9, under bracket 2, opens the second line and is played only the second time. The second part, from bar 10, does the same at its end: bracket 1 over bar 23, bracket 2 over bar 24.}}

The next part shows the other half of the sign. Right after bar 9, a thick and a thin bar line with two dots
after them mark where a passage to repeat begins, bar 10; at the end of bar 23 the dots before the double bar
send you back to bar 10, not to the pickup.[[wiki-repeat]]

Hear both ways through:
{{hear elise 7.819-12.341 | the first time: bars 6 to 8, then back to the start}}

{{hear elise 19.557-25.304 | the second time: bars 6 and 7, then bar 9 and on}}

@@ story-4
### 4. Signs set once: the key signature

Listen for the long notes in this phrase from Mozart's *Eine kleine Nachtmusik*, which you met in lesson 3.
How many are there?

{{hear k525 6.857-13.714 | Eine kleine Nachtmusik, bars 5-8 (score played by computer)}}

{{choose How many long notes did you hear? | two | four* | eight | Four: G at 0:07.3, F♯ at 0:09.0, G at 0:10.7 and F♯ at 0:12.4, each held while quick notes move around it. Turn on Note names: both long F♯s sit on the top line.}}

Look for a ♯ just before those F♯s. There is none. The sharp is written once, right after the clef at the start of
every line: the **key signature**. Its sharps or flats apply to every note of that name, in every octave, until
the key signature changes; an accidental overrides them until the bar line.[[puget-keysig,omt-major,wiki-keysig]] Here one sharp, at F's place on each staff (the top line of the treble staff), makes every F an F♯.

{{visual highlight k525 keysig | Listen for: the long F♯s, then look right after each clef. | One sharp on each of the four staves, at the place for F: every F in the movement is F♯ unless a sign says otherwise.}}

Now Chopin. Listen for the very first note: does it fall on the ONE, or lead in?

{{hear nocturne 1.0-15.68 | Chopin, Nocturne in E-flat, the opening (Frank Lévy, about 2014)}}

{{choose The first note: on the ONE, or before it? | before it: a pickup* | on the ONE | Before it: the first note (0:01.1) is a pickup, like the start of Für Elise. The first ONE comes with the long high note at 0:02.0.}}

That first note is B-flat. A **flat** (♭) is a sign before a note that lowers it to the very next key down, often a
black key: B♭ is the black key just below B.[[omt-halfsteps]] The tune also plays E♭ (0:07.3) and, later, A♭
(0:14.4). None of them has a flat beside it in Chopin's score.[[mutopia-1590]] Look at the start of the line:

{{visual highlight nocturne keysig | Listen for: the first note, then look right after each clef. | Three flats on both staves, at the places for B, E and A: every B, E and A is played one key lower unless an accidental says otherwise (the left hand's E♮ in bar 2 is one).}}

Hear the opening again. It starts on B♭, and at 0:08.6 another B♭ leads in to the next phrase, a pickup again:
{{hear nocturne 1.0-9.6 | B♭, E♭, then B♭ again, into the next ONE}}

Why does Mozart's key signature have one sharp? A major scale climbs from its home note to the next note of the
same name in seven steps, always in the same pattern: whole, whole, half, whole, whole, whole, half. Starting on C,
the white keys fit the pattern exactly, so C major needs no sharps or flats. Starting on G, the white keys go wrong at
the top, twice: E to F is a half step where the pattern needs a whole step, and F to G a whole step where it
needs a half. Raising F to F♯ mends both: E to F♯ is a whole step, F♯ to G a half. That F♯ is G major's one
sharp, the one in the key signature of *Eine kleine Nachtmusik*.[[omt-major,omt-halfsteps]]

{{plate p-scale-c | C major, with its steps marked.}}

{{plate p-scale-g | G major: the pattern needs F♯.}}

@@ story-5
### 5. No signs at all: major or minor?

*Für Elise* has no key signature: nothing between the clef and the time signature. Listen for where its first phrase
comes to rest, and hum the last note.

{{hear elise 6.396-10.937 | Für Elise: the first phrase comes to rest}}

{{visual highlight elise bars:8-8 | Listen for: the last note, then find it in bar 8. | A, in the second space of the treble staff, under the bracket marked 1. That is where the phrase comes to rest.}}

{{ask Does that last note sound like a place the tune comes home to? | Many listeners hear it as home. It is A, and the left hand's first note, in bar 2, is a low A too. If you heard it differently, listen once more for the last note only.}}

Bach's Prelude in C, from the Listen course, has no key signature either. Its first note, middle C, is its home note:

{{hear ch:how-to-listen/bach-prelude 0-14.32 | Bach, Prelude in C (Kimiko Ishizaka, recorded 2014)}}

{{ask Which of the two sounds brighter to you, Bach or Beethoven? | Many listeners hear Bach as brighter and Für Elise as darker, but there is no right answer. The next paragraph names one musical difference between them: one is major, the other minor.}}

The notes a piece is built from, heard around one home note, make up its **key**. Keys come in two kinds,
**major and minor**.[[omt-major,omt-minor]] C major and A minor share the same seven letter names with no sharps or flats,
so neither has a key signature.[[wiki-keysig]] Every key
signature serves one major and one minor key in the same way.[[wiki-keysig]] So the key signature alone cannot tell
you major or minor: the home note decides.[[omt-minor]] Bach's home note is C, so his prelude is in C major. Beethoven's
is A, so *Für Elise* is in A minor.[[mutopia-931,henle-lvbwv]] Its D♯s and G♯s are accidentals: they come and go
inside the bars and leave the key as it is. A minor often raises G to G♯ this way.[[puget-minor-keysig]]

Hear it again, now knowing the key:
{{hear elise 0-10.937 | Für Elise from the start: A minor, with no key signature}}

Chapter 4 of Listen follows Mozart's movement into other keys and home again, and chapter 6 plays the whole nocturne.
Some pieces change their key signature partway through; the new one holds from there on.[[wiki-keysig]]

@@ read-aloud
Follow the first phrase of *Für Elise* on the lit score, from the pickup to the A, the way a reader does.

First, find your landmark: the top staff and its first two notes, E in the top space and D♯ on the line below with
its sharp. That seesaw is easy to spot again.

{{hear elise 0-6.426 | the opening: watch the seesaw}}

Next, let the left hand help. While the right hand swings, the lower staff holds a rest for the whole bar, in bars 1
and 5. If you lose the light, find a whole-bar rest in the lower staff: the seesaw is right above it. Then come three
quick rising notes in the left hand, in bars 2, 3 and 4, each under one of the tune's longer notes.

Then watch the seesaw come back. At the end of bar 4 the swing starts again; bars 5 and 6 play bars 1 and 2 once more,
and bar 7 turns towards home.

{{hear elise 4.986-10.937 | the swing again, then home to A}}

Last, the jump back. After bar 8, two dots by a double bar line send the player back to the start. If the light jumps
to the pickup, don't chase it: look back to the first line and find the seesaw. The second time round, the ending
marked 2 leads on.

{{visual highlight elise repeat | Listen for: the end of the phrase, then look for dots by the bar lines and brackets marked 1 and 2. | They mark a repeat: play to the bracket marked 1, go back to the start, then skip 1 and play 2. The second part repeats the same way, but its repeat goes back only to the dots at the start of bar 10: bars 10 to 22, then bracket 1 (bar 23) the first time and bracket 2 (bar 24) the second.}}

Now play the whole excerpt in the listening guide below and follow it to the end.

@@ now-you-can-read
- A sharp, a flat and a natural, and why an accidental lasts only until the bar line ([scene 1](#scene-1), [scene 2](#scene-2), [scene 4](#scene-4)): {{hear elise 0.672-6.426 | bar 1: D♯, then a plain D}}
- A key signature, one sharp or three flats, set once and kept until it changes ([scene 4](#scene-4)): {{hear nocturne 1.0-9.6 | B♭ and E♭, set by the key signature}}
- A pickup before the first ONE, and the home note that tells major from minor when the key signature can't ([scene 3](#scene-3), [scene 5](#scene-5)): {{hear elise 6.396-10.937 | home to A: A minor}}

@@ practice
Seven short rounds: five on *Für Elise*, then two on the key signatures of Chopin and Mozart. Turn "Note names" off first: read and answer, then press play, and turn the names on to check yourself.

{{practice name elise 0.215-5.016 | Name the lit note: the second note of the piece. Look just in front of it. | D♯}}

{{practice name elise 0.672-5.016 | Name the lit note: the fifth note of bar 1. Look at the sign in front of it. | D}}

{{practice read elise 2.118-6.426 | Bar 3, top staff: which note is sharp? | the B | the E | the G* | G♯, the third note: on the second line with a ♯ in front, the black key just above G. Press play to hear it.}}

{{practice read elise 30.794-34.487 | Bar 15: how many D♯s are written in the top staff? | one | two* | three | Two in the top staff, the second note and the last, both on the fourth line, but only one sharp, before the first: it lasts until the bar line, so the second D♯ needs none. Listen: the left hand plays a D♯ of its own just before them, on the lower staff (in treble clef here), with its own sharp. The clip runs on into bar 16, where the swing brings one more D♯, with its own sharp after the bar line.}}

{{practice read elise 19.557-25.304 | Road map: the second time through, after bar 7, which bar do you play next? | bar 9, under bracket 2* | bar 8, under bracket 1 | bar 1, from the start | Bar 9: the second time, skip the first ending (bar 8, at the end of the first line) and play the second, at the start of the next line. Press play: bars 6 and 7, then bar 9's rising notes lead on.}}

{{practice read nocturne 1.0-9.6 | Chopin's nocturne, before you hear it: read its key signature. With flats, the next-to-last flat names the major key. Which major key is it? | E-flat major* | A-flat major | B-flat major | E-flat major. The signature has three flats, B♭, E♭ and A♭, and with flats the next-to-last one names the major key: E♭. (Taking the last flat gives A-flat major, the first B-flat major: both wrong.) Press play to hear the opening.}}

{{practice read k525 6.857-13.714 | Mozart's key signature has one sharp, F♯. Which major scale needs F♯ and no other sharp or flat? | G major* | D major | F major | G major: from G the pattern whole, whole, half, whole, whole, whole, half needs F♯ as its seventh note and white keys for all the others. D major needs C♯ as well, and F major needs B♭. Press play to hear Mozart in G major.}}

{{drills To keep reading sharps, flats and key signatures: | treble-N4 notes with sharps and flats | keys-K1 keys up to three sharps or flats | keys-K2 every major key}}

@@ demo-elise-dsharp
The opening of *Für Elise*, from the pickup to the A at the first ending, twice. First as Beethoven wrote it, with D♯;
then with each of its four D♯s played as a plain D. The left hand, the tempo and the loudness stay the same, and so does
the plain D that already comes later in bar 1 and bar 5. Listen to the swing at the start of each.[[mutopia-931]] (Scene 1.)

@@ deeper-spelling
On the piano D♯ and E♭ are the same black key; notes spelled differently that sound the same are
called enharmonic.[[omt-halfsteps]] The spelling shows where the note sits on the staff. Written as D♯, the note
sits on the line just below E, a neighbour to E; written as E♭, it would sit on E's own space, as if it were a kind of
E. The edition spells it D♯ wherever it is E's neighbour, and so does this lesson.[[mutopia-931]]

A courtesy accidental is a reminder the rules don't require: a sign repeated later in the same bar, or one written in
the next bar even though the bar line has already cancelled the accidental.[[wiki-accidental]] This engraving has
none: the second D♯ in the top staff of bar 15 goes without, as the rule allows. An accidental also carries across a
bar line when its note is tied over it.[[wiki-accidental]]

@@ deeper-keys
Each major key shares its key signature with a minor key, its relative
minor.[[wiki-keysig]] One sharp is G major or E minor; three flats are E-flat major or C minor;[[wiki-keysig,puget-minor-keysig]] no
sharps or flats are C major or A minor.[[wiki-keysig]] Mozart's movement is in G major,[[kv-525]] Chopin's nocturne
in E-flat major.[[imslp-chopin-op9]] A useful clue is the last note, and the lowest note of the last chord: pieces usually end on
the home note, the tonic. The first note is a weaker clue: a pickup can start on another note, as *Für
Elise* starts on E.[[omt-minor,mutopia-931]]

Compared with the major key on the same home note, a minor key lowers the third note, and usually the sixth and
seventh too.[[omt-minor]] The seventh is often raised back, and that raised note is written as an accidental,
not in the key signature.[[puget-minor-keysig]] In A minor the seventh note is G, raised to G♯: the G♯ you saw in bar 3,
in both hands, the very next key down from the home note A.

@@ deeper-order
Key signatures add their signs in a fixed order. Sharps: F, C, G, D, A, E, B. Flats: the same letters backwards, B,
E, A, D, G, C, F.[[wiki-keysig]] So one sharp is always F♯, two are F♯ and C♯, and three flats are always B♭, E♭ and
A♭, as in the nocturne.

The signature also names the major key. With sharps, go up a half step from the last sharp: one sharp, F♯, gives G
major. With flats, the next-to-last flat names the key: B♭, E♭, A♭ gives E-flat major, the nocturne's key. One flat
has no next-to-last; it is F major.[[wiki-keysig]] Each signature also belongs to a minor key, as the box above
says. The waltz in [lesson 7](../7-chopin-waltz/text.md) has four sharps, F♯, C♯, G♯ and D♯: a half step above D♯ is
E, so E major or its relative minor, C-sharp minor, the waltz's own key.

{{plate p-sharps-order | The seven sharps in order.}}

{{plate p-flats-order | The seven flats in order.}}

{{plate p-keysigs | Five key signatures and their keys.}}

@@ deeper-pickup
When a piece starts with a pickup, the bar before a repeat sign is usually short
by the length of the pickup, so that together they make a whole bar.[[wiki-anacrusis]] *Für Elise* does exactly this: its
pickup is one eighth-note beat, and the first ending (bar 8) holds two, a quarter note A. Played again from the
pickup, the two make one full bar of three. The second ending (bar 9) is different: an eighth-note A and a short rest, then three
rising sixteenth notes, B, C and D, that lead into the second part like a new pickup.[[mutopia-931]]

In this lesson 3/8 is read simply as three short beats in a bar. Musicians also feel some pieces in 3/8 as one beat to a
bar; that way of counting is not part of these lessons.

@@ deeper-title
Nobody knows who Elise was. Beethoven's own manuscript of the finished piece is lost. The piece was first printed
in 1867, forty years after his death, by the scholar Ludwig Nohl, who reported that the manuscript was headed "Für
Elise am 27 April zur Erinnerung von L. v. Bthvn" (For Elise, on 27 April, in remembrance, from L. v. Bthvn); the year
was probably 1810.[[henle-lvbwv,wiki-fur-elise]] Because Nohl said it came from the estate of Therese Malfatti, some
scholars have wondered whether he misread "Therese" as "Elise". Others have proposed different women named Elise or
Elisabeth, and none of the answers is settled.[[henle-lvbwv,wiki-fur-elise]] A sketch of the opening tune survives from 1808, and a
fuller draft from about 1810.[[henle-lvbwv]]
