\version "2.24.0"

%{
  Beethoven, Symphony No. 9 in D minor, Op. 125, finale: the "Ode to Joy" theme,
  melody only, as first stated by the cellos and double basses (Allegro assai).
  Set for "Reading music", Lesson 2 (musictheory course), 2026-11-29.

  SOURCE (read from the scan, not from memory)
    First edition of the full score: Mainz: B. Schott's Söhne, n.d. [1826], plate 2322.
    Scan: Wikimedia Commons, "File:Beethoven - Symphonie Nr.9, Partiturerstausgabe 1826.pdf"
      https://commons.wikimedia.org/wiki/File:Beethoven_-_Symphonie_Nr.9,_Partiturerstausgabe_1826.pdf
      (public domain; the same scan as IMSLP file #46254,
      https://imslp.org/wiki/Symphony_No.9,_Op.125_(Beethoven,_Ludwig_van) ).
      PDF of 228 pages, sha1 61ad337625c43c87e6705d617e03adc503e75144 (downloaded 2026-11-29).
    Read: printed pages 101-102 (PDF pages 103-104), the Violoncello and Basso staves from
      "All.o assai" onward. This is bars 92-107 in the usual bar numbering of the finale
      (Wikipedia's form table puts the Allegro assai at bar 92; the scan has no bar numbers).
      The statement runs 24 bars (92-115): bars 108-114 repeat bars 100-106 note for note, and
      bar 115 begins like 107 (E4. D8) but its D is a quarter note, followed by a quarter A that
      leads the cellos into the next statement (checked on PDF page 104). This setting stops
      after the first 16 bars (92-107), whose bar 107 ends on a half note D.
    Read on 2026-11-29 from 300 dpi renders of the scan.

  WHAT THE EDITION SHOWS (in D major, two sharps, bass clef, cellos sounding F#3 at the start)
    Time signature C (common time), printed without a stroke; "All.o assai", half note = 80.
    Bar 92:  F#2 G4 A4            (the first two notes of the sung tune are one half note here)
    Bar 93:  A G F# E
    Bar 94:  D2 E4 F#4
    Bar 95:  F#4. E8 E2
    Bar 96-99: as 92-95, ending E4. D8 D2
    Bar 100: E2 F#4 D4
    Bar 101: E4 F#8 G8 F#4 D4
    Bar 102: E4 F#8 G8 F#4 E4
    Bar 103: D4 E4 A,4 F#4~     (low A = A2; the F# on beat 4 is TIED over the bar line:
    Bar 104: F#4 F#4 G4 A4       the last phrase enters a beat early. Bar 104 has four quarter
                                 notes, the first being the tied F#. Confirmed again at 111-112.)
    Bar 105: A G F# E
    Bar 106: D2 E4 F#4
    Bar 107: E4. D8 D2
    Dynamics (p at 92, cres. at 103, p at 104) and slurs are in the edition and left out here:
    this setting is for reading pitches, and the reading lesson does not teach them.

  HOW IT IS SET HERE
    Transposed down a major second, D major -> C major, so every note is a white key
    (F# -> E, G -> F, A -> G, E -> D, D -> C, low A -> G). Rhythm, ties and bar lengths unchanged.
    Moved up an octave and written in the treble clef: the cellos' F#3 becomes E4, so the tune
    sits on the treble staff, from G3 (bar 12, below two ledger lines) to G4 (the clef's line),
    with middle C on its ledger line in bars 3, 7, 8, 9, 10, 12, 15 and 16.
    Bar 1 here = bar 92 in Beethoven's score (bar n here = bar n + 91).
%}

\header {
  title = "Ode to Joy (theme)"
  composer = "Ludwig van Beethoven"
  subtitle = "Symphony No. 9, finale (1824): melody only, set in C major"
  tagline = ##f
}

melody = {
  \clef treble
  \key c \major
  \time 4/4
  \tempo "Allegro assai" 2 = 80
  % bars 1-4 (Beethoven 92-95)
  e'2 f'4 g'4 | g'4 f'4 e'4 d'4 | c'2 d'4 e'4 | e'4. d'8 d'2 |
  % bars 5-8 (96-99)
  e'2 f'4 g'4 | g'4 f'4 e'4 d'4 | c'2 d'4 e'4 | d'4. c'8 c'2 |
  % bars 9-12 (100-103): the last note of bar 12 is tied into bar 13
  d'2 e'4 c'4 | d'4 e'8 f'8 e'4 c'4 | d'4 e'8 f'8 e'4 d'4 | c'4 d'4 g4 e'4 ~ |
  % bars 13-16 (104-107)
  e'4 e'4 f'4 g'4 | g'4 f'4 e'4 d'4 | c'2 d'4 e'4 | d'4. c'8 c'2 \bar "|."
}

\score {
  \new Staff \with { midiInstrument = "acoustic grand" } \melody
  \layout { }
  \midi { }
}
