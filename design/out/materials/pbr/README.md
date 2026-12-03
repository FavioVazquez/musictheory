# PBR maps and lighting for the 1909 tableau (design lane → home-hero lane)

The four materials for the lit 3D tableau are the roll, the brass tracker bar, the spool and the cover card. They are built by `python3 -I design/art/pbr.py` from the open scans in `design/art/SOURCES.csv`.

Every map stays at its source's native scale (one scan pixel per texel), so never magnify a texture past 1:1. Each folder holds:
- `albedo.jpg`: sRGB base colour with the light divided out;
- `normal.webp`: OpenGL convention, +Y up;
- `roughness.webp`: linear;
- `height.png`: 8-bit, 128 = mean;
- `pbr.json`: metalness, ranges, sources, and which values are measured and which are chosen;
- `preview.jpg`: for checking only.

`sheet.jpg` shows all four.

| Material | Metalness | Roughness | Notes |
|---|---|---|---|
| `roll-paper` | 0 | 0.82 to 0.90 | Fibre formation from the backlit 88-note scan (RP5194, PDM), with the perforations filled. Relief is kept low on purpose: calendered roll paper is smooth, and its formation is density, not height. `transmission.webp` × 0.2 = the fraction of an open hole's light the paper passes. The front colour is the era roll token, chosen, because the scan is backlit. |
| `tracker-brass` | 1 | 0.25 to 0.50 | Base colour is polished-brass F0 (linear 0.910, 0.778, 0.423), the commonly published chart value, not measured. Brushing streaks run along u (the bar's length). Wear and ports come from the luminance of the bar face in the PD Welte photo. Ports on an 88-note bar sit at 9 to the inch (2.82 mm). |
| `spool-wood` | 0 | 0.45 to 0.65 | Grain from a CC0 photo (its cleanest straight-grain region). The colour is a chosen shellacked hardwood (sRGB 0.60, 0.40, 0.22); the photo is pale plywood. Add a clearcoat of about 0.25 roughness for the shellac. Grain runs along v (the spool axis). |
| `cover-card` | 0 | 0.84 to 0.92 | Maple Leaf Rag (1899) unprinted stock. Apply ink roughness 0.66 under the cover art's own ink mask. `../5/cover-ink-line` shows real ink spread on this stock. |

## Measured from the roll scan (the numbers to light by)

- **Paper against an open hole, same backlight:** the paper passes linear 0.050 and a hole core 0.438 (medians). So **the paper passes about 10%** of an open hole's light (11% at most), and **an open hole is about 9× brighter** than the paper around it.
- **Transmitted tint:** sRGB (0.33, 0.23, 0.10), a warm amber. Light through the paper is colored. Light through a hole is the lamp's own colour.

## Lighting note

| Element | Setting |
|---|---|
| Key | One warm interior lamp, **2700 K**, from the upper left (screen azimuth about 135°). It rakes low across the table and cover at **12° to 18° elevation**, so the paper tooth, the torn edge of the cover and the plate-like emboss of the title catch light on one side and shadow on the other. This is the art direction's raking light, so keep it low. |
| Fill | Cool, **5000 to 5600 K** (a window), from the right. **1/6 to 1/8 of the key** (about 2.5 to 3 stops under), only to lift the shadows off black. |
| Back light at the tracker bar | A soft warm source (2700 K) behind the roll, falling off within about one roll-width either side of the bar. |

**Through the paper:**
- the paper glows at about 10% of the back light, in amber (the measured tint above);
- an **open hole is about 9× the paper's transmitted luminance**, in the lamp's colour;
- set the bloom threshold so **only the holes bloom**, and the paper stays under it;
- left of the bar, as the roll winds away from the back light, the holes fall to the platen's dark (as you already do).

**Hierarchy of brights:**
- the holes at the bar are the hottest points in the frame, because they are the music sounding;
- the brass bar's specular streak is the second, about 70% of a hole's peak, running along its brushing;
- paper white sits at about 0.8 of display white after tonemapping.

**Post:**

| Step | Setting |
|---|---|
| Tonemapping | Filmic (AgX or ACES), exposure set by paper white |
| Bloom | Holes only |
| Depth of field | Focus on the tracker-bar plane, with the cover behind it softening slightly. Nothing a visitor must read goes soft: the cover title and the DOM interface stay sharp. |
| Grain | Luminance only, 1.5 to 2% |
| Chromatic aberration | None |
| Vignette | At most 10% |

**Dolly:** short and slow, along the roll toward the bar, no more than 6% scale change across a clip. The camera never turns away from the bar, which is where the music is.

**Constants that still hold (ART-DIRECTION.md):**
- vermilion only after the 1909 double bar, so no warm-red light or bloom tint before it;
- sound never autoplays;
- under reduced motion, no dolly and no bloom pulse, and the lit still is the frame.
