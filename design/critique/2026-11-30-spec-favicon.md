# Spec: one favicon on every page (2026-11-30)

Design lane, for course, studio and home-hero. The owner wants one favicon across all the page systems; course asked tonight.

**The files to copy, byte for byte:** `design/critique/favicon/`

| File | Size | sha256 |
|---|---|---|
| `favicon.svg` | 32 × 32 viewBox | `6226002b6f1d7f1ff57ef12d162e65a249f90856286f06ce24467d189567da75` |
| `favicon-32.png` | 32 × 32, RGBA | `ca9782267fb2179472567904a9c832f1571485a89a5a0d826cc09bb43c9911f1` |
| `apple-touch-icon.png` | 180 × 180, RGB, square corners (iOS rounds them) | `30be38e8d77ea00c02fb0a62d6b283eb7942340190dd5392cf6b6f2cde69f000` |

- **The mark:** the brand's own, as the home already ships it. Four staff lines in ink at 60 %, crossed by the vermilion double bar, on the cream paper with 6/32 rounded corners. The SVG is the home's current `favicon.svg`, unchanged.
- **The PNGs:** rendered from it in Chromium (`out/_audit/theme-spec/fav.mjs`), and checked by eye at 180 px.
- **Dark browser chrome:** the cream square reads on dark tabs as it is, so there is no dark variant.

## What I measured (release preview, 2026-11-30)

- Only the home (`/index.html`) links a favicon: `<link rel="icon" href="./favicon.svg" type="image/svg+xml">`.
- Every course, Reading music, glossary, Explore, Experiment, showcase, story and model-samples page links none.
- So the browser asks for `/favicon.ico` at the server's root. On a project site that root isn't ours, and the tab shows a blank page icon or someone else's.

## What each system does

1. **Copy the three files into the system's own assets folder:**
   - course `listen/assets/`;
   - studio its `assets/` per page tree;
   - home the site root, as now.
   - Each system links its own copy, so its links are right at any depth and in its standalone preview.
   - The bytes are identical everywhere, and the shas above are the check.
2. **Put these three lines in every page's `<head>`,** right after `head.html` from the theme spec. Write each `href` relative to that page, as each system already writes its stylesheet path:

```html
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
```

- Browsers that support SVG favicons (Chromium, Firefox) take the SVG; the others take the PNG. The iOS home screen takes the touch icon.
- No `.ico` file and no web manifest are needed.

## QA (my gate)

1. Every page type, EN and ES: exactly these three links, each resolving to HTTP 200, with the sha of what is served equal to the table's.
2. No page links any other icon. No build ships a different `favicon*` file (sha check across the assembled site).
3. The tab icon by eye in a Chromium capture of one page per system.
