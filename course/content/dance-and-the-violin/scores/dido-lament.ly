% Henry Purcell, Dido and Aeneas (c. 1689), Act III: "When I am laid in earth" (Dido's Lament).
% Encoded for the course "Listen" (chapter 2) from the public-domain full score on Wikimedia Commons,
% "Dido and Aeneas - ukr (score).pdf" (user A1, released into the public domain), checked against
% W. H. Cummings's edition (Novello, 1889, public domain). The opening follows Cummings: the ground starts on a
% half-bar upbeat G. The first half's repeat is written out, so the bars run as they sound; the aria ends, as
% in both editions, on the C-D bar (the half close the following chorus resolves). Our encoding: public domain (CC0).
\version "2.18.0"
\header { title = "When I am laid in earth" composer = "Henry Purcell" }

% ---- the repeated block (Cummings/ukr bars 7-14) ----
voiceRep = { bes'2 a'2 b'2 | c''4. bes'8 a'4. g'8 fis'4. g'8 | fis'1 d''4. ees''8 | d''4. c''8 bes'2. a'4 |
             bes'1 ees''2 | ees''4 a'4 a'2 d''2 | d''8 g'8 g'4 a'2 g'4. fis'8 | a'1 r2 | }
vnIRep = { d'1 d'2 | g'1 c'2 | d'1 d'2 | ees'2 d'1 | d'1 g'2 | a'1 bes'4 a'4 | g'2 fis'2 g'2 | fis'1 g'2 | }
vnIIRep = { c'1 d'2 | d'2 c'1 | c'1 bes2 | a2 a1 | g1 bes2 | c'2 d'1 | d'2 c'1 | c'1 d'2 | }
vaRep = { a1 a2 | g1 g2 | a1 g2 | g1 fis2 | g2 g'2 ees'2 | <a ees'>4. <a ees'>16 a16 <a d'>2 a2 | bes2 c'1 | a1 bes2 | }
vcRep = { fis1 f2 | e1 ees2 | d1 bes,2 | c2 d2 d,2 | g,1 g2 | fis1 f2 | e1 ees2 | d1 bes,2 | }

% ---- the ground, as the cello plays it after the first statement ----
groundA = { fis1 f2 | e1 ees2 | d1 bes,2 | c2 d2 d,2 | g,1 g2 | }

dido = {
  \partial 2 r2 | R1.*4 |
  g'2 a'2 bes'2 |
  \voiceRep
  R1. | g'2 a'2 bes'2 |
  \voiceRep
  r1 r4 d''4 |
  d''4. d''8 d''2 r2 | r1 r4 d''4 | d''4. d''8 d''2 r2 | r1 d''2 |
  c''2 bes'2 c''4 a'4 | bes'4. c''8 c''2. d''4 | d''1 r4 d''4 |
  g''4. g''8 g''2. c''4 | d''8 ees''8 f''2 ees''4 d''2 | c''4 bes'4 bes'2 a'4 g'4 | g'1 r4 d''4 |
  d''4. d''8 d''2 r2 | r1 r4 d''4 | d''4. d''8 d''2 r4 d''4 |
  c''2 bes'2 c''4 a'4 | bes'4. c''8 c''2. d''4 | d''1 r4 d''4 |
  g''4. g''8 g''2. c''4 | d''8 ees''8 f''2 ees''4 d''2 | c''4 bes'4 bes'2 a'4 g'4 | g'1. |
  R1.*9 |
}

words = \lyricmode {
  When I am
  laid, _ am laid _ _ _ _ in earth, may my wrongs _ _ cre -- ate No trou -- _ ble, no trou -- _ ble in _ thy breast;
  When I am
  laid, _ am laid _ _ _ _ in earth, may my wrongs _ _ cre -- ate No trou -- _ ble, no trou -- _ ble in _ thy breast;
  Re -- mem -- ber me! re -- mem -- ber me! but ah! _ _ _ for -- get my _ fate,
  re -- mem -- ber me! but ah! _ _ _ _ for -- _ get my _ fate.
  Re -- mem -- ber me! re -- mem -- ber me! but ah! _ _ _ for -- get my _ fate,
  re -- mem -- ber me! but ah! _ _ _ _ for -- _ get my _ fate.
}

violinI = {
  \partial 2 r2 | R1.*4 |
  d'1 d'2 |
  \vnIRep
  g'2 fis'1 | g'2 d'1 |
  \vnIRep
  g'2 fis'1 |
  g'1 bes'2 | bes'2 a'2 a'2 ~ | a'2 g'2 c''2 | c''2 bes'2 bes'2 | a'2 g'2 a'4 fis'4 | g'2 a'1 | a'1 d''2 ~ |
  d''2 c''1 | c''2 bes'1 | a'4 g'4 g'2 fis'2 |
  g'1 bes'2 | bes'2 a'2 a'2 ~ | a'2 g'2 c''2 | c''2 bes'2 bes'2 | a'2 g'2 a'4 fis'4 | g'2 a'1 | a'1 d''2 ~ |
  d''2 c''1 | c''2 bes'1 | a'4 g'4 g'2 fis'2 | g'1. |
  R1.*2 |
  r1 g''2 ~ | g''2 fis''2 f''2 ~ | f''2 e''2 ees''2 ~ | ees''2 d''2 d''2 ~ | d''2 cis''2 c''2 ~ | c''2 b'2 bes'2 |
  a'2 a'2. g'4 |
}

violinII = {
  \partial 2 r2 | R1.*4 |
  bes1 bes2 |
  \vnIIRep
  ees'2 d'1 | d'2 c'2 bes2 |
  \vnIIRep
  ees'2 d'1 |
  d'1 d'2 | d'2 ees'2 d'2 | g'1 g'2 | fis'1 g'2 | ees'2 d'1 | d'2 ees'1 | d'1 a'2 |
  bes'2. a'4 g'2 | a'1 g'2 | ees'2 d'1 |
  d'1 d'2 | d'1 d'2 | d'2 e'4 fis'4 g'2 | fis'1 g'2 | ees'2 d'1 | d'2 ees'1 | d'1 a'2 |
  bes'2. a'4 g'2 | a'1 g'2 | ees'2 d'1 | d'1. |
  r1 d''2 ~ | d''2 cis''2 c''2 ~ | c''2 b'2 bes'2 ~ | bes'2 a'2 d''2 | d''2. d''4 c''4. bes'8 | a'1 a'2 |
  bes'2. a'4 g'2 | a'1 g'2 | g'2 fis'2. g'4 |
}

viola = {
  \partial 2 r2 | R1.*4 |
  g1 g2 |
  \vaRep
  a2 a1 | bes2 a2 g2 |
  \vaRep
  a2 a1 |
  bes1 bes2 | c'1 a2 | bes1 g2 | a1 g2 | a2 bes2 a2 | g2 fis2 g2 | a1 a2 |
  g2 c'2 ees'2 | a2 d'1 | g2 d'2 c'2 |
  bes1 bes2 | c'1 a2 | bes2 c'4 bes4 a4 g4 | a1 g2 | a2 bes2 a2 | g2 fis2 g2 | a1 a2 |
  g2 c'2 ees'2 | a2 d'1 | g2 d'2 c'2 | bes1 bes'2 ~ |
  bes'2 a'2 a'2 ~ | a'2 g'2. a4 | fis'1 d'2 | d'2 c'2 a2 | bes1 c'2 | d'1 d'2 |
  g1 g'2 | fis'1 d'2 | ees'2 d'2. d'4 |
}

cello = {
  \partial 2 g2 |
  fis1 f2 | e1 ees2 | d1 bes,2 | c2 d1 |
  g,1 g2 |
  \vcRep
  c2 d2 d,2 | g,1 g2 |
  \vcRep
  c2 d2 d,2 |
  g,1 g2 | \groundA \groundA \groundA \groundA \groundA
  fis1 f2 | e1 ees2 | d1 bes,2 | c2 d2 d,2 |
}

\score {
  <<
    \new Staff { \set Staff.instrumentName = "Violin 1" \clef treble \key g \minor \time 3/2 \violinI }
    \new Staff { \set Staff.instrumentName = "Violin 2" \clef treble \key g \minor \time 3/2 \violinII }
    \new Staff { \set Staff.instrumentName = "Viola" \clef alto \key g \minor \time 3/2 \viola }
    \new Staff { \set Staff.instrumentName = "Voice (Dido)" \clef treble \key g \minor \time 3/2
                 \new Voice = "dido" { \dido } }
    \new Staff { \set Staff.instrumentName = "Cello" \clef bass \key g \minor \time 3/2 \cello }
    \new Lyrics \lyricsto "dido" \words
    { }  % an empty music expression (keeps simple readers from running past the lyric line)
  >>
}
