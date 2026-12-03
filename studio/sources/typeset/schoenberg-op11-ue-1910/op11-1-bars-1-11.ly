% Drei Klavierstucke, Op. 11, No. 1: bars 1-11. Schoenberg (Arnold Schoenberg, 1874-1951).
% Read from the first edition: Universal-Edition, "Copyright 1910 by Universal-Edition", plate
% "U.E. 2991." (page 3). Scan: IMSLP #919260 (PMLP02939-Schoenberg-Op11-3-Pieces-FE.pdf, 1,502,849 bytes, 14 pages,
% 600 dpi bilevel; sha1 9fe152bb2bf7292a22c6e5770c2316c7dc2f5eb1).
% PDF sha256 b74636dc01a966b840396244188f02aa91946e875891bc5df3a506f882c6d564.
%
% Typeset by the studio lane, 2026-11-27, for the course (ch 10), read bar by bar from page 3 at 600 dpi (READINGS.md
% beside this file records each bar). Notes, rhythms, ties, the two voices of each hand, the slurs, dynamics and
% hairpins are as printed; the print gives every note its accidental (naturals included), as Schoenberg writes them,
% which LilyPond prints only where the pitch needs one.
% Tempo: "Massige [quarter]" (moderate quarters) has no number in the print: quarter = 66 here is the studio's choice;
% "langsamer" (bar 9) is played at quarter = 52, also the studio's choice; the "rit." of bar 8 is marked, not timed.
% No harmonics and no silently held keys fall in bars 1-11: "Die Tasten tonlos niederdrucken!" (Flag.) begins at bar
% 14, and "mit Dampfung bis [ped] (3. Pedal)" at bar 12, after this excerpt.
%
% Readings to check against the scan (see READINGS.md):
%  - bar 2: the right hand's lower half note is B natural 3, hanging under the middle-C ledger line (not C4);
%  - bar 5: the right hand's lower voice has no rest for its second quarter (B3 eighth, then an eighth rest under the
%    upper voice's E4); read as an unwritten rest (a spacer here);
%  - bars 4-5: the left hand's eighths are beamed across the barline (D3 F#3 | A3 A#3), as printed;
%  - bar 11: the left hand's chord is G2 B2 F#3 (a sharp on F, a natural on B, nothing on G); the right hand's A3 has a
%    short stroke under it (read as a tenuto).

\version "2.24.0"

\header {
  title = "Drei Klavierstucke"
  subtitle = "Op. 11, No. 1, bars 1-11"
  composer = "Arnold Schoenberg"
  source = "Universal-Edition, 1910, plate U.E. 2991"
}

global = { \time 3/4 }

upper = {
  \tempo "Massige" 4 = 66
  % 1
  r4 b'4\p\>( gis'4 |
  % 2
  g'4. a'8 f'4)\! |
  % 3
  f'2( e'4) |
  % 4
  r4 e'4\<( g'4~\! |
  % 5
  g'8)\> r8\! r8 e'4.\<( |
  % 6
  g'4.)\!\> r8\! r4 |
  % 7
  r4 e'4.\<( g'8~\!\> |
  % 8
  g'4)\!^\markup { \italic "rit." } r4 r4 |
  % 9
  \tempo "langsamer" 4 = 52
  r4 fis'4\p\<( d'4\! |
  % 10
  c'4.\< gis'8\> a4)\! |
  % 11
  a2--\<( bes4)\> |
}

lower = {
  % 1
  s2. |
  % 2
  r4 b2 |
  % 3
  r4 des'2 |
  % 4
  r4 c'8[( bes] b4~ |
  % 5
  b8) s4 r8 c'8[( bes] |
  % 6
  b4.) s4. |
  % 7
  r8 c'4( bes4. |
  % 8
  b4) s2 |
  % 9
  s2. |
  % 10
  s2. |
  % 11
  s2.\! |
}

lhUpper = {
  % 1
  R2. |
  % 2
  r4 <ges, f>2 |
  % 3
  r4 <bes, a>2 |
  % 4
  r4 r4 d8[(\< fis |
  % 5
  a8 ais] b8)\! r8 r4 |
  % 6
  r8 d8[(\< fis a\! ais\> b])\! |
  % 7
  r4 des4( c4~ |
  % 8
  c8) d8[(\< fis a\! ais\> b])\! |
  % 9
  R2. |
  % 10
  r4 <ges, e as>2 |
  % 11
  r4 <g, b fis>2 |
}

lhLower = {
  % 1
  s2. |
  % 2
  s2. |
  % 3
  s2. |
  % 4
  s2 gis,4~ |
  % 5
  gis,4. s4. |
  % 6
  s8 gis,4.~ gis,4 |
  % 7
  s2. |
  % 8
  r8 gis,4.~ gis,4 |
  % 9
  s2. |
  % 10
  s2. |
  % 11
  s2. |
}

\score {
  \new PianoStaff \with { instrumentName = "Piano" } <<
    \new Staff = "rh" { \clef treble \global << { \upper } \\ { \lower } >> }
    \new Staff = "lh" { \clef bass \global << { \lhUpper } \\ { \lhLower } >> }
  >>
  \layout { }
  \midi { }
}
