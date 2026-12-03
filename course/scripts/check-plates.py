"""Q-PLATES: the basics page's plates (course/content/reading/basics/plates/), checked like the lesson scores.

    STUDIO=<studio dir> <studio venv python> -I course/scripts/check-plates.py [--lang en|es]

  P-COVER  every plate in plates.md has <id>.svg (and <id>.es.svg with --lang es); every {{plate}} on the page and
           every <!-- plate: --> placeholder in a lesson names a plate that has a file.
  P-SVG    each SVG parses, every id starts with "<plate id>-" (55 plates share one page), has data-plate=<id>, width/height equal to its viewBox, colour currentColor (no black or
           white fills baked in), and is at most 900 units wide (the lesson scores' width).
  P-CLIP   nothing touches the edge: the SVG rasterized (rsvg-convert, 2x) has a blank margin on all four sides,
           so no clef, label, ledger line or bracket is cut off.
  P-STEM   two voices on one staff: the first voice's stems up, the second's down (studio engrave.stem_problems).
  P-SOUND  plates marked ♪ or "tap" in plates.md have <id>.json with note rows [id, on_ms, off_ms, midi, staff] whose ids are
           note ids in the SVG, and a non-empty <id>.ogg; plates without ♪ have neither.
  P-AUDIO  each sounded plate's .ogg is not silent, lasts its note list's length plus the synth's tail (within 15%),
           and matches its note list: every onset in the list has an attack in the audio (a spectral-flux peak of at
           least 40% of the plate's 99th percentile within -40..+90 ms), and every note's pitch is in the audio around its onset (a spectral peak within 40 cents of
           its fundamental or its octave, at least 6% of the strongest peak in that window and 12 dB over the window's
           median). Sound-only rows (or-, harm-) and the second note of a tie are skipped for onsets.
  P-TAP    plates marked "tap" have a tap sprite (<id>.tap.ogg, "tap" in <id>.json; plates_tap.py, studio 2026-12-01):
           made from the current note rows, every drawn note in it, exactly one attack per event, at most -60 dBFS in
           each gap, attacks as loud as the plate's (median within 1.5 dB). English only, like P-AUDIO.
  P-SIZE   the folder stays under 4.7 MB.

PLATES_DIR overrides the plates folder (fail-first tests on a copy).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "course" / "content" / "reading" / "basics"
D = Path(os.environ.get("PLATES_DIR", B / "plates"))
STUDIO = Path(os.environ.get("STUDIO", ROOT / "studio"))
SIZE_CAP = 4_700_000   # P-SIZE (4_000_000 until the Lesson 0 plates, 4_300_000 until the tap sprites; both 2026-12-01)
SOUND_ONLY = ("or-", "harm-")   # plates_marks.py: ornament expansions, lead-sheet chords
sys.path.insert(0, str(STUDIO / "src"))


def plate_specs():
    """{id: has_sound} from plates.md: a plate is a paragraph starting **p-id**; ♪ in that paragraph = sound."""
    out = {}
    for para in re.split(r"\n\s*\n", (B / "plates.md").read_text()):
        m = re.match(r"\*\*(p-[\w-]+)\*\*", para.strip())
        if m:
            out[m.group(1)] = "♪" in para or bool(re.search(r"\btap\b", para))   # tap a note = sound + timings
    return out


def edge_margins(svg_path: Path, tmp: Path) -> tuple[int, int, int, int, int, int] | None:
    """(left, top, right, bottom, width, height) blank margins in px of the 2x raster; None if tools are missing."""
    rsvg, conv = shutil.which("rsvg-convert"), shutil.which("convert")
    if not rsvg or not conv:
        return None
    flat = tmp / (svg_path.stem + ".svg")
    flat.write_text(svg_path.read_text().replace("currentColor", "black"))
    png = tmp / (svg_path.stem + ".png")
    subprocess.run([rsvg, "-z", "2", "-b", "white", str(flat), "-o", str(png)], check=True)
    geo = subprocess.run([conv, str(png), "-fuzz", "8%", "-format", "%@ %w %h", "info:"], capture_output=True,
                         text=True, check=True).stdout.split()
    m = re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)", geo[0])
    w, h = int(geo[1]), int(geo[2])
    tw, th, x, y = map(int, m.groups())
    return x, y, w - (x + tw), h - (y + th), w, h


SR = 22050
TAIL_S = 1.2   # plates.py synthesizes with tail_s=1.2


def decode(path: Path):
    import numpy as np
    raw = subprocess.run([shutil.which("ffmpeg"), "-hide_banner", "-loglevel", "error", "-i", str(path), "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def audio_findings(pid: str, ogg: Path, info: dict) -> list[str]:
    """P-AUDIO for one plate: silence, length, onsets, pitches."""
    import numpy as np
    fs = []
    x = decode(ogg)
    if x.size == 0 or float(np.sqrt(np.mean(x ** 2))) < 1e-3:
        return [f"P-AUDIO {pid}: silent (RMS {float(np.sqrt(np.mean(x ** 2))) if x.size else 0:.5f})"]
    dur = x.size / SR
    want = info.get("duration_ms", 0) / 1000 + TAIL_S
    if not 0.85 * want <= dur <= 1.15 * want:
        fs.append(f"P-AUDIO {pid}: {dur:.2f} s long, want about {want:.2f} s (notes + tail)")
    rows = [r for r in info.get("notes", []) if not str(r[0]).startswith(SOUND_ONLY)]
    # spectral flux in 10 ms hops
    hop, win = int(0.01 * SR), 1024
    w = np.hanning(win)
    frames = [np.abs(np.fft.rfft(w * x[i:i + win])) for i in range(0, max(1, x.size - win), hop)]
    mags = np.array(frames)
    flux = np.concatenate([[0.0], np.maximum(mags[1:] - mags[:-1], 0).sum(axis=1)])
    # an attack is a flux peak of at least 40% of the plate's 99th-percentile flux: measured on 6 plates, real onsets
    # (pp included) reach 0.87-2.2 of it, a sustained note 300 ms after its onset at most 0.30
    floor = max(4 * float(np.median(flux)), 0.4 * float(np.percentile(flux, 99))) + 1e-9
    ends = {(r[3], r[2]) for r in rows}
    seen = set()
    for r in rows:
        on = r[1] / 1000
        if (r[3], r[1]) in ends or round(on, 2) in seen:   # a tied continuation, or an onset already checked
            continue
        seen.add(round(on, 2))
        a, z = max(0, int((on - 0.04) / 0.01)), min(len(flux), int((on + 0.09) / 0.01) + 1)
        if a >= z or flux[a:z].max() < floor:
            fs.append(f"P-AUDIO {pid}: no attack near {on:.2f} s ({r[0]}, midi {r[3]})")
    # pitch: a peak at the fundamental or its octave, near the onset
    n = 8192
    freqs = np.fft.rfftfreq(n, 1 / SR)
    for r in rows:
        on, off = r[1] / 1000, r[2] / 1000
        a = int((on + 0.03) * SR)
        z = int(min(off, on + 0.35) * SR)
        if z - a < 1024:
            z = a + 1024
        seg = x[a:z]
        if seg.size < 512:
            fs.append(f"P-AUDIO {pid}: {r[0]} at {on:.2f} s is past the end of the audio")
            continue
        spec = np.abs(np.fft.rfft(np.hanning(seg.size) * seg, n))
        top, med = float(spec.max()) + 1e-12, float(np.median(spec)) + 1e-12
        f0 = 440.0 * 2 ** ((r[3] - 69) / 12)
        ok = False
        for f in (f0, 2 * f0):
            lo, hi = f * 2 ** (-40 / 1200), f * 2 ** (40 / 1200)
            band = spec[(freqs >= lo) & (freqs <= hi)]
            if band.size and band.max() >= 0.06 * top and band.max() >= 4 * med:
                ok = True
                break
        if not ok:
            fs.append(f"P-AUDIO {pid}: pitch of {r[0]} (midi {r[3]}) not found near {on:.2f} s")
    return fs


def main(argv):
    lang = argv[argv.index("--lang") + 1] if "--lang" in argv else "en"
    sfx = "" if lang == "en" else f".{lang}"
    fs = []
    specs = plate_specs()
    for pid in specs:
        if not (D / f"{pid}{sfx}.svg").exists():
            fs.append(f"P-COVER {pid}: no {pid}{sfx}.svg")
    used = set(re.findall(r"\{\{plate\s+(p-[\w-]+)", re.sub(r"<!--.*?-->", "", (B / "text.md").read_text(), flags=re.S)))
    for les in sorted((ROOT / "course" / "content" / "reading").glob("[0-9]-*/text.md")):
        for m in re.finditer(r"<!--\s*plate:\s*([^>]*?)\s*-->", les.read_text()):
            used |= {x.strip() for x in m.group(1).split(",") if x.strip()}
    for pid in sorted(used - set(specs)):
        fs.append(f"P-COVER {pid}: used on a page but not in plates.md")
    try:
        from studio.engrave import stem_problems
    except Exception as e:  # noqa: BLE001
        stem_problems = None
        fs.append(f"P-STEM cannot import studio.engrave ({e}); set STUDIO")
    total = 0
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmpd:
        tmp = Path(tmpd)
        for pid, sound in specs.items():
            f = D / f"{pid}{sfx}.svg"
            if not f.exists():
                continue
            svg = f.read_text()
            try:
                root = ET.fromstring(svg)
            except ET.ParseError as e:
                fs.append(f"P-SVG {pid}: does not parse ({e})")
                continue
            if root.get("data-plate") != pid:
                fs.append(f"P-SVG {pid}: data-plate is {root.get('data-plate')!r}")
            vb = (root.get("viewBox") or "").split()
            if len(vb) != 4 or root.get("width") != vb[2] or root.get("height") != vb[3]:
                fs.append(f"P-SVG {pid}: width/height {root.get('width')}x{root.get('height')} != viewBox {vb[2:]}")
            elif float(vb[2]) > 900:
                fs.append(f"P-SVG {pid}: {vb[2]} units wide (> 900)")
            if root.get("color") != "currentColor":
                fs.append(f"P-SVG {pid}: root colour is {root.get('color')!r}, not currentColor")
            if re.search(r'(fill|stroke)(="|\s*:\s*)(black|#000(000)?|white|#fff(fff)?)\b', svg):
                fs.append(f"P-SVG {pid}: a black or white colour is baked in (it would vanish in one theme)")
            # the basics page inlines every plate: an id not starting with the plate's own id would repeat (course-review)
            unscoped = sorted({i for i in re.findall(r'(?<![\w:])(?:data-)?id="([^"]+)"', svg) if not i.startswith(f"{pid}-")})
            if unscoped:
                fs.append(f"P-SVG {pid}: ids not scoped by the plate id (they repeat across plates): {unscoped[:4]}")
            all_ids = re.findall(r'(?<![\w:-])id="([^"]+)"', svg) + re.findall(r'data-id="([^"]+)"', svg)
            twice = sorted({i for i in all_ids if all_ids.count(i) > 1})
            if twice:   # a composite plate (two engravings) must give each half its own ids
                fs.append(f"P-SVG {pid}: ids repeated inside the plate: {twice[:3]}")
            known = set(all_ids)
            lost = sorted({r for v in re.findall(r'data-related="([^"]+)"', svg) for r in re.findall(r"#([\w-]+)", v)
                           if r not in known})
            if lost:
                fs.append(f"P-SVG {pid}: data-related points at ids the plate does not have: {lost[:3]}")
            if 'class="labelAttr"' in svg:
                fs.append(f"P-SVG {pid}: Verovio's <title class=\"labelAttr\"> left in (a stray hover tooltip)")
            have = set(re.findall(r'(?<![\w:-])id="([^"]+)"', svg))
            css = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", svg, flags=re.S))
            dead = sorted({s for s in re.findall(r"#([A-Za-z][\w-]*)", css) if s not in have})
            if dead:   # a style rule whose id is gone styles nothing (no stroke colour, placeholders shown)
                fs.append(f"P-SVG {pid}: <style> selects ids the plate does not have: {dead[:3]}")
            mg = edge_margins(f, tmp)
            if mg is None:
                fs.append("P-CLIP rsvg-convert or convert missing: clipping not checked")
            elif min(mg[:4]) < 2:
                fs.append(f"P-CLIP {pid}: content touches the edge (margins l/t/r/b px at 2x: {mg[:4]})")
            if stem_problems:
                sp = stem_problems(svg)
                if sp["layer1_down"] or sp["layer2_up"]:
                    fs.append(f"P-STEM {pid}: two-voice stems the wrong way: {sp['where']}")
            jf, of = D / f"{pid}.json", D / f"{pid}.ogg"
            if sound:
                if not jf.exists() or not of.exists() or of.stat().st_size == 0:
                    fs.append(f"P-SOUND {pid}: marked ♪/tap but {pid}.json/.ogg missing")
                else:
                    info = json.loads(jf.read_text())
                    ids = set(re.findall(r'data-id="([^"]+)" data-class="note"', svg))
                    rows = info.get("notes", [])
                    if not rows:
                        fs.append(f"P-SOUND {pid}: no note rows")
                    # sound-only rows (a played ornament's extra notes, a lead sheet's chords) carry ids with these
                    # prefixes; every other row must be a drawn note, so Play can light it and tap can find it
                    bad = [r[0] for r in rows if r[0] not in ids
                           and not r[0].removeprefix(f"{pid}-").startswith(SOUND_ONLY)]   # ids are scoped by plate
                    if lang == "en" and shutil.which("ffmpeg"):
                        fs += audio_findings(pid, of, info)
                    if bad:
                        fs.append(f"P-SOUND {pid}: note ids not in the SVG: {bad[:4]}")
            elif lang == "en" and (jf.exists() or of.exists()):
                fs.append(f"P-SOUND {pid}: has sound files but plates.md marks neither ♪ nor tap")
    if lang == "en" and shutil.which("ffmpeg"):   # P-TAP: each tapped note alone (the owner heard two at once)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import plates_tap
        for pid in plates_tap.tap_plates():
            if pid in specs:
                fs += plates_tap.check(pid)
    for p in D.iterdir():
        total += p.stat().st_size
    # 4.3 MB since 2026-12-01 (director): the Reading Lesson 0 plates (p-pulse, p-staff-graph, p-line-space, about
    # 110 KB) live here too, and the basics page, which this cap keeps light, inlines only the plates it names.
    # 4.7 MB since 2026-12-01 (director, option a): the tap sprites (<id>.tap.ogg, 14 plates, 489 KB at 24k mono opus).
    # A tap should sound like Play, so the sprites keep the plates' quality instead of a lower bitrate; a page ships
    # the mp3 of only the plates it shows
    if total > SIZE_CAP:
        fs.append(f"P-SIZE plates folder is {total / 1e6:.2f} MB (> {SIZE_CAP / 1e6:g} MB)")
    for f in fs:
        print("  " + f)
    print(f"check-plates ({lang}): {len(specs)} plates in plates.md, {len(fs)} findings, folder {total / 1e6:.2f} MB")
    return 1 if fs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
