"""Material packs for the hero lane's WebGL scene, derived from open-access scans of real period objects.

Reads design/art/materials.json. Each entry names a raw scan in design/art/raw/ (git-ignored; logged with sha256 in
design/art/SOURCES.csv) and a crop of it. For each entry this writes design/out/materials/<world>/<name>/:

  albedo.jpg      colour with the scanner's uneven light divided out, tiled seamlessly (sRGB)
  height.png      surface relief from the scan's fine luminance detail: paper tooth, laid and chain lines, plate tone
                  (8-bit, 128 = mean; the scans are 8-bit, so 16 bits would carry no more)
  normal.webp     tangent-space normal map from height (OpenGL convention, +Y up), lossless WebP
  grain.webp      the finest detail only, for a dissolve or threshold in the shader, lossless WebP
  ink.png         ink coverage (1 = ink), for kinds that carry printing; the edge falloff is the measured ink spread
  preview.jpg     albedo lit by a raking light from the upper left at 12 degrees, to check the maps read as relief

Run with the miniforge python (numpy, scipy, Pillow), isolated:
  python3 -I design/art/derive.py [name ...]
"""
import json, sys, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = 400_000_000
HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / 'raw', HERE.parent / 'out' / 'materials'


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def flatten(lin, sigma):
    """Divide out low-frequency light (scanner falloff, foxing gradients), keep the mean colour."""
    lum = lin @ np.array([0.2126, 0.7152, 0.0722])
    low = ndimage.gaussian_filter(lum, sigma) + 1e-4
    flat = lin * (lum.mean() / low)[..., None]
    return np.clip(flat, 0, 1)


def delattice(a, periods=(8, 4)):
    """Remove a scan pipeline's block lattice (8 px JPEG blocks, 4 px resampling) by notching its harmonics in the
    2-D spectrum: every frequency row and column at a multiple of N/period (DC kept), narrow (+-1 bin), each channel."""
    h, w = a.shape[:2]
    m = np.ones((h, w), np.float32)
    for P in periods:
        for k in range(1, P):
            for f in (round(k * w / P),):
                m[:, max(0, f - 1):f + 2] *= 0.0
            for f in (round(k * h / P),):
                m[max(0, f - 1):f + 2, :] *= 0.0
    m[0, :] = 1; m[:, 0] = 1                                         # keep the zero-frequency row and column
    out = np.empty_like(a)
    for c in range(a.shape[2] if a.ndim == 3 else 1):
        ch = a[..., c] if a.ndim == 3 else a
        F = np.fft.fft2(ch)
        r = np.real(np.fft.ifft2(F * m))
        if a.ndim == 3: out[..., c] = r
        else: out = r
    return out


def make_tileable(a, blend=0.18):
    """Offset by half and cross-fade the seams (the classic offset-and-blend), on any channel count."""
    h, w = a.shape[:2]
    rolled = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
    yy = np.abs(np.linspace(-1, 1, h))[:, None]
    xx = np.abs(np.linspace(-1, 1, w))[None, :]
    # weight 1 near the original's centre, 0 near its edges, where the rolled copy is seamless
    m = np.clip((1 - np.maximum(yy, xx)) / blend, 0, 1)
    m = m * m * (3 - 2 * m)
    if a.ndim == 3:
        m = m[..., None]
    return a * m + rolled * (1 - m)


def height_from(lum, fine, coarse, floor=0.012):
    """Band-pass luminance: relief between `fine` and `coarse` px. Darker reads lower (the shadowed side of a fibre).
    `floor` (linear luminance) stops a nearly flat sheet from being stretched until its 8-bit steps show as contours."""
    band = ndimage.gaussian_filter(lum, fine) - ndimage.gaussian_filter(lum, coarse)
    band /= max(float(np.percentile(np.abs(band), 99.5)), floor)
    return np.clip(0.5 + 0.5 * band, 0, 1)


def normal_from(h, strength):
    dx = ndimage.sobel(h, 1, mode='wrap') / 8.0
    dy = ndimage.sobel(h, 0, mode='wrap') / 8.0
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(h)])   # +Y up (OpenGL): image rows run down
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def preview(albedo_lin, n01, az=135.0, el=12.0):
    n = n01 * 2 - 1
    a, e = np.radians(az), np.radians(el)
    L = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])   # x right, y up, z out
    nd = np.clip(n @ L, 0, 1) / max(np.sin(e), 1e-3)                        # flat paper keeps its brightness
    return lin_to_srgb(albedo_lin * np.clip(nd, 0, 2.2)[..., None] * 0.9)


def save_gray(path, a, bits=8):
    if bits == 16:
        Image.fromarray((np.clip(a, 0, 1) * 65535 + 0.5).astype(np.uint16)).save(path)
    else:
        Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').save(path, optimize=True)


def derive(e):
    src = RAW / e['file']
    img = Image.open(src).convert('RGB')
    x, y, w, h = e.get('crop') or [0, 0, img.width, img.height]
    img = img.crop((x, y, x + w, y + h))
    if e.get('inpaint_bright'):
        # backlit roll scans: the perforations are the brightest pixels; fill them from the surrounding paper so the
        # texture carries the paper's formation and no musical information
        a = np.asarray(img, dtype=np.float32)
        lum = a.mean(2)
        med = ndimage.median_filter(lum, 31)
        holes = ndimage.binary_dilation(lum > med + e['inpaint_bright'], iterations=3)
        fill = np.dstack([ndimage.median_filter(a[..., c], 31) for c in range(3)])
        a = np.where(holes[..., None], fill, a)
        img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    size = e.get('size', 2048)
    if 'scale' in e:                       # keep physical scale: px of scan per px of texture
        img = img.resize((round(w / e['scale']), round(h / e['scale'])), Image.LANCZOS)
    img = img.resize((size, size), Image.LANCZOS) if img.size != (size, size) else img
    # one LSB of seeded dither breaks the scan's 8-bit steps, which a band-pass would otherwise draw as contour lines
    rgb = (np.asarray(img, dtype=np.float32) + np.random.default_rng(7).uniform(-0.5, 0.5, (size, size, 3))) / 255.0
    if e.get('delattice'):
        rgb = np.clip(delattice(rgb), 0, 1)                         # source scans with a pipeline grid (measured)
    lin = srgb_to_lin(np.clip(rgb, 0, 1))
    lin = flatten(lin, sigma=size / 10)
    tile = e.get('tile', True)
    if tile:
        lin = make_tileable(lin)
    lum = lin @ np.array([0.2126, 0.7152, 0.0722])
    kind = e['kind']
    ink = None
    if kind in ('ink', 'print', 'plate', 'cover'):
        # ink: well below the paper's tone. Otsu on luminance; coverage keeps the soft edge (the spread)
        t = otsu(lum)
        paper = np.median(lum[lum > t])
        ink = np.clip((paper - lum) / max(paper - t * 0.6, 1e-3), 0, 1)
        ink = ndimage.gaussian_filter(ink, 0.6)
    # relief: paper tooth and laid lines between 1 and ~24 px; under printing the ink itself is not relief
    relief_src = lum if ink is None else lum + (np.median(lum) - lum) * np.clip(ink * 1.2, 0, 1)
    hgt = height_from(relief_src, e.get('fine', 0.8), e.get('coarse', 24), e.get('floor', 0.012))
    if tile:
        hgt = make_tileable(hgt)
    nrm = normal_from(hgt, e.get('strength', 6.0))
    grain = height_from(lum, 0.5, 3.0)
    d = OUT / e['world'] / e['name']
    d.mkdir(parents=True, exist_ok=True)
    Image.fromarray((lin_to_srgb(lin) * 255 + 0.5).astype(np.uint8)).save(d / 'albedo.jpg', quality=100, subsampling=0, optimize=True)   # 4:4:4 at 100: q97 still re-adds faint 8x8 block edges on flat paper (measured)
    save_gray(d / 'height.png', hgt)
    Image.fromarray((nrm * 255 + 0.5).astype(np.uint8)).save(d / 'normal.webp', lossless=True, method=6)
    Image.fromarray((np.clip(grain, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').save(d / 'grain.webp', lossless=True, method=6)
    if ink is not None:
        save_gray(d / 'ink.png', ink)
    Image.fromarray((preview(lin, nrm) * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(d / 'preview.jpg', quality=85)
    meta = {k: e[k] for k in e if k not in ('notes',)}
    meta.update(sha256_raw=hashlib.sha256(src.read_bytes()).hexdigest(), mean_srgb=[round(float(v), 4) for v in lin_to_srgb(lin.reshape(-1, 3).mean(0))])
    (d / 'meta.json').write_text(json.dumps(meta, indent=1))
    print(e['world'], e['name'], 'ok', 'ink' if ink is not None else '')


def otsu(a, bins=256):
    hist, edges = np.histogram(a, bins, (float(a.min()), float(a.max()) + 1e-6))
    p = hist / hist.sum(); c = np.cumsum(p); m = np.cumsum(p * edges[:-1]); mt = m[-1]
    s = (mt * c - m) ** 2 / (c * (1 - c) + 1e-12)
    return float(edges[np.argmax(s)])


if __name__ == '__main__':
    entries = json.loads((HERE / 'materials.json').read_text())
    want = set(sys.argv[1:])
    for e in entries:
        if not want or e['name'] in want:
            derive(e)
