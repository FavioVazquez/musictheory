"""PBR-ready maps for the 1909 tableau (roll paper, brass tracker bar, spool wood, cover card), from open scans.

Writes design/out/materials/pbr/<name>/: albedo.jpg (sRGB base colour, lighting divided out), normal.webp (OpenGL
+Y), roughness.webp (linear, 0 = mirror), height.png (128 = mean), and for the roll transmission.webp, plus
pbr.json with metalness, the values measured from the scans and the method. Run:  python3 -I design/art/pbr.py

Measured, not assumed: roll paper transmission against an open hole and its transmitted tint (backlit roll scan
RP5194); the cover card's base colour and ink coverage (Maple Leaf Rag 1899 and Dill Pickles 1906 packs). Chart
values: brass F0 (linear 0.910, 0.778, 0.423), the commonly published PBR value for polished brass. Roughness
ranges are starting values for the look, stated as such.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('derive', HERE / 'derive.py'); D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
OUT = HERE.parent / 'out' / 'materials' / 'pbr'
Image.MAX_IMAGE_PIXELS = None
rng = np.random.default_rng(11)
# textures keep their source's native scale (one scan pixel per texel); nothing is magnified


def load(p, crop=None, size=1024):
    im = Image.open(HERE / 'raw' / p).convert('RGB')
    if crop:
        x, y, w, h = crop; im = im.crop((x, y, x + w, y + h))
    im = im.resize((size, size), Image.LANCZOS)
    a = (np.asarray(im, dtype=np.float32) + rng.uniform(-0.5, 0.5, (size, size, 3))) / 255.0
    return D.srgb_to_lin(np.clip(a, 0, 1))


def lum(lin): return lin @ np.array([0.2126, 0.7152, 0.0722])


def save(name, albedo_lin, height, rough, extra=None, meta=None, strength=5.0):
    d = OUT / name; d.mkdir(parents=True, exist_ok=True)
    Image.fromarray((D.lin_to_srgb(albedo_lin) * 255 + 0.5).astype(np.uint8)).save(d / 'albedo.jpg', quality=100, subsampling=0, optimize=True)   # 4:4:4 at 100: q97 still re-adds faint 8x8 block edges on flat paper (measured)
    D.save_gray(d / 'height.png', height)
    nrm = D.normal_from(height, strength)
    Image.fromarray((nrm * 255 + 0.5).astype(np.uint8)).save(d / 'normal.webp', lossless=True, method=6)
    Image.fromarray((np.clip(rough, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').save(d / 'roughness.webp', lossless=True, method=6)
    for k, v in (extra or {}).items():
        Image.fromarray((np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').save(d / f'{k}.webp', lossless=True, method=6)
    prev = D.preview(albedo_lin, nrm, az=135, el=18)
    Image.fromarray((prev * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(d / 'preview.jpg', quality=85)
    (d / 'pbr.json').write_text(json.dumps(meta, indent=1))
    print(name, 'ok')


# 1. roll paper (88-note, backlit scan RP5194): formation from transmitted light, holes filled
src = 'bne/RP_5194_rollo.jpg'
a = np.asarray(Image.open(HERE / 'raw' / src).convert('RGB'), dtype=np.float32)[9424:9424 + 440, 400:400 + 440] / 255   # one scan band, native scale
L = lum(D.srgb_to_lin(a)); med = ndimage.median_filter(L, 31); holes = ndimage.binary_dilation(L > med * 3, iterations=3)
fill = ndimage.median_filter(L, 31); L = np.where(holes, fill, L)
sq = D.make_tileable(L / ndimage.gaussian_filter(L, 60))
form = (sq - sq.mean()) / (sq.std() + 1e-6)                          # fibre formation, unit variance
tint_t = np.array([0.0899, 0.0423, 0.0097]); tint_t = tint_t / tint_t.max()   # transmitted colour (linear), measured below
front = np.array(D.srgb_to_lin(np.array([0.80, 0.71, 0.55])))      # front base colour: era roll token oklch(86% 0.04 85) ~ sRGB
albedo = front[None, None, :] * (1 - 0.06 * form)[..., None]         # 440 px, native        # denser fibre spots read slightly darker from the front
trans = np.clip(0.10 * (1 - 0.35 * form), 0, 1)                     # ~10% of an open hole, thinner spots brighter
h = 0.5 + (D.height_from(sq, 0.8, 14) - 0.5) * 0.35                  # calendered roll paper is smooth: formation is density, not relief
save('roll-paper', albedo, h, 0.86 + 0.04 * np.clip(form, -2, 2) / 2, {'transmission': trans / 0.2},
     meta={'metalness': 0.0, 'roughness_range': [0.82, 0.90], 'transmission_encoding': 'transmission.webp * 0.2 = fraction of an open hole',
           'measured': {'paper_vs_open_hole_linear': 'paper 0.050, hole core 0.438 (median, linear) -> paper passes ~10% (upper bound ~11%)',
                        'transmitted_tint_srgb': [0.33, 0.23, 0.10]},
           'source': src + ' (archive.org RP5194, Public Domain Mark); perforations filled, no musical content', 'normal_strength': 'low on purpose',
           'front_colour': 'era roll token (design/tokens.css --era-roll), not measured: the scan is backlit'})

# 2. brass tracker bar: chart F0, wear and brushing from the photo's bar face (luminance detail only)
src = 'commons/Trackerbar.jpg'
b = np.asarray(Image.open(HERE / 'raw' / src).convert('L'), dtype=np.float32)[715:815, 400:2350] / 255
strip = np.asarray(Image.fromarray((b * 255).astype(np.uint8)).resize((1024, 64), Image.LANCZOS), dtype=np.float32) / 255
detail = strip - ndimage.gaussian_filter(strip, 6); detail /= (np.abs(detail).max() + 1e-6)
tile = np.tile(detail, (16, 1))[:1024]                                # the bar's face repeated down the texture
brush = ndimage.gaussian_filter(rng.normal(0, 1, (1024, 1024)), (0.6, 40)); brush /= np.abs(brush).max()   # streaks along the bar
F0 = np.array([0.910, 0.778, 0.423])
wear = ndimage.gaussian_filter(rng.normal(0, 1, (1024, 1024)), 60); wear = (wear - wear.min()) / (np.ptp(wear) + 1e-6)
albedo = F0[None, None, :] * (1 - 0.10 * wear[..., None] - 0.04 * np.abs(tile)[..., None])
rough = 0.30 + 0.12 * wear + 0.06 * brush + 0.05 * np.abs(tile)
h = np.clip(0.5 + 0.15 * brush + 0.1 * tile, 0, 1)
save('tracker-brass', albedo, h, rough, meta={'metalness': 1.0, 'roughness_range': [0.25, 0.50], 'F0_linear': F0.tolist(),
     'F0_source': 'commonly published PBR chart value for polished brass (not measured)',
     'brushing': 'streaks run along u (the bar length)', 'source': src + ' (Commons, public domain): luminance detail of the bar face only',
     'ports': '88-note bars: holes at 9 to the inch (2.82 mm), the Buffalo convention of 1908 (art-direction bible)'})

# 3. spool wood: the grain of a CC0 wood photo (its cleanest straight-grain region, native scale), coloured as
# shellacked hardwood. The base colour is chosen, not measured: the photo is pale, unfinished plywood
src = 'commons/wood-texture-light.jpg'
lin = load(src, crop=[100, 200, 1024, 1024])
lin = D.make_tileable(D.flatten(lin, 100))
L = lum(lin); h = D.height_from(L, 0.8, 20)
grain = np.clip((L - L.mean()) / (L.std() + 1e-6), -2.5, 2.5)
shellac = D.srgb_to_lin(np.array([0.60, 0.40, 0.22]))
albedo = shellac[None, None, :] * (1 + 0.22 * grain)[..., None]
save('spool-wood', albedo, h, 0.55 + 0.08 * (-grain) / 2.5, meta={'metalness': 0.0, 'roughness_range': [0.45, 0.65],
     'base_colour_srgb': [0.60, 0.40, 0.22], 'base_colour_note': 'chosen (shellacked hardwood), not measured; the grain is from the photo',
     'finish': 'add a clearcoat of roughness about 0.25 for period shellac',
     'source': src + ' (Commons, CC0, modern photo used as material only)', 'grain_direction': 'v (along the spool axis)'}, strength=3)

# 4. cover card stock: Maple Leaf Rag 1899 unprinted paper. Roughness is the paper's own; the ink's lower roughness is
# a value to apply under the cover art's own ink mask (no other cover's artwork leaks into this map)
base = np.asarray(Image.open(HERE.parent / 'out' / 'materials' / '5' / 'cover-paper' / 'albedo.jpg').convert('RGB'), dtype=np.float32) / 255
base = D.srgb_to_lin(base)
hh = np.asarray(Image.open(HERE.parent / 'out' / 'materials' / '5' / 'cover-paper' / 'height.png'), dtype=np.float32) / 255
save('cover-card', base, hh, 0.88 + 0.04 * (hh - 0.5), meta={'metalness': 0.0, 'roughness_range': [0.84, 0.92],
     'ink_roughness': 0.66, 'ink_note': 'apply 0.66 under the cover art\'s own ink mask (oil ink has a slight sheen); 5/cover-ink-line shows real ink spread on this stock',
     'source': '5/cover-paper (Maple Leaf Rag, 1899, Washington University via archive.org, PDM)'}, strength=2.5)
