# Spec: one theme switch in the top bar of every page (2026-11-30)

Design lane, for course, studio and home-hero; the director asked tonight. The owner's words: "The listen course has a
switch bar but it's kinda hidden in the bottom. I think they should all have one on the top as the studio with the moon
or sun, or something obvious."

**The kit to copy, byte for byte:** `design/critique/theme-switch/`:
- `head.html`;
- `button.en.html` and `button.es.html`;
- `mt-theme.css`;
- `mt-theme.js`.

I tested it on a two-page EN/ES fixture in Chromium (`out/_audit/theme-spec/fx/test.mjs`): 19 of 19 checks pass. The QA list below says what each check covers.

## What I measured first (release preview, 2026-11-30, `out/_audit/theme-spec/bars.json`)

| Pages | Bar | Has a dark theme | Theme control today |
|---|---|---|---|
| Home `/`, `/es/` (home-hero) | `.bar`, fixed, 96 px | **no** (light only) | none |
| Explore `/explore/` (studio, atlas.js) | `.bar`, 96 px, like the home | night sky by design (`color-scheme: dark`), then **paper sections in light only** (timeline, ingredients, about) | none |
| Experiment `/experiment/` (studio, experiment.js) | `.bar`, 96 px, like the home | **night from top to bottom by design** (`--ground` oklch 16% 0.025 255); no paper section | none |
| Course: hubs, 14 chapters, the sky chapter, Reading music hub and 7 lessons, glossary | `.bar`, absolute, 92 px | yes (`data-mode`) | a text button "Light / Dark" in the **footer** |
| Studio: showcase, story, model-samples, compare | `.top`, sticky, 61 px | yes (`data-theme`) | sun/moon `.theme-btn`, 40×40, after the sound control. The showcase has none. Its key is **`studio-theme`**, not `mt-theme` |

So today:
- the home has no dark theme, and Explore's paper sections have none (corrected 23:35 UTC: my first draft called Explore and Experiment light-only; studio pointed out both are night pages by design);
- studio and course keep the choice under two different keys;
- studio's icon shows the current theme, while the director asked for the one the visitor would switch to.

This spec fixes all three.

## The design

**One control, in one place, everywhere.** It is the last control at the right end of the top bar, after the sound
control (after the language link where a page has no sound, as on the glossary). Order across the bar:
`[brand] [centre] … [doors] [EN · ES] [sound] [theme]`.
- It never moves into the Menu sheet; it stays in the bar at every width.
- The sound control and the theme switch read as one pair of round icon controls, 8 px apart.

**The icon shows where a press takes you.**
- In the light theme: a **moon**. In the dark theme: a **sun**.
- 20 px, stroked 1.8, in the bar's own ink (`currentColor`; on course covers that is `--cv-ink`, so it follows the cover under it as the brand does).
- It sits in a 44 × 44 px button with a 36 px hairline ring (the ink at 32 %), so it reads as a control and not as decoration. Hover fills the ring at 9 % and darkens it to 60 %.
- The hit area is the full 44 × 44 at every width.

**Its name stays the same; its state changes.**
- `aria-label` and `title`: EN "Dark theme", ES "Tema oscuro".
- `aria-pressed="true"` in dark, `"false"` in light.
- That is the WAI toggle-button pattern: the name never changes, the pressed state does. Screen readers say "Dark theme, toggle button, pressed / not pressed".

**Focus:** a 2 px outline in the bar's ink, 1 px out, on `:focus-visible` only. **Reduced motion:** no icon turn. **Forced colours:** the ring and icon in `ButtonText`.

**Behaviour:**
- **Storage:** one key for the whole site, `localStorage['mt-theme']`, values `light` or `dark` only. Any other value counts as nothing stored.
- **One-time migration (decided, director 2026-11-30):** `head.html` reads studio's old `studio-theme` once, on whichever page a visitor lands. If `mt-theme` holds no valid value and `studio-theme` is `light` or `dark`, it copies it to `mt-theme`. In every case it then deletes `studio-theme`. A valid `mt-theme` wins over the old key. This happens before paint, so a returning studio visitor keeps their choice with no flash.
- **Default:** with nothing stored, the page follows `prefers-color-scheme`, and follows it live while the visitor has not chosen.
- **Pressing:** a press stores the choice and applies it at once.
- **Other tabs:** they follow through the `storage` event.
- **Back and Forward:** a page restored from the back/forward cache re-reads the key, so Back after a change never shows the old theme.
- **On `<html>`:** the script sets both `data-theme` (studio, home) and `data-mode` (course), plus `color-scheme`. Each system keeps reading the attribute it reads today.
- **Canvases:** pages that redraw listen for `document`'s `mt-theme` event (detail `light` or `dark`). Studio bumps `themeVersion` and clears `colorCache` there.

**No flash:**
- `head.html` goes in `<head>` right after `<meta charset>` and `viewport`, before any stylesheet or `<style>`.
- It sets the theme before the first paint.
- The icon is chosen by CSS from `:root[data-theme]`, so the right icon is there before any JS runs.
- `mt-theme.js` loads once per page, after the bar or with `defer`.

**The course's bottom switch goes.** Remove the footer `<button class="mode">` from all four templates (chapter, index, lesson, reading), its `.mode` CSS, and course.js's `setMode` / `.mode` lines (31-36). Leave the i18n key unused. Reasons:
- one switch in one place is the point;
- a second one with a different label and look is the "hidden" control the owner flagged;
- two buttons would need their states kept in step.

## Placement, measured on today's bars (x in CSS px)

| Bar | 1440 | 390 |
|---|---|---|
| Home, Explore, Experiment `.bar` | The switch takes the sound control's right edge, 1350-1394 (46 px margin kept). The sound control moves to 1298-1336, 8 px gap; the language pair and doors move 52 px left, gaps unchanged. | `[brand 18-62][Menu 66-126] … [ES 224-268][sound 276-320][theme 328-372]`: the three right controls move 52 px left, 8 px gaps, 18 px margin |
| Course `.bar` (`.bar-r`, last child) | The switch ends at 1376 (64 px gutter kept), 1332-1376. The sound control and everything before it move 52 px left. | `[mark 14-42] … [Menu 138-194][ES 202-246][sound 254-324][theme 332-376]`. At 320 the bar's ≤380 rule leaves 52 px spare (mark 28 + Menu 56 + 3×44 + 3×8 gaps + 2×14 padding = 268) |
| Studio `.top` | The existing `.theme-btn` place, after the sound control: 1288-1332, now 44 wide, on **every** studio page (add it to the showcase) | `[mark][Menu] … [ES][sound][theme]`, as app.js's comment already describes, theme at the right margin |

Each lane checks its own 320 by eye; my gate measures it.

## Exactly what each lane changes

**Every system:**
1. Paste `head.html` as the first thing after `<meta charset>` and `viewport`, replacing the old inline theme script.
2. Put `button.en.html` or `button.es.html` in the bar as above.
3. Add `mt-theme.css` to the page's CSS, unchanged.
4. Load `mt-theme.js` once per page, unchanged: inline at the end of `<body>`, or a shared file.

**Course:**
- `{{HEADER}}` gets the button as the last child of `.bar-r`.
- The bar's existing `gap` and the ≤380 rule stay.
- Remove the footer switch as above.
- course.js keeps no theme code of its own.

**Studio:**
- `page.py:336`: the head script becomes `head.html`. The `studio-theme` key goes: no studio code reads or writes it, and `head.html` alone migrates and deletes it.
- `app.js:145-150` `setTheme` becomes `MTTheme.set`.
- The header's `.theme-btn` becomes the kit button, built with `data-mt-theme` and `aria-pressed` from `root.dataset.theme`. Call `MTTheme.sync()` after `header()` mounts.
- `document.addEventListener('mt-theme', () => { themeVersion++; colorCache = null; })`.
- **Story shows the switch (decided).** Show it on every page, story and showcase included, and drop `SITE.story ? null : …`. A page that hides the site's one switch breaks the promise that it is always in the same place. On the release preview it was the showcase build that had none.
- Studio's own index page (`home.py`) already uses `mt-theme` and a sun/moon button before paint. It is not the public home at `/`, which is home-hero's and has no theme; it also moves to the kit, with the moon in light.
- `modules.py` (the module demo page) moves to the kit too, so that no page writes the theme in another way.
- **Explore (decided):** in dark, its paper tokens take the night values: `--paper #15100E`, `--paper-2 #1C1512`, `--p-ink #F3EADD`, `--p-ink-2 #D6CABB`, `--p-muted #A99A8B`, `--p-rule #3D322B`. The sky stays night in both themes, as the course's sky chapter and green covers stay dark in both. Light is today's page, unchanged. Accent colours drawn on the paper sections (timeline marks, ingredient chips) get their contrast checked on `#15100E` and take studio's dark series (`--s1`…`--s8` dark values) where they fall under 3:1 for graphics or 4.5:1 for text.
- **Experiment (decided):** it stays night in both themes. Night is the page's idea, the model's after-ink on the ground, and a light version written tonight would be worse than none. The switch is still in its bar: it stores the choice, carries it to the next page and flips its icon. So that a press there does not read as a broken button, its `title` on this page only is EN "Dark theme (this page is night in both)", ES "Tema oscuro (esta página es de noche en ambos)". Its `aria-label` stays "Dark theme" / "Tema oscuro", and an `aria-describedby` points to a visually hidden note with the same words in brackets. A light Experiment is a week-1 question for the owner, not tonight's.

**Home-hero:** the home needs a dark theme (below); the switch goes after its sound slot.

**Home, rulings on hero's 769577b (2026-11-30, after my own captures in `out/_audit/theme-hero-769577b/`):**
- **The line keeps its papers in dark (decided).** In the GL and 2D tiers, the opening and the line's plates from 1591 to 1909 are the film: their papers, green, night and engravings keep their own colours in both themes, as the course's paper covers and Explore's sky do. The page ground and what sits on it go dark: the pieces, the sequel, the doors and the footer.
- **So a press there changes the icon** and the parts below the line, not the screen it is pressed on. The home's switch therefore also gets a title and an `aria-describedby` note: EN "Dark theme (the line keeps its paper)", ES "Tema oscuro (la línea conserva su papel)". The `aria-label` stays as it is.
- **The reduced-motion (static) tier must keep its scores on paper.** At 769577b in dark, its engravings are black on the night ground, unreadable: the score band measured 0–17 of 255 luminance. Each static score sits on the light paper (`#efe6d2`, its own ink) in both themes, as in the GL tier; the text around it goes dark. The bar and the opening's text in that tier go dark as hero built them.
- **A night paper for the line** is a week-1 question for the owner, not tonight's.

**Dark tokens for the home** (the one light-only page; Explore's paper sections take the same values under its own names, above). These are studio's night values, so the site has one night. Contrast on `--paper` is in the right-hand column:

```css
:root[data-theme="dark"]{color-scheme:dark;
  --paper:#15100E; --paper-2:#1C1512;
  --ink:#F3EADD;   /* 15.8:1 */  --ink-2:#D6CABB; /* 11.7:1 */  --muted:#A99A8B; /* 6.9:1 */
  --rule:#3D322B;  /* rules and hairlines only, 1.5:1 */
  --now:#8DB0E8;   /* 8.6:1 */   --after:#F07B6E; /* 7.0:1 */ }
:root[data-theme="dark"] body{background:var(--paper)}   /* and no paper texture in dark, as the course does */
```

- Pictures, scans and the film keep their own colours.
- Anything drawn in `--paper` on purpose, such as a knocked-out letter or a mask, needs a look in dark. The lane checks every section in both themes before sending.

## QA list (what my gate runs on the built pages)

**Shared-browser rule:**
- My probe never clicks once per page to reach a theme.
- It writes `mt-theme` once, in a fresh browser context, before the first load. It asserts `data-theme` equals the preset on that first page, then navigates.
- It never re-writes the key on each navigation, since that would hide a persistence bug.

1. **Every page type × EN/ES × 1440 / 390, plus 320 spot checks** (home, Explore, Experiment, a course hub, a scored and a record chapter, the sky chapter, the Reading hub and a lesson, glossary, showcase, story, model-samples):
   - the switch is in the top bar as the last control, 44 × 44;
   - it is not clipped and does not overlap;
   - it is 8 px after the sound control;
   - the rest of the bar keeps its order.
2. **Both themes on every page type**, by full-page capture:
   - text ≥ 4.5:1;
   - the icon and ring ≥ 3:1 against what is under the bar, including the light paper covers in course dark mode and the dark green covers in light mode;
   - the home and Explore's paper sections in dark from top to bottom; Explore's sky and the whole of Experiment identical in both themes (pixel compare), with the switch's state the only change in the bar.
3. **No flash:** on every page type, `data-theme` is already the stored value when `<body>` first appears (the MutationObserver probe), and the first screencast frame's background equals the final one.
4. **Persistence:**
   - a press on a page of each system carries to a page of each other system, EN to ES and back;
   - reload keeps it;
   - Back and Forward keep it;
   - a second tab follows.
5. **Nothing stored:** each page follows `prefers-color-scheme` and changes live; nothing is written until a press.
6. **Accessibility:**
   - role button, name "Dark theme" / "Tema oscuro", `aria-pressed` true exactly in dark;
   - Tab reaches it, Enter and Space toggle;
   - the focus ring is visible on every bar;
   - forced colours.
7. **Exactly one switch per page:**
   - no footer `.mode`;
   - no `studio-theme` in any build except `head.html`'s migration (grep);
   - no other script writes `mt-theme`.
8. **Studio's canvases** (piano rolls, charts, livefigs) redraw in the new colours on a press, without a reload.
9. **Light theme otherwise unchanged:** a pixel compare against the cleared builds, where only the bar (and on course the removed footer line) differ.

## Tested on the fixture (`out/_audit/theme-spec/fx/`, Chromium, 2026-11-30 23:15 UTC)

All 19 checks passed (re-run 23:26 UTC, with the migration and a globals check added):
- **Nothing stored:** follows the OS (dark and light), set before `<body>`, nothing stored, and follows a live OS change.
- **The stored choice:**
  - the preset is asserted;
  - a press goes to dark, stores it, sets `aria-pressed` true and `color-scheme` dark;
  - the next page (ES) is dark before `<body>`, labelled "Tema oscuro";
  - another tab follows;
  - a reload keeps it with no flash;
  - Back after a change on the next page keeps it.
- **The migration:** studio-theme dark with nothing else stored gives dark, written to mt-theme. mt-theme light with studio-theme dark stays light. A junk studio-theme gives the OS default. In all three, studio-theme is gone and the theme is set before `<body>`.
- **The head script** leaves no globals (`t`, `r`), so it cannot clash with a page's own top-level names.
- **The button:** 44 × 44; a 2 px keyboard focus ring; Enter and Space toggle; the accessibility tree reads button / "Tema oscuro" / pressed false.

**Not tested:** Safari and Firefox (the kit uses only `localStorage`, `matchMedia`, `color-mix` and `:focus-visible`), and the real bars, which my gate covers once the lanes build.
