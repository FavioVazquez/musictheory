# Type rule: optical size follows the drawn size (SY2, 2026-11-25)

**The fault.** On the studio showcase at 390, "How we make sure the machine isn't cheating" reads "I low we makc surc thc
machinc", and "Every piece, engraved and playable" reads "Evcry piccc, cngravcd". On the hero at 1440, the running titles
read "Slring Quarlel in G major. K. 387" (with the comma lost) and "A Favorite Glee" with a broken A. The same fault shows
on two surfaces with two faces, so it lives in the type system, not in one lane's CSS.

**The cause** (computed style, read in the browser): each surface pins its display face's optical-size axis to the
face's maximum, whatever size it is drawn at.

| Surface | Face | Drawn size | `font-variation-settings` |
|---|---|---|---|
| Studio showcase `h2.title` | Fraunces 600 | 30.4 px at 390; 46.4 px at 1440 | `"opsz" 144` |
| Hero running title `div.run-title` (1778, 1791) | Bodoni Moda 720 | 47.7 px at 1440 (not shown at 390) | `"opsz" 96` |

The high-opsz cuts are drawn for poster sizes: their hairlines (the crossbars of e, H and t, the comma's tail, the left
stroke of A) fall under one device pixel at these sizes and vanish.

**The rule** (now in `design/tokens.css` and `tokens.json` as `--opsz-cap-small: 24`), for every face with an `opsz`
axis (Fraunces, Bodoni Moda, Newsreader):
1. **By default nothing pins `opsz`.** Use `font-optical-sizing: auto`, so the optical size follows the font size.
2. **A high-contrast display face (Bodoni Moda, Fraunces) drawn under 48 CSS px pins `opsz` at no more than
   `var(--opsz-cap-small)`** (24), at every width.
3. **A pinned `opsz` above the drawn size is allowed only at 48 CSS px and up**, where its hairlines stay above a
   device pixel.

In CSS, for a heading whose size can fall under 48 px:

```css
h2.title { font-variation-settings: "opsz" 24; }                       /* studio: was "opsz" 144 */
.run-title { font-variation-settings: "opsz" 24; }                     /* hero: was "opsz" 96 */
@media (min-width: 1100px) { .poster-title { font-variation-settings: "opsz" 96; } }   /* only where the size is >= 48 px */
```

(`font-variation-settings` does not take `var()` in every engine, so the value is written out and the token records it.)

**Proof** (`design/critique/proof-type-opsz/`, the affected headings captured from my archive builds, studio 8ba2a53
and hero 0b9e3c6, as built and with the rule injected):

| Heading | As built | With "opsz" 24 |
|---|---|---|
| Studio "How we make sure…", 390 | "I low we makc surc thc machinc" | every crossbar drawn; reads right |
| Studio "Every piece, engraved…", 390 | "Evcry piccc, cngravcd" | reads right |
| Hero "String Quartet in G major, K. 387", 1440 | "Slring Quarlel", comma lost | the t bars and the comma are drawn |
| Hero "A Favorite Glee", 1440 | the A's left stroke nearly gone | the A is whole |

Letting the optical size follow the font size with `font-optical-sizing: auto` (opsz 30 at 390) fixed the Fraunces
heading too. For Bodoni Moda at 47.7 px it changed nothing visible: auto lands near the display cut, so the cap is
needed. At "opsz" 14 both faces are solid as well, with a little more weight than at 24.

**What each lane changes:**
- **studio:** the showcase `h2.title`, and any other Fraunces display heading, to `"opsz" 24` under 48 px.
- **hero:** the era running titles (`.run-title`, Bodoni Moda) to `"opsz" 24`. Check the other era display faces that
  have an `opsz` axis.

Each lane's next gate captures these headings at 390 and 1440.
