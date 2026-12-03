# Spec: the Meanwhile picture band for portrait-shaped images (2026-11-30)

Design lane, for course; the director asked tonight. The problem, from course's audit: the band crops title pages and
loses the title.

**The CSS to copy:** `design/critique/meanwhile-crop.css` (8 lines, appended to `course.css`).

## What I measured (pub-4a47631, every chapter's and lesson's `data.js`, `out/_audit/theme-spec/mw.tsv`)

- **168 Meanwhile cards carry a picture (165 distinct files).** r = natural height / width.
- **Portrait-shaped (r > 1.05): 93 cards, 91 files**, not 60. Course may have counted another way; the rule below doesn't depend on the count.
  - 56 cards (55 files) at 1.05 < r < 1.45: almost all painted or photographed portraits and paintings, plus a few title pages and posters.
  - 37 cards (36 files) at r ≥ 1.45: almost all title pages, engraved pages and tall objects (a metronome, a clock, an engine house), plus a few full-length portraits.
- **The band:** 228 × 76 px on desktop (`4.75rem`, 3:1; it grows with the type above 1920), a 96 px column on phones.
  - Cropped to the centre, a portrait at r = 1.3 shows 26 % of its height and a title page at r = 1.6 shows 21 %. That is where the titles and the faces go.

I looked at all 91 files in both treatments (contact sheet `out/_audit/theme-spec/fx/all-a.png` and `all-b.png`; the exceptions in `ovr.png`).

## The rule

| Class | Criterion (from the file's own width and height) | Treatment |
|---|---|---|
| (none) | r ≤ 1.05 | unchanged: `object-fit: cover`, centred |
| `mw-tall` | 1.05 < r < 1.45 | `object-fit: cover`, held **30 % from the top** (`object-position: 50% var(--mw-y, 30%)`). Faces and title lines sit in the upper third; by eye, the 55 read right at 30 % except 8 of the exceptions below (4 moved, 4 shown whole) |
| `mw-page` | r ≥ 1.45 | **the whole picture, letterboxed**: `object-fit: contain` on a mat (the ink at 7 % over `--color-paper-2`), 6 px top and bottom (8 / 6 px on phones), with a hairline and a soft drop shadow round the picture itself. The page reads as an object on the table, whole, title included |

```css
.mw-card .img.mw-tall img { object-position: 50% var(--mw-y, 30%); }
.mw-card .img.mw-page { padding: 6px 0; background: color-mix(in oklab, var(--color-ink) 7%, var(--color-paper-2)); }
.mw-card .img.mw-page img { object-fit: contain; object-position: 50% 50%;
  filter: saturate(0.85) drop-shadow(0 0 0.5px rgb(0 0 0 / 0.45)) drop-shadow(0 1px 2px rgb(0 0 0 / 0.22)); }
@media (max-width: 760px) { .mw-card .img.mw-page { padding: 8px 6px; } }
```

- The band keeps its height at every width.
- The year plate (`.mw-yr`) and the cards with no picture don't change.
- In dark the mat mixes the light ink in, so it sits a little lighter than the card. I haven't checked this in a browser; my gate does.

**Build (course):**
- `course.build` reads each Meanwhile picture's width and height and writes `fit` into its data.js entry:
  - `"page"` when r ≥ 1.45;
  - `"tall"` when 1.05 < r < 1.45;
  - nothing otherwise.
- A content entry may set its own `fit` (`"page"`, `"tall"` or `"cover"`) and `y` (a percentage). These win over the computed value.
- `course.js`, where the card's picture band is built:

```js
h('div', { class: 'img' + (m.fit && m.fit !== 'cover' ? ' mw-' + m.fit : ''), style: m.y ? `--mw-y:${m.y}` : null }, h('img', { src: m.img, alt: m.alt || m.title, loading: 'lazy' }))
```

**The 10 exceptions** (set in content; each checked by eye in `ovr.png`):

| Chapter | Entry id | r | Set | Why |
|---|---|---|---|---|
| dance-and-the-violin | `mw-meninas` | 1.16 | `y: "72%"` | the figures are in the lower half; at 30 % the band showed the ceiling |
| dance-and-the-violin | `mw-lute` | 1.15 | `y: "50%"` | the woman and the lute sit at mid height |
| dance-and-the-violin | `mw-loveletter` | 1.16 | `y: "55%"` | the two women are seen through a doorway, below the middle |
| new-music-1600 | `kepler-1609` | 1.34 | `y: "18%"` | the face sits high; 30 % showed the ruff and chest |
| classical-style | `volta` | 1.33 | `fit: "page"` | an object (the battery's column): whole |
| how-to-listen | `gramophone` | 1.33 | `fit: "page"` | an object: at 30 % only the horn showed |
| late-baroque | `fahrenheit` | 1.33 | `fit: "page"` | an object in a case: whole |
| blues-and-jazz-age | `klee-1922` | 1.36 | `fit: "page"` | a painting composed to its edges: whole |
| spanish-tinge | `brejeiro` | 1.45 | `fit: "tall"` | a head-and-shoulders photograph (Nazareth): the face, not a small whole print |
| opera-orchestra-nations | `vltava` | 1.45 | `fit: "tall"` | the same (Smetana) |

The ES `data.js` files carry the same entry ids (checked for `mw-meninas`, `kepler-1609`, `vltava` and `brejeiro`).

## QA list (my gate)

1. **Classes:** every card's class matches the rule computed from the file, with the 10 exceptions. I recompute it from the images, so I don't trust the data.
2. **Every one of the 93 cards** at 1440 and 390, light and dark, EN and ES, cropped from the real pages:
   - titles whole on `mw-page`;
   - faces and figures in the band on `mw-tall`;
   - no picture distorted;
   - the drop shadow is not clipped by the band.
3. **The other 75 cards and the year plates:** pixel-identical to 4a47631. The band height is unchanged at 1920, 1440, 1024, 768, 390 and 320. The Meanwhile strip's length (the 1,800 px rule) is unchanged.
4. **Clamped text, hover lift and the focus ring:** unchanged.
