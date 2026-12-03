% Arcangelo Corelli, Sonata XII "Follia", Op. 5 (Rome, 1700): the theme and the first three variations
% (bars 1-64 of the movement). Encoded for the course "Listen" (chapter 2) from the edition by Joseph Joachim and
% Friedrich Chrysander (Les oeuvres de Arcangelo Corelli, vol. 3, London: Augener, c. 1890; public domain; scan on
% the Internet Archive, item "12-violin-sonatas-op.-5"), compared with the Werner Icking Music Archive reprint of
% the same text. That edition writes D minor without a key signature; a modern one-flat signature is used here.
% Bass: "Violone e Cimbalo" (figures not encoded). Our encoding: public domain (CC0).
\version "2.18.0"
\header { title = "Sonata XII, Follia (theme and variations 1-3)" composer = "Arcangelo Corelli" }

themeA = { d''4 d''4. e''8 | cis''2 cis''4 | d''4 d''4. c''16 d''16 | e''2 e''4 | }
varTwoA = { d''8 f''8 a''8 f''8 d''8 f''8 | e''8 a''8 cis''8 e''8 a'8 cis''8 | d''8 f''8 a''8 f''8 d''8 f''8 |
          e''8 g''8 c'''8 g''8 e''8 g''8 | a''8 f''8 a''8 c'''8 a''8 f''8 | }
runD = { d''16 a'16 b'16 cis''16 d''16 f'16 g'16 a'16 d'16 f'16 e'16 d'16 | }
runBass = { a16 e16 fis16 gis16 a16 cis16 d16 e16 a,16 cis16 b,16 a,16 | }
runBassC = { c'16 g16 a16 b16 c'16 e16 f16 g16 c16 e16 d16 c16 | }

violin = {
  % Theme (Adagio)
  \themeA
  f''4 f''4. g''8 | e''2 e''4 | d''8 cis''8 d''4. e''8 | cis''2 cis''4 |
  \themeA
  f''4 f''4. g''8 | e''4. e''8 f''4 | d''4 d''4. cis''8 | d''2. |
  % Variation 1
  r4 a'4 d''4 | r4 e''4 g''4 | r4 d''4 f''4 | r4 g''4 c'''4 | r4 c''4 f''4 | r4 e''4 a''4 |
  f''8 a'8 d''4. e''8 | cis''2. |
  r4 a'4 d''4 | r4 e''4 g''4 | r4 d''4 f''4 | r4 g''4 c'''4 | r4 a''4 d'''4 | bes''4. a''8 g''8 a''8 |
  f''8 e''8 e''4. d''8 | d''2. |
  % Variation 2 (Allegro)
  \varTwoA
  g''8 c''8 e''8 g''8 a''8 e''8 | f''8 a'8 d''8 f''8 e''8 d''8 | cis''2 cis''4 |
  \varTwoA
  g''8 e''8 g''8 bes''8 a''8 g''8 | f''8 e''8 e''4. d''8 | d''2. |
  % Variation 3
  \runD cis'2 r4 | \runD e'2 r4 |
  f''16 c''16 d''16 e''16 f''16 a'16 bes'16 c''16 f'16 a'16 g'16 f'16 | e'2 r4 | \runD cis'2 r4 |
  \tuplet 3/2 { d''8 f''8 d''8 } \tuplet 3/2 { a'8 d''8 a'8 } \tuplet 3/2 { f'8 a'8 d''8 } | cis''2 r4 |
  \tuplet 3/2 { d''8 f''8 d''8 } \tuplet 3/2 { a'8 d''8 a'8 } \tuplet 3/2 { f'8 d''8 f''8 } | e''2 r4 |
  \tuplet 3/2 { f''8 a''8 f''8 } \tuplet 3/2 { c''8 f''8 c''8 } \tuplet 3/2 { a'8 f''8 a''8 } |
  g''4 ~ \tuplet 3/2 { g''8 a''8 e''8 } \tuplet 3/2 { f''8 g''8 e''8 } |
  \tuplet 3/2 { f''8 g''8 e''8 } e''4. d''8 | d''2. |
}

bass = {
  % Theme
  d2. | a,2. | d2. | c2. | f2. | c2 cis4 | d4 bes,2 | a,2. |
  d2. | a,2. | d2. | c2. | f2. | c4. cis8 d4 | g,4 a,2 | d2. |
  % Variation 1
  d'4 f4 d4 | a4 cis4 a,4 | d4 f4 d4 | c4 e4 c4 | f4 a4 f4 | c'4 e4 cis4 | d8 c8 bes,2 | a,4. b,8 cis8 a,8 |
  d4 f4 d4 | a4 cis4 a,4 | d4 f4 d4 | c4 e4 c4 | f4 fis2 | g4. cis8 d4 | g,4 a,2 | d,2. |
  % Variation 2
  d2. | a,2. | d2. | c2. | f2. | c2 cis4 | d4 bes,2 | a,2. |
  d2. | a,2. | d2. | c2. | f2. | c2 cis4 | d8 g,8 a,2 | d2. |
  % Variation 3
  r2. | \runBass d2 r4 | \runBassC f2 r4 | \runBassC d4 bes,2 | \runBass
  d2 r4 | \tuplet 3/2 { a8 cis'8 a8 } \tuplet 3/2 { e8 a8 e8 } \tuplet 3/2 { cis8 e8 a8 } |
  f2 r4 | \tuplet 3/2 { c'8 e'8 c'8 } \tuplet 3/2 { g8 c'8 g8 } \tuplet 3/2 { e8 g8 c'8 } |
  a2 r4 | \tuplet 3/2 { b8 d'8 b8 } \tuplet 3/2 { cis'8 e'8 cis'8 } \tuplet 3/2 { d'8 e'8 cis'8 } |
  \tuplet 3/2 { d'8 bes8 g8 } a4 a,4 | d2. |
}

\score {
  <<
    \new Staff { \set Staff.instrumentName = "Violin" \clef treble \key d \minor \time 3/4
                 \tempo "Adagio" 4 = 60 \violin }
    \new Staff { \set Staff.instrumentName = "Cello (violone)" \clef bass \key d \minor \time 3/4 \bass }
  >>
}
