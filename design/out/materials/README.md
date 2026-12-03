# Material packs for the era worlds (design lane → home-hero lane)

These are real paper, ink and plate surfaces cut from open-access scans of period objects. Each raw scan is logged with
its institution, rights text and sha256 in [`../../art/SOURCES.csv`](../../art/SOURCES.csv). Every source is CC0,
Public Domain Mark, or "no known restrictions". The raw scans live in `design/art/raw/` (git-ignored) and are
re-fetched with `art/fetch.py`.

**Rebuilding:**
- `python3 -I design/art/derive.py` builds the packs, reading crops from `art/materials.json`.
- `art/perfs.py` builds the roll perforations.
- `art/platemark.py` builds the plate mark.

## What each pack holds

| File | Meaning |
|---|---|
| `albedo.jpg` | Colour with the scanner's uneven light divided out (sRGB). Paper packs tile seamlessly (offset and blend); `tile: false` packs are single crops. |
| `height.png` | Relief from the scan's fine luminance (band-pass), 8-bit, 128 = mean. Under ink it is flattened, so printing does not read as relief. Apply relief on purpose where the technique has it (see below). |
| `normal.webp` | Tangent-space normal map from the height, OpenGL convention (+Y up), lossless. |
| `grain.webp` | The finest detail only. Use it as the noise for a dissolve, threshold or ink edge. |
| `ink.png` | Print packs only. Ink coverage (1 = ink); its soft edge is the measured spread on that paper. |
| `preview.jpg` | The albedo under a raking light from the upper left at 12°, for checking only. |
| `meta.json` | Crop, source hash and mean colour. |
| `sheet.jpg` | One per world: albedo, height, normal and preview for each pack. |

The scale is close to one scan pixel per texture pixel (see `crop` and `size` in meta). The scans' resolution is not
recorded in their metadata, so physical size is known only where noted (the roll's width).

## World I, 1627: part-books (`1/`)

| Pack | From |
|---|---|
| `typeset-staff` | d'Ath, *Prolusionum musicarum*, Douai 1626 (Bibliothèque Sainte-Geneviève, PD): lozenge heads, and staff lines built from type pieces with their joins visible. |
| `laid-paper` | Rebuilt at native resolution (1 scan pixel per texture pixel) from the blank verso of the same book's last printed leaf. It shows rag fibres and laid lines, and the faint show-through of the other side is real. The first version, a 440 px crop scaled up, read as pixelated in the gate and is replaced. |
| `binding-marbled` | The volume's marbled board. **Its binding date is unknown and probably later than 1626**, so use it for the book's outside only. |

- **Light:** warm and low, 8° to 15°, raking across the laid lines (light from the side, the lines running away from it).
- **Type bite:** the type was pressed into damp paper. Give the ink a small negative height (a debossed bite), about a
  fifth of the paper's relief range, so the type sits in the sheet.
- **Joins:** use the staff joins in `typeset-staff` as the reference for the gap and offset of the period strip's
  `stroke-dasharray`.

## World II, 1656: the copper plate (`2/`)

| Pack | From |
|---|---|
| `plate-corner` | Zumbach, *Institutiones musicae*, Leiden 1743, Tab. I (Rijksmuseum RP-P-1938-1383, CC0): the plate's corner, engraved border, plate tone inside. |
| `engraved-line` | The same plate's keyboard and lettering: swelling burin and etched line, with ink held in the grooves. |
| `plate-paper` | The sheet's margin outside the plate: damp-printed paper with no ink. |
| `plate-mark/` | Measured from the whole sheet. `mask.png` is the sheet at 1024 px wide (1 = inside the plate). `platemark.json` holds the plate rectangle as fractions of the sheet, `[0.1373, 0.0941, 0.9166, 0.8685]`, and the plate-tone ratio, **0.95** of the margin's luminance. |

- **Plate mark:** the plate pressed the sheet down, so the area inside the mark sits lower than the margin.
  - Build the step from `mask.png`: inside = lower.
  - Darken inside by the measured tone ratio.
  - A raking light across the edge (8° to 12°) then draws the mark as a thin highlight on one side and a shadow on the other.
  - **Not measured:** the emboss depth and bevel width (a flat scan cannot show them). The 2.5 px ramp is a starting value; tune it by eye.
- **Raised ink:** intaglio ink stands slightly proud of the paper, the opposite of World I. Give `ink.png` a small positive height.
- **Light:** neutral, low, from the upper left.

## World III, 1819: wove paper, neoclassical (`3/`)

| Pack | From |
|---|---|
| `wove-paper` | Beethoven Op. 110, Cappi, Vienna 1822 (Washington University, PDM): wove paper inside the plate, no laid lines. |
| `wove-plate-edge` | The same wrapper: the edge of the plate impression pressed into wove paper. |
| `didone-engraving` | Beethoven, *Grande Sonate*, Artaria, Vienna 1818 (PDM): engraved script and Didone capitals, hairline and full. |

- **Colour:** these scans are **greyscale**. Tint the albedo with the era paper token (`--era-paper`,
  `oklch(96% 0.008 90)`) and keep only their relief and ink.
- **Light:** higher and cooler, 25° to 35°. The page is smooth, and the restraint shows in how little relief there is.
  Only the plate edge should catch a low light, if the scene moves it there.

## World IV, 1855: the lithographed cover (`4/`)

| Pack | From |
|---|---|
| `tint-stone-edge` | Sarony & Major, *Metropolitan polkas*, 1852 (Library of Congress, no known restrictions): a buff tint stone with highlights scraped out (the arc), the tint's own edge, and the key stone's rule. |
| `crayon-grain` | *My cottage home*, 1854 (LoC): black lithographic crayon on the stone's grain, from solid shadow to the lightest touch. |

- **No relief from the print:** lithography is planographic, so the ink has no relief. The grain is in the ink, not the
  paper. Light it flat-ish (30° to 45°), so the grain reads as tone.
- **Crayon:** use `crayon-grain/ink.png` (or its `grain.webp`) as the threshold texture. Tone t prints where
  grain < t, which is how crayon on a grained stone breaks up.
- **Stones:** draw each tint stone with `tint-stone-edge`'s soft, uneven edge. Offset the stones 1 to 2 px for
  misregistration, settling to 0 as the playhead arrives (as the art-direction bible says).

## World V, 1909: the cover and the roll (`5/`)

| Pack | From |
|---|---|
| `cover-paper` | Maple Leaf Rag, Stark 1899 (Washington University, PDM): cheap, yellowed stock with foxing. The scan's JPEG 2000 compression leaves little fibre detail, so use its albedo and keep its normal weak (strength is already low). |
| `cover-ink-line` | Dill Pickles, Remick 1906 (PDM): green line printing on cream, with ink squash at the edges and a screened tint. |
| `cover-screen` | Wall Street Rag, 1909 (PDM): black key on orange stock, with coarse grain where the ink missed the tooth. |
| `roll-paper-backlit` | An 88-note roll in **transmitted** light, RP5194 (Biblioteca Nacional de España via archive.org, PDM). The perforations were filled from the surrounding paper, so the texture is fibre formation only. **The roll dates from 1916 or later and is used as material only. Its music (a tango) is not shown anywhere.** |
| `perforations/` | 16 real single punches from the same roll. `perfs.png` has 64 px cells (upscaled); `perfs-native.png` has 32 px cells at scan resolution. `perfs.json` gives each hole's diameter (mean **1.88 mm**, taking the scan width as the 11¼ in roll width) and the **mean radial profile** (light against distance from the centre, in hole radii, 0.1 steps). The profile includes the scan's own blur: light falls to half at about 0.85 radii and to nothing by 1.4. For a crisp punch, draw a hard edge at r = 0.85 with a 1 to 2 px fibre rim, rather than magnifying the sprite (one critic read magnified holes as "smeared beads"). |

- **Roll light:** where the light is behind the roll (at the tracker bar), shade the paper with
  `roll-paper-backlit/albedo` as transmission. Seen from the front in room light, use `cover-paper`'s tone, darkened
  toward the roll's brown.
- **Holes:** they show the light behind them, as in the scan.
- **Cover light:** warm and low, from the upper left, matching the lit wooden table of the round-5 art direction.

## Gaps

- **No raking-light scan exists in these sources.** All relief here is inferred from luminance, so it is a plausible
  surface, not a measured one.
- **World I:** no surely original limp-vellum binding was found under clean rights.
- **World IV:** no blue tint-stone music cover was found. The Prussian-blue stone stays a token colour drawn with
  `tint-stone-edge`'s edge.
- **World V:** no roll from before 1910 had clean rights. The Stanford Welte scans are excluded ("Image rights reside
  with the repository").
- **Commons:** the tracker-bar photo (PD) was fetched later, as a polite single request with the fixed research UA, and is used in `pbr/tracker-brass`. The Deutsches Museum roll-box photo (CC0) was not needed.
