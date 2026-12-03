% Prelude a l'apres-midi d'un faune: the solo flute's bars 1-4. Debussy (Claude Debussy, 1862-1918).
% Read from the first edition of the full score: Paris, Eugene Fromont, Editeur, boulevard Malesherbes, 40, rue d'Anjou,
% [1895], plate "E. 1091 F." (music page 1). Scan: Bibliotheque nationale de France via Gallica (bpt6k8804185), as
% IMSLP #1036699 (PMLP06017-CD87fe_bpt6k8804185.pdf, 6,712,655 bytes, sha1 f02a4a2929a89befccb1fcc72cd89b8d5514e28e).
% PDF sha256 db66d4de15492c389b53f3b2f39f5b76754c46b84bbba495f70e0293a3426682.
%
% Typeset by the studio lane, 2026-11-27, for the course (ch 10): the first flute's line only, "1o SOLO", from the
% score's top staff ("3 FLUTES"), read note by note from the scan (the page is a 1024 x 1262 px JPEG: the staff lines are
% about 4.6 px apart, so each notehead's place was measured against the lines; READINGS.md beside this file records
% each bar). Notes, rhythms, ties, accidentals, the slurs, "p doux et expressif" and the hairpins are as printed.
% The tempo is the studio's choice for "Tres modere" in 9/8: quarter = 60 (eighth = 120), not a mark of the print.
%
% Readings to check against the scan (see READINGS.md):
%  - bars 1 and 2: the opening C sharp is held by two ties, a dotted quarter tied to an eighth tied to a sixteenth (the
%    same at rehearsal 1, page 3);
%  - bars 1 and 2: the last sixteenth is B sharp (a sharp before a note on the B line, after a B on the same line),
%    rising to the next bar's C sharp; the same at rehearsal 1, page 3;
%  - bar 2 has no tuplet "3" over its triplet (bar 1 has it); read as the same triplet.

\version "2.24.0"

\header {
  title = "Prelude a l'apres-midi d'un faune"
  subtitle = "Flute solo, bars 1-4"
  composer = "Claude Debussy"
  source = "Paris: E. Fromont, [1895], plate E. 1091 F. (BnF, Gallica bpt6k8804185)"
}

flute = {
  \clef treble \key e \major \time 9/8
  \tempo "Tres modere" 4 = 60
  % bar 1
  cis''4.~\p_\markup { \italic "doux et expressif" }( cis''8~[ cis''16 b'] \tuplet 3/2 { ais'16 a' gis' } g'8.[ a'16 b' bis']) |
  % bar 2
  cis''4.~( cis''8~[ cis''16 b'] \tuplet 3/2 { ais'16 a' gis' } g'8.[ a'16 b' bis']) |
  % bar 3
  cis''8(\<[ dis'' gis''] e''4 gis'8 b'4.~\! |
  % bar 4
  b'8\>[ b' cis''] ais'4)\! r8 r4 r8 |
}

\score {
  \new Staff \with { instrumentName = "Flute" } \flute
  \layout { }
  \midi { }
}
