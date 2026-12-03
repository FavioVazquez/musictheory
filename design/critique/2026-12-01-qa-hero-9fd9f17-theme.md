# QA: home 9fd9f17, the theme switch and the page's dark theme (option A), EN and ES (2026-12-01)

Design lane. The build is hero's `claude/hero-theme` 9fd9f17, seven commits on a703304: the switch, dark, favicon, note, static scores on paper, the note in final wording, the night bar. It is checked against the theme spec (`2026-11-30-spec-theme-switch.md` at 48dddd7) and the favicon spec.

| Build | Manifest | Files |
|---|---|---|
| 9fd9f17 (frozen `preview-9fd9f17-files/dist`) | `764ae16b65886fdd…`, git clean | 236 + manifest |

- My snapshot `out/_b_hero_9fd9f17/dist` re-hashed against the manifest: 0 bad, 0 missing, 0 extra.
- The run asserted that port 9853 served it and port 9854 served a703304.
- Probe: `out/_audit/theme-hero-9fd9f17/gate.mjs`; checker: `check.py`. Run 23:53–23:59 UTC in a 3-core scope.

## How it was checked

- **24 runs:** EN and ES; the GL tier and the static tier (reduced motion); 1440, 390 and 320; light and dark.
- **The preset rule:** each run is a fresh browser context. The theme is written once, before the first load. **The OS colour scheme is set to the opposite**, so the stored choice has to win.
- **Each run records:**
  - the theme at the moment `<body>` first appears (no flash);
  - `data-theme`, `data-mode` and `color-scheme`;
  - how many switches the page has, its box, `aria-pressed`, `aria-label`, `title` and the `aria-describedby` note;
  - that the switch is the bar's last control and nothing runs off the screen;
  - the bar's ground and inks at the top and mid-page;
  - the static scores' paper.
- **The press:** at 1440 and 390, light runs press the switch on the first screen, then check the theme, the storage and the bar, then reload.
- **Captures** at the top and at four scroll stops.
- **Light, reduced motion, full page:** an exact pixel compare against a703304.
- **Favicon:** the three files' sha256 against the spec's table, and the three links on `/` and `/es/`.

## Results

**Passes in all 24 runs except the one item below:**
- **No flash:** the stored theme is set before `<body>` with the OS on the other scheme. `data-mode` and `color-scheme` agree with it.
- **The switch:** one per page, 44 × 44, the bar's last control.
  - 1440: x 1350–1394, y 26. 390: x 328–372. 320: x 258–302.
  - Nothing past the screen at 320.
- **Labels:** `aria-label` "Dark theme" / "Tema oscuro". The title and the visually hidden note are word for word as the spec says: "Dark theme (the scores keep their paper)" and "The scores keep their paper in both themes.", and the ES lines. `aria-pressed` is true exactly in dark.
- **The night bar in dark:** `#15100E` with inks `#F3EADD` (switch included), at the top and mid-page in the GL tier, and at the top in the static tier.
- **The press:** goes to dark, `aria-pressed` true, stored, and the bar turns night at once. A reload keeps dark with no flash.
- **Static scores in dark:** on `#efe6d2`, readable.
- **Page errors:** none.
- **Favicon:** the three shas match the table; the three links are on `/` (`./`) and `/es/` (`../`).

**By eye** (`out/_audit/theme-hero-9fd9f17/sheet-1440.png`, `sheet-390.png`):
- **The dark first screen** reads as dark-mode-with-a-film: the night bar across the top, over the paper opening. A press visibly answers where it is pressed.
- **Further down in dark:**
  - the plates (1611, Solace's green, After 1909's night) keep their colours;
  - the pieces list and footer are night;
  - the static scores sit as paper sheets on the night ground.
- **At 320, EN and ES:** the bar holds Menu, the language code, the sound control and the switch.

**Light is unchanged apart from the bar:**
- **EN 1440:** differs only in the bar's rows (29–65, x 990–1389), the controls moved 52 px left for the switch. The same rows repeat at 8221–8257: the bar again, in the full-page capture.
- **ES 1440 and EN 390:** one more band each, a static score block (rows 3049–3265 ES 1440; 2404–2524 EN 390).
  - Anti-aliasing only: at most 30–45 levels of 255.
  - Identical by eye side by side (`z-es1440.png`, `z-en390.png`).
  - Most likely the score's ink is now set explicitly (`#211a14`) in light too.

### Minor (does not block)

**The static tier's bar turns navy mid-page in dark.**
- At the top it is `#15100E`. From the first scroll stop, and after a press, it is `rgb(12, 16, 26)`, a blue-black. Seen in all 8 static-tier runs that scroll or press (EN and ES, 1440 and 390, dark and light-then-pressed); the 320 runs neither scroll nor press.
- Ink on it is still `#F3EADD`, about 16:1, so it reads fine. But it is a second night beside the page's own.
- The `!important` night rule loses to a static-tier rule for the bar's ground (the After 1909 navy?).
- Fix: the night bar rule wins in the static tier too.

### Nit

The light static score blocks repaint with slightly different anti-aliasing (above). Invisible; noted so the next compare isn't surprised.

## Not covered

- **The GL tier on a real GPU:** my runs use SwiftShader.
- **Safari and Firefox.**
- **Persistence across systems:** no course or studio build with the kit exists yet. Here, persistence is covered within the home (press, store, reload).
- **Contrast:** not measured element by element. The night tokens' ratios are in the spec, and bar ink on both bar grounds is ≥ 15.8:1.
- **The sound pill:** checked only by eye.
- **A blind hunt.**

## Verdict

**9fd9f17: option A clears in EN and ES. Ship A, not B.**
- The switch is where the spec puts it, named and stateful as the spec says, and set before paint.
- The night bar makes a press read as working on the first screen, where the line keeps its paper.
- Light is today's page apart from the bar.
- One minor for the next hero commit: the static tier's dark bar stays `#15100E` when scrolled.
- Owner, week 1: night palettes for the line.
