"""Material textures for the line, from the design lane's packs (design/out/materials, real period paper scans, all
CC0 / Public Domain Mark / no known restrictions; sources in design/art/SOURCES.csv).

  python3 -I tools/build-materials.py --packs <design/out/materials> [--out public/materials]

For each world's paper the colour stays the art-direction token's (tokens.css); from the scan we keep only what
the token cannot give: R = luminance detail (albedo luminance / its mean, mapped so 128 = 1.0, range 0.5..1.5),
G = relief (the pack's height, 128 = mean), B = finest grain. One RGB WebP per material, tileable, loaded after the
page is idle. The roll paper's backlit scan is kept as transmission (R = transmitted light / mean).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

PICK = {  # output name: pack folder. Kept at the pack's native size: the shader samples one texel per device pixel
    "laid": "1/laid-paper",
    "plate": "2/plate-paper",
    "wove": "3/wove-paper",
    "cover": "5/cover-paper",
    "roll": "5/roll-paper-backlit",
}


def lum(a: np.ndarray) -> np.ndarray:
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--packs", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "public" / "materials")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, folder in PICK.items():
        d = a.packs / folder
        if not (d / "albedo.jpg").exists():
            continue
        im0 = Image.open(d / "albedo.jpg").convert("RGB")
        size = im0.size[0]
        # the packs' albedo JPEGs carry 8x8 block edges, which the luminance-ratio stretch below would amplify into
        # visible blocks on low-contrast paper (and the laid pack has a 4 px resampling lattice in every map): the
        # detail channel takes the albedo low-passed (fine grain comes from the grain map), the others a light blur
        # (measured with tools/periodicity.py; director's note, 2026-11-24)
        im0 = im0.filter(ImageFilter.GaussianBlur(4))
        alb = np.asarray(im0, dtype=np.float32) / 255
        L = lum(alb)
        ratio = L / max(1e-4, float(L.mean()))
        r = np.clip((ratio - 0.5) * 255, 0, 255)                       # 0.5..1.5 -> 0..255, 1.0 -> 127.5
        soft = ImageFilter.GaussianBlur({"laid": 2.2, "wove": 1.5}.get(name, 0.6))
        h = np.asarray(Image.open(d / "height.png").convert("L").resize((size, size), Image.LANCZOS).filter(soft), dtype=np.float32)
        g = np.asarray(Image.open(d / "grain.webp").convert("L").resize((size, size), Image.LANCZOS).filter(soft), dtype=np.float32)
        out = np.stack([r, h, g], -1).astype(np.uint8)
        f = a.out / f"{name}.jpg"
        # 4:4:4 at q100: the three channels are unrelated data; chroma subsampling (lossy WebP is always 4:2:0) and
        # q95 both left 8x8 block edges on this low-contrast data (periodicity min/max 0.45 at q95, 0.98 at q100)
        Image.fromarray(out, "RGB").save(f, "JPEG", quality=100, subsampling=0, optimize=True)
        # phones: the same tile at half size (each texel two device pixels on a 2x or 3x screen), about a quarter the bytes
        (a.out / "m").mkdir(exist_ok=True)
        Image.fromarray(out, "RGB").resize((size // 2, size // 2), Image.LANCZOS).save(a.out / "m" / f"{name}.jpg", "JPEG", quality=95, subsampling=0, optimize=True)
        meta = json.loads((d / "meta.json").read_text())
        manifest[name] = {"size": size, "from": folder, "source": meta.get("file"), "sha256_raw": meta.get("sha256_raw"), "bytes": f.stat().st_size}
        print(name, f.stat().st_size // 1024, "KB")
    perf = a.packs / "5" / "perforations" / "perfs.png"
    if perf.exists():
        im = Image.open(perf).convert("L")
        im.save(a.out / "perfs.png", optimize=True)
        (a.out / "m").mkdir(exist_ok=True); im.save(a.out / "m" / "perfs.png", optimize=True)
        manifest["perfs"] = {"from": "5/perforations", "bytes": (a.out / "perfs.png").stat().st_size, "cells": json.loads((perf.parent / "perfs.json").read_text()).get("cells", 16) if (perf.parent / "perfs.json").exists() else 16}
    (a.out / "materials.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
