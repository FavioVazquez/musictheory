% La paloma. Cancion habanera. Yradier (Sebastian de Iradier, 1809-1865).
% Engraved from the Lisbon edition by Sassetti, [187-]: "Coleccion de canciones andaluzas, habaneras y madrilenas
% con acompanamiento de piano", no. 14; plate "S. e C.a 747"; Biblioteca Nacional de Portugal, mp-519-10-a,
% https://purl.pt/40845 (Public Domain Mark 1.0, Europeana record 10501/bib_rnod_324766). This is not the Madrid
% first edition. PDF sha256 7b7c71ba8fc98d5138e0b880c7fc879aeba29ef0ab44e2c51ae177b84423625b.
%
% Typeset by the studio lane, 2026-11-26, read bar by bar from the scan at 600 dpi (pages 3-6; words of verses 2-4
% on page 7 are not set). Notes, rhythms, accidentals and the left hand's chord voicings are as printed, which vary
% from bar to bar (the C chord is C4-E4 in bars 1-3, 10 and 13-15, E3-C4 elsewhere; G7 is B3-D4 in the intro, B3-D4-F4
% in bars 11-12, D3-F3-B3 under the voice). Not encoded: the segno (pickup) and D.S. after bar 78 for verses 2-4
% (played once through), the "rall." (bars 51, 53, 59), "col canto" (51, 59), "stentate" (77), "a Tempo." (62),
% "pp assai e stacc." (62), "ff" (78), accents and staccato as timing; they are marked here as LilyPond reads them.
% The metronome mark (quarter = 72) is the studio's choice for "Ayre de tango. Allegro." in 2/4, not the print's.
%
% Readings to check against the scan (see READINGS.md beside this file):
%  - pickup: the right hand's chord has two flag strokes; read as one eighth (the left hand has an eighth rest);
%  - bar 3: the grace note is B5 (an acciaccatura with a slur to the next chord);
%  - bar 9: the run is 32nd, 32nd, 16th (three beams, then two), filling the bar with the eighth and quarter rests;
%  - bar 9: the left hand's chord is E3-C4, as in bars 21-22 (bars 1-3 have C4-E4);
%  - bar 39: the right hand's half chord is C4-E4, tied from bar 38;
%  - bars 52 and 60: the right hand's last chord <f' d''> has no natural in the print, after <fis' ais'> earlier in the
%    bar; read as F natural (the harmony is G7; the voice sings E5-D5 over it). The engraving here shows the natural the
%    print leaves out. Bars 53 and 61 also show courtesy naturals on A that the print does not have. Both kept as an
%    editorial reading (course ruling, 2026-11-26): the print shows no natural; F natural follows the G7 harmony;
%  - bar 78: the right hand's fermata chord is C5-E5-G5-C6; the left hand's C3-E3-G3-C4 (the library stamp covers
%    the lower stem).

\version "2.24.0"

\header {
  title = "La paloma"
  subtitle = "Cancion habanera"
  composer = "Yradier"
  source = "Lisboa: Sassetti & C.a, [187-], plate S. e C.a 747 (BNP mp-519-10-a)"
}

global = { \key c \major \time 2/4 }

voice = {
  \global \clef treble
  \tempo "Ayre de tango. Allegro." 4 = 72
  \partial 8 r8 |
  R2*12 |
  % bar 13: verse
  g'8 g'4.->( | \tuplet 3/2 { g'8) e' f' } g'8 a' | \tuplet 3/2 { b'8 c'' g' } \acciaccatura b'8 a'8. g'16 | f'2 | R2 |
  d''8 d''4.->( | \tuplet 3/2 { d''8) e'' c'' } \tuplet 3/2 { d''8 d'' c'' } | b'8 a' g' f' | \grace { g'32( f' } e'2) | R2 |
  % bar 23
  g'8 g'4.->( | \tuplet 3/2 { g'8) e' f' } g'8 a' | \tuplet 3/2 { b'8 c'' g' } \acciaccatura b'8 a'8. g'16 | f'2 | R2 |
  d''8 d''4.( | \tuplet 3/2 { d''8) e'' c'' } d''8 c'' | b'8 a' g' f' | \grace { g'32( f' } e'4) r4 |
  % bar 32: refrain A
  \tuplet 3/2 { c''8 c'' c'' } c''8 b' | d''8 c'' b'8. a'16 | b'16( a') g'4.~ | g'2 |
  \tuplet 3/2 { b'8 b' b' } b'8 a' | \tuplet 3/2 { a'8 g' g' } g'8 a' | g'16( f') e'4.~ | e'2 |
  % bar 40
  \tuplet 3/2 { c''8 c'' c'' } c''8 b' | \tuplet 3/2 { d''8 c'' c'' } b'8. a'16 | b'16( a') g'4.~ | g'2 |
  \tuplet 3/2 { b'8 b' b' } b'8 a' | \tuplet 3/2 { a'8 g' g' } g'8 a' | g'16( f') e'4.~ |
  % bar 47: refrain B
  \bar "||"
  \tuplet 3/2 { e'8 g' g' } \tuplet 3/2 { g'8 a' fis' } | g'2 | \tuplet 3/2 { r8 g' g' } \tuplet 3/2 { g'8 g' a' } | b'4 d''4 |
  f''4\fermata~ f''16 e'' d'' c'' | \tuplet 3/2 { b'8 ais' b' } e''8. d''16 | \tuplet 3/2 { d'8 e' f' } a'8.\fermata g'16 | \grace { g'32( f' } e'2) |
  % bar 55
  \tuplet 3/2 { r8 g' g' } \tuplet 3/2 { g'8 a' fis' } | g'2 | \tuplet 3/2 { r8 g' g' } \tuplet 3/2 { g'8 g' a' } | b'4 d''4 |
  f''4\fermata~ f''16 e'' d'' c'' | \tuplet 3/2 { b'8 ais' b' } e''8. d''16 | \tuplet 3/2 { d'8 e' f' } a'8.\fermata g'16 |
  % bar 62: coda, a Tempo
  \tempo "a Tempo."
  e'8 r16 g16 c'8 g8 | c'8. g16 c'8 g8 | b8. g16 b8 g8 | b16 b b g b8 g8 |
  c'8. g16 c'8 g8 | c'16 c' c' g c'8 g8 | b8. g16 b8 g8 | \tuplet 3/2 { b8 b g } b8 g8 |
  c'8. g16 c'8 g8 | c'16 c' c' g c'8 g8 | b8. g16 b8 g8 | \tuplet 3/2 { b8 b b } b8 g8 |
  c'8. g16 c'8 g8 | \tuplet 3/2 { c'8 c' g } c'8 g8 | b8. g16 b8 g8 | b16 b b g b8 g8 |
  c'4 r8\fermata r8 \bar "|."
}

verse = \lyricmode {
  Cuan -- do _ sa -- lí de la~Ha -- ba -- na (val -- ga -- me Dios!)
  Na -- die _ me ha vis -- to sa -- lir, si no fui yo
  Y~u -- na _ lin -- da Gua -- chi -- nan -- ga, a -- llá voy yo
  Que se _ vi -- no tras de mi, que si se -- ñor.
  Si~a tu ven -- ta -- na lle -- ga~u -- na Pa -- lo _ ma
  Tra -- ta -- la con ca -- ri -- ño, que~es mi per -- so _ na
  Cuen -- ta -- la tus a -- mo -- res bien de mi vi _ da
  Co -- ro -- na -- la de flo -- res, que~es co -- sa mi _ a
  Ay! chi -- ni -- ta que si, ay! que da -- me~el tu~a -- mor ay!
  ay! ven -- te con -- mi -- go, chi -- ni -- ta, a don -- de vi -- vo yo
  ay! chi -- ni -- ta que si, ay! que da -- me~el tu~a -- mor ay!
  ay! ven -- te con -- mi -- go, chi -- ni -- ta, a don -- de vi -- vo
  yo no te~en -- se -- ñau no te~en -- se -- ñau el cua -- dri -- la -- te -- ro tan de -- can --
  tau que los Aus -- tri -- a -- cos han re -- ga -- lau al a -- mo mi -- o muy di -- bu --
  jau y~el pa -- pe -- li -- ti -- co cer -- ti -- fi -- cau de que la guer -- ra a ter -- mi --
  nau con tres o -- ble -- as me lo~han pe -- gau me lo~han pe -- gau y re -- pe -- gau pe -- gau.
}

rh = {
  \global \clef treble
  \partial 8 <e'' g''>8 |
  <e'' g''>2~ | \tuplet 3/2 { <e'' g''>8 <c'' e''> <d'' f''> } <e'' g''>8 <f'' a''> |
  \tuplet 3/2 { <g'' b''>8 <a'' c'''> <e'' g''> } \acciaccatura b''8 <f'' a''>8 <e'' g''> | <d'' f''>2~ |
  <d'' f''>4 r8 <g' g''>8 | <d'' b'' d'''>2~ |
  \tuplet 3/2 { <d'' b'' d'''>8 <e'' c''' e'''> <c'' a'' c'''> } <d'' b'' d'''>8 <c'' a'' c'''> |
  <b' g'' b''>8 <a' f'' a''> <g' e'' g''> <f' d'' f''> | <g' g''>32 <f' f''> <e' e''>16 r8 r4 | R2*3 |
  % bar 13
  g'8 g'4.->( | \tuplet 3/2 { g'8) <c' e'> <d' f'> } <e' g'>8 <f' a'> |
  \tuplet 3/2 { <g' b'>8 <a' c''> <e' g'> } \acciaccatura b'8 <f' a'>8. <e' g'>16 | <d' f'>2 | R2 |
  <b' d''>8 <b' d''>4.->( | \tuplet 3/2 { <b' d''>8) <c'' e''> <a' c''> } <b' d''>8. <a' c''>16 |
  <g' b'>8 <f' a'> <e' g'> <d' f'> | \grace { <e' g'>32( <d' f'> } <c' e'>2) | R2 |
  % bar 23
  <e' g'>8 <e' g'>4.->( | \tuplet 3/2 { <e' g'>8) <c' e'> <d' f'> } <e' g'>8 <f' a'> |
  \tuplet 3/2 { <g' b'>8 <a' c''> <e' g'> } \acciaccatura b'8 <f' a'>8. <e' g'>16 | <d' f'>2 | R2 |
  <b' d''>8 <b' d''>4.( | \tuplet 3/2 { <b' d''>8) <c'' e''> <a' c''> } <b' d''>8 <a' c''> |
  <g' b'>8 <f' a'> <e' g'> <d' f'> | \grace { <e' g'>32( <d' f'> } <c' e'>4) r4 |
  % bar 32
  \tuplet 3/2 { c''8 c'' c'' } c''8 b' | d''8 c'' b'8. a'16 | b'16 a' g'4.~ | g'2 |
  \tuplet 3/2 { <g' b'>8 <g' b'> <g' b'> } <g' b'>8 <f' a'> | \tuplet 3/2 { <f' a'>8 <e' g'> <e' g'> } <e' g'>8 <f' a'> |
  <e' g'>16 <d' f'> <c' e'>4.~ | <c' e'>2 |
  % bar 40
  \tuplet 3/2 { c''8 c'' c'' } c''8 b' | \tuplet 3/2 { d''8 c'' c'' } b'8. a'16 | b'16 a' g'4.~ | g'2 |
  \tuplet 3/2 { <g' b'>8 <g' b'> <g' b'> } <g' b'>8 <f' a'> | \tuplet 3/2 { <f' a'>8 <e' g'> <e' g'> } <g' e''>8 <a' f''> |
  <g' e''>16 <f' d''> <e' c''>4. |
  % bar 47
  \bar "||"
  \tuplet 3/2 { r8 <e' g'> <e' g'> } \tuplet 3/2 { <e' g'>8 <f' a'> <dis' fis'> } | <e' g'>2 |
  \tuplet 3/2 { r8 <e' g'> <e' g'> } \tuplet 3/2 { <e' g'>8 <e' g'> <f' a'> } | <g' b'>4 <g' b' d''>4 |
  <g' b' d'' f''>4\fermata <d'' f''>16 <c'' e''> <b' d''> <a' c''> |
  \tuplet 3/2 { <g' b'>8 <fis' ais'> <g' b'> } <g' e''>8. <f' d''>16 |
  \tuplet 3/2 { <b d'>8 <c' e'> <d' f'> } <f' a'>8.\fermata <e' g'>16 | \grace { <e' g'>32( <d' f'> } <c' e'>2) |
  % bar 55
  \tuplet 3/2 { r8 <e' g'> <e' g'> } \tuplet 3/2 { <e' g'>8 <f' a'> <dis' fis'> } | <e' g'>2 |
  \tuplet 3/2 { r8 <e' g'> <e' g'> } \tuplet 3/2 { <e' g'>8 <e' g'> <f' a'> } | <d' g' b'>4 <g' b' d''>4 |
  <d'' f''>4\fermata <d'' f''>16 <c'' e''> <b' d''> <a' c''> |
  \tuplet 3/2 { <g' b'>8 <fis' ais'> <g' b'> } <g' e''>8. <f' d''>16 |
  \tuplet 3/2 { <b d'>8 <c' e'> <d' f'> } <f' a'>8.\fermata <e' g'>16 |
  % bar 62: coda
  <c' e' g'>8.\pp g16 <c' e' g'>8 g8 | <c' e' g'>8. g16 <c' e' g'>8 g8 |
  <b f' g'>8. g16 <b f' g'>8 g8 | <b f' g'>16 <b f' g'> <b f' g'> g <b f' g'>8 g8 |
  <c' e' g'>8. g16 <c' e' g'>8 g8 | <c' e' g'>16 <c' e' g'> <c' e' g'> g <c' e' g'>8 g8 |
  <b f' g'>8. g16 <b f' g'>8 g8 | <b f' g'>16 <b f' g'> <b f' g'> g <b f' g'>8 g8 |
  <c' e' g'>8. g16 <c' e' g'>8 g8 | <c' e' g'>16 <c' e' g'> <c' e' g'> g <c' e' g'>8 g8 |
  <b f' g'>8. g16 <b f' g'>8 g8 | <b f' g'>16 <b f' g'> <b f' g'> g <b f' g'>8 g8 |
  <c' e' g'>8. g16 <c' e' g'>8 g8 | <c' e' g'>8. g16 <c' e' g'>8 g8 |
  <b f' g'>8. g16 <b f' g'>8 g8 | <b f' g'>8. g16 <b f' g'>8 g8 |
  <c' e' g'>8 r8 <c'' e'' g'' c'''>8\fermata\ff r8 \bar "|."
}

lh = {
  \global \clef bass
  \partial 8 r8 |
  % habanera bass: dotted eighth, sixteenth, eighth chord, eighth
  c8. g16 <c' e'>8 g8 | c8. g16 <c' e'>8 g8 | c8. g16 <c' e'>8 g8 |
  g,8. g16 <b d'>8 g8 | g,8. g16 <b d'>8 g8 | g,8. g16 <b d'>8 g8 | g,8. g16 <b d'>8 g8 | g,8. g16 <b d'>8 g8 |
  c8. g16 <e c'>8 g8 | c8. g16 <c' e'>8 g8 | g,8. g16 <b d' f'>8 g8 | g,8. g16 <b d' f'>8 g8 |
  % bar 13
  c8. g16 <c' e'>8 g8 | c8. g16 <c' e'>8 g8 | c8. g16 <c' e'>8 g8 | g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 |
  g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 | c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 |
  % bar 23
  c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 | g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 |
  g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 | c8. g16 <e c'>8 g8 |
  % bar 32
  c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 | g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 |
  g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 | c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 |
  % bar 40
  c8. g16 <e c'>8 g8 | e,8. g16 <e c'>8 g8 | g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 |
  g,8. g16 <d f b>8 g8 | g,8. g16 <d f b>8 g8 | c8. g16 <e c'>8 g8 |
  % bar 47
  \bar "||"
  c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 | g,8. d16 <g b>8 d8 |
  <g b>4\fermata r4 | R2 | g,8. g16 <d f b>8\fermata g8 | c8. g16 <e c'>8 g8 |
  % bar 55
  c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 | c8. g16 <e c'>8 g8 | g,8. g16 <d f b>8 g8 |
  <g b d'>4\fermata r4 | R2 | g,8. g16 <d f b>8\fermata g8 |
  % bar 62: coda, the bass in octaves on C
  <c, c>8. g,16 <c, c>8 g,8 | <c, c>8. g,16 <c, c>8 g,8 | b,8. g,16 b,8 g,8 | b,8. g,16 b,8 g,8 |
  <c, c>8. g,16 <c, c>8 g,8 | <c, c>8. g,16 <c, c>8 g,8 | b,8. g,16 b,8 g,8 | b,8. g,16 b,8 g,8 |
  <c, c>8. g,16 <c, c>8 g,8 | <c, c>8. g,16 <c, c>8 g,8 | b,8. g,16 b,8 g,8 | b,8. g,16 b,8 g,8 |
  <c, c>8. g,16 <c, c>8 g,8 | <c, c>8. g,16 <c, c>8 g,8 | b,8. g,16 b,8 g,8 | b,8. g,16 b,8 g,8 |
  <c, c>8 r8 <c e g c'>8\fermata r8 \bar "|."
}

\score {
  <<
    \new Staff = "voice" { \context Voice = "canto" { \voice } }
    \context Lyrics = "lcanto" \lyricmode { \lyricsto "canto" \verse }
    \new PianoStaff \with { instrumentName = "PIANO." } <<
      \new Staff = "rh" \rh
      \new Staff = "lh" \lh
    >>
  >>
  \layout { }
  \midi { }
}
