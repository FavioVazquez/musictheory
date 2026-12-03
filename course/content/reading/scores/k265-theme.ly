\version "2.24.0"

%{
  Mozart, 12 Variations on "Ah, vous dirai-je, Maman", K. 265 (300e): the THEME only (24 bars), for piano.
  Set for the musictheory course, "Reading music" lesson 1, on 2026-11-29 (reading-music lane).

  First edition (not available to us): Vienna, Christoph Torricella, 1785, titled "Airs variés pour le Clavecin,
  ou Forte Piano"; it carries no plate number, and only two incomplete copies are known (Ulrich Konrad, preface to
  G. Henle Verlag HN 165, 2005: https://henle.de/media/4c/7b/a4/1690886062/0165-1690886062-sync.pdf). IMSLP has no
  scan of it, and the IMSLP file server (Mozart-Werke 1878, NMA, Porro) could not be reached from here.

  Transcribed from (both public domain; scans read as page images on 2026-11-29):
  1. C. F. Peters, Leipzig, n.d., plate 6695: Mozart, "Variationen für Pianoforte solo", No. 3, "Ah! Vous
     dirai-je, Maman", p. 24 (edited by Louis Köhler and Adolf Ruthardt). IMSLP #40557, read from the Internet
     Archive's mirror of the IMSLP files:
     https://archive.org/details/imslp-variations-on-ah-vous-dirai-je-maman-k265300e-mozart-wolfgang-amadeus
     (PMLP55775-Mozart_Variationen_fuer_Pianoforte_solo_Peters_6695_No_3_Ah_Vous_direz_je_maman.pdf,
     sha256 8c3d89757c1c63571f8c7fc26d238b5b14223c08653e83806d23361dfa28a3d7).
  2. Checked note by note against an undated manuscript copy, "À vous dirais-je maman. 12 Variazioni in C per
     Cembalo di W. A. Mozart", Bibliothèque nationale de France, Rés. 2345, Gallica ark:/12148/btv1b10861389j
     (https://gallica.bnf.fr/ark:/12148/btv1b10861389j), page 2 "Thema", read from the Wikimedia Commons copies
     of the Gallica images.

  The two agree on every pitch, octave and rhythm below, on the clefs (treble, bass), the key (C major, no key
  signature), the time signature (2/4) and the repeats (||: bars 1-8 :||: bars 9-24 :||).
  Left out on purpose:
  - ornaments, because the two sources differ: the copy writes a trill (tr) on the dotted eighth of bars 7, 15
    and 23; Peters has none in bar 7 and a three-note grace figure before the dotted eighth in bars 15 and 23;
  - Peters' dynamics (mf, p, hairpins), slurs and fingering are left out, as is the single slur in the copy
    (right hand, e'' to d'', bar 16).
  Pitches are absolute (c' = middle C = C4). Bar numbers count written bars, 1-24.
%}

\header {
  title = "Ah, vous dirai-je, Maman"
  subtitle = "Theme of the 12 Variations, K. 265 (300e)"
  composer = "Wolfgang Amadeus Mozart (1756-1791)"
  source = "C. F. Peters, Leipzig, plate 6695 (IMSLP #40557), checked against BnF Rés. 2345 (manuscript copy)"
  tagline = ##f
}

global = {
  \key c \major
  \time 2/4
}

right = {
  \global
  \clef treble
  \repeat volta 2 {
    c''4 c'' | g'' g'' | a'' a'' | g'' g'' |          % bars 1-4
    f'' f'' | e'' e'' | d''4 d''8. e''16 | c''2 |     % bars 5-8
  }
  \repeat volta 2 {
    g''4 g'' | f'' f'' | e'' e'' | d'' d'' |          % bars 9-12
    g'' g'' | f'' f'' | e''4 e''8. f''16 | e''4 d'' | % bars 13-16
    c'' c'' | g'' g'' | a'' a'' | g'' g'' |           % bars 17-20
    f'' f'' | e'' e'' | d''4 d''8. e''16 | c''2 |     % bars 21-24
  }
}

left = {
  \global
  \clef bass
  \repeat volta 2 {
    c4 c' | e' c' | f' c' | e' c' |                   % bars 1-4
    d' b | c' a | f g | c2 |                          % bars 5-8
  }
  \repeat volta 2 {
    e'4 g | d' g | c' g | b g |                       % bars 9-12
    e' g | d' g | c'4 c'8. d'16 |                     % bars 13-15
    << { c'4 b } \\ { g2 } >> |                       % bar 16: c' b over a held g
    c4 c' | e' c' | f' c' | e' c' |                   % bars 17-20
    d' b | c' a | f g | c2 |                          % bars 21-24
  }
}

\score {
  \new PianoStaff <<
    \new Staff = "rh" \right
    \new Staff = "lh" \left
  >>
  \layout { }
  \midi { }  % no tempo mark in either source; the render tempo is set by the studio
}
