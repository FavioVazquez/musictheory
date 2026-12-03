# noto-music-accidentals.woff2

The five accidental signs ♭ ♮ ♯ 𝄪 𝄫 (U+266D-266F, U+1D12A-1D12B) from Noto Music, for course text and the guide's note
names (course review M-R5, director 2026-11-29: 𝄪 and 𝄫 drew as empty boxes in the page fonts, which are Latin subsets).

- Source: @fontsource/noto-music 5.3.0 (published 2026-07-19), from the company npm mirror;
  tarball sha256 cf49eff45964e7f3fa8d26c28fde18f50137d5b7b3964e43b5520c6a5f06f888;
  files/noto-music-music-400-normal.woff2 sha256 20881b15b870b8005986da42bf273b33da61df848d5e26e670556adfd0e3bc22.
- Font: Noto Music, Copyright 2022 The Noto Project Authors (https://github.com/notofonts/music),
  SIL Open Font License 1.1 (OFL-noto-music.txt beside this file).
- Subset: fontTools 4.55.0 `fontTools.subset --unicodes=U+266D-266F,U+1D12A-1D12B --flavor=woff2 --layout-features='*'`;
  result 2,868 bytes, sha256 8c926ee2887950279b1c270e53824dd205f3ec108784de62c6b71efb67e1064b, cmap exactly those five.
- Used as the family "MT Accidentals" with that unicode-range, first in the token font stacks, so the text's own fonts
  draw everything else.
