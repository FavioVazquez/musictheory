"""Write design/tokens.json (design-token JSON, DTCG-style $value/$type) from design/tokens.css.
   python3 -I design/scripts/tokens-json.py"""
import json, re
from pathlib import Path
css = (Path(__file__).resolve().parent.parent / "tokens.css").read_text()
css_nc = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
def block(sel):
    m = re.search(re.escape(sel) + r"\s*\{(.*?)\n?\}", css_nc, re.S)
    return dict(re.findall(r"--([\w-]+):\s*([^;]+);", m.group(1))) if m else {}
def typed(k, v):
    t = "color" if v.startswith("oklch") or k.startswith(("color", "sky", "era-paper", "era-ink", "era-accent", "era-roll", "era-slot")) and "oklch" in v else \
        "fontFamily" if "font" in k or k.startswith(("era-display", "era-caption", "era-credit", "era-ornament")) else \
        "duration" if k.startswith("dur") else "cubicBezier" if k.startswith("ease") else \
        "dimension" if re.match(r"^-?[\d.]+(px|rem|em)$", v.strip()) else "other"
    return {"$value": v.strip(), "$type": t}
out = {"$description": "musictheory tokens, generated from tokens.css; see ART-DIRECTION.md",
       "site": {k: typed(k, v) for k, v in block(":root").items()},
       "site-dark": {k: typed(k, v) for k, v in block('[data-mode="dark"]').items()},
       "eras": {}}
names = {1: "part-books 1590-1650", 2: "copper plate 1650-1750", 3: "neoclassical plate 1750-1820", 4: "lithographed cover 1820-1880", 5: "ragtime cover and roll 1880-1909", 6: "after 1909: the machine and the sky"}
for n in range(1, 7):
    out["eras"][str(n)] = {"$description": names[n], **{k: typed(k, v) for k, v in block(f'[data-era="{n}"]').items()}}
p = Path(__file__).resolve().parent.parent / "tokens.json"
p.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(f"tokens.json: {len(out['site'])} site, {len(out['site-dark'])} dark, " + ", ".join(f"era {k}: {len(v) - 1}" for k, v in out["eras"].items()))
