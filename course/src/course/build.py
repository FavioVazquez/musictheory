"""Build a course chapter as a static page: course/out/<chapter>/index.html plus its files (relative links only).

Inputs, all under course/:
  content/<chapter>/page.html     the page body, with {{PLACEHOLDERS}} filled here
  content/<chapter>/chapter.json  tracks, cues, instruments, meanwhile, sources (data for course.js)
  assets/SOURCES.csv              provenance of every media file (id, file, ..., sha256)
  assets/raw/...                  downloaded originals (git-ignored), work/... rendered audio and scores
  src/web/                        course.css, course.js; fonts come from the studio's web folder

    uv run --project course python -m course.build ragtime-to-jazz
"""
from __future__ import annotations

import csv
import os
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

COURSE = Path(__file__).resolve().parents[2]
REPO = COURSE.parent
WEB = COURSE / "src" / "web"
OUT = Path(os.environ.get("COURSE_OUT") or COURSE / "out")   # drafts can build elsewhere (COURSE_OUT=work/draft-out)
STUDIO_FONTS = REPO / "studio" / "src" / "studio" / "web" / "fonts"


PUBLISHABLE = {"PD", "PDM", "CC0", "CC-BY", "CC-BY-SA", "OAL"}   # OAL: EFF Open Audio License 1.0, BY-SA-class (director ruling 2026-11-26)
TAGGED = {"OAL"}   # licence classes whose attribution travels in the file's own tags: carry_tags on every MP3 cut from them



# chapter.json fields for the build's own checks (check-gate reads chapter.json; loud.py and the quiet-note read them
# here): never shipped (design, gate on 022400b, 2026-11-27; Q-PROCESS fails on any of them in data.js or a spec)
INTERNAL = ("gate_exception", "loudness_exception")


def public(x):
    """x without the INTERNAL fields, at any depth."""
    if isinstance(x, dict):
        return {k: public(v) for k, v in x.items() if k not in INTERNAL}
    if isinstance(x, list):
        return [public(v) for v in x]
    return x

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sources_csv():
    with open(COURSE / "assets" / "SOURCES.csv", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def peaks(path: Path, n=1600):
    """Min/max pairs of the decoded audio, n columns, rounded (for the waveform)."""
    tmp = path.with_suffix(".peaks.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", "8000", str(tmp)], check=True)
    x, _ = sf.read(tmp)
    tmp.unlink()
    x = x / (np.abs(x).max() + 1e-9)
    cols = np.array_split(x, n)
    out = []
    for c in cols:
        out += [round(float(c.min()), 3), round(float(c.max()), 3)]
    return out, len(x) / 8000


from .loud import LUFS_TARGET, check as check_loudness_files, encode_matched, music_onset  # noqa: E402


def encode_excerpt(src: Path, dst: Path, start=0.0, end=None, br="128k", fade=True):
    """Cut [start, end] from src, mono 44.1 kHz, fade the end of an excerpt, then match loudness by plain gain (no
    compression, no de-noising) to LUFS_TARGET with the true peak at or below TP_MAX. Returns (gain_db, peak_limited).
    The raw download is never changed."""
    tmp = dst.with_suffix(".tmp.wav")
    args = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.3f}"]
    if end:
        args += ["-to", f"{end:.3f}"]
    args += ["-i", str(src), "-ac", "1", "-ar", "44100"]
    if fade and end:
        args += ["-af", f"afade=t=out:st={max(0, end - start - 1.5):.3f}:d=1.5"]
    subprocess.run(args + [str(tmp)], check=True)
    r = encode_matched(tmp, dst, br)
    tmp.unlink()
    return r


def carry_tags(src: Path, dst: Path):
    """Copy the source file's own tags (Ogg Vorbis comments live on the audio stream) into dst's ID3v2.4 tag unchanged:
    nothing added (bit-exact: no encoder tag), nothing dropped, the audio frames copied as they are. For a licence that
    asks for attribution in the file itself (EFF Open Audio License, class TAGGED below): every MP3 the build cuts from
    such a source, track or explorer clip. check-tags.py compares the result with the source."""
    tmp = dst.with_suffix(".tags.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(dst), "-i", str(src), "-map", "0:a",
                    "-map_metadata", "1:s:a:0", "-c", "copy", "-id3v2_version", "4", "-write_id3v1", "0",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", str(tmp)], check=True)
    tmp.replace(dst)


from .page import assemble_page, build_index, check_links, course_index, finish_page, in_build  # noqa: E402  (presentation)
from .tokens import Tokens  # noqa: E402  (teaching tokens in text.md)
from . import processed  # noqa: E402  (processed recordings: the tag shown where they play)
from . import i18n  # noqa: E402
from .i18n import T  # noqa: E402  (the chrome strings, i18n/ui-en.json and ui-<lang>.json)

LANG = os.environ.get("COURSE_LANG", "en")   # the language of the chrome the build writes


HEAR_RX = re.compile(r"\{\{hear\s+([^\s|}]+)(?:\s+([\d.]+)-([\d.]+))?\s*\|([^}]*)\}\}")


def reading_minutes(text, track_s, demo_s):
    """Minutes a chapter takes (course review A10): each hear button's clip (its span, or the whole track or demo it
    plays; a borrowed whole record counts 30 s), plus the words a reader sees at 200 a minute; rounded to 5, at least 5."""
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    secs = 0.0
    for m in HEAR_RX.finditer(text):
        src, a, b = m.group(1), m.group(2), m.group(3)
        secs += (float(b) - float(a)) if a else (track_s.get(src) or demo_s.get(src.removeprefix("demo-")) or 30)
    words = re.sub(r"\{\{\w+\s[^|}]*\|?", " ", text)                       # a token's head; its label stays
    words = re.sub(r"\[\[[^\]]*\]\]|img:[\w-]+|^@@.*$|[#*_>|]|\}\}", " ", words, flags=re.M)
    n = len(re.findall(r"[A-Za-z0-9][\w'’-]*", words))
    return max(5, int(round((n / 200 + secs / 60) / 5) * 5))


def read_ch(dj):
    """window.CH from a built data.js (its first line; window.UI follows on the second)."""
    return json.loads(dj.read_text().split("\n", 1)[0].removeprefix("window.CH=").rstrip(";"))


def ui_strings():
    """window.UI for course.js: every key it reads through t('key', ...), in LANG (placeholders left for the script)."""
    keys = dict.fromkeys(re.findall(r"\bt\('([\w.]+)'", (WEB / "course.js").read_text()))
    return {k: T(k, LANG) for k in keys}


def main():
    if sys.argv[1:2] == ["--index"]:
        # the Reading music track (director 2026-11-29), behind one flag: content/course.json "reading": true. Off, no
        # page, door or link of it is built (release scrubs listen/reading/ and listen/reading-*/ when off)
        if course_index().get("reading"):
            from . import reading as _rd   # the reading lane's builder (src/course/reading.py)
            _rd.build_track(OUT, LANG)
        r = build_index()
        from . import glossary as _gl      # the course glossary, beside the hub (course review A6)
        print("wrote", _gl.write_page(OUT, LANG))
        return r
    if sys.argv[1:2] == ["--all"]:
        for c in course_index()["chapters"]:
            if (COURSE / "content" / c["slug"] / "chapter.json").exists():
                subprocess.run([sys.executable, "-m", "course.build", c["slug"]], check=True, cwd=COURSE,
                               env=dict(os.environ, PYTHONPATH=str(COURSE / "src")))
        return build_index()
    chapter = sys.argv[1] if len(sys.argv) > 1 else "ragtime-to-jazz"
    # H1 (Reading music, Route A): a page's content may come from another folder (COURSE_CONTENT, relative to course/),
    # e.g. the reading lane's generated work/reading-content/; ch:SLUG/TRACK refs still read the chapters in content/
    src = (COURSE / os.environ["COURSE_CONTENT"] if os.environ.get("COURSE_CONTENT") else COURSE / "content") / chapter
    out = OUT / chapter
    if out.exists():
        shutil.rmtree(out)
    (out / "media").mkdir(parents=True)
    data = json.loads((src / "chapter.json").read_text())
    # H3: Meanwhile is optional (a lesson has none): no lanes, no section, no cards
    for k, v in (("meanwhile", []), ("meanwhile_lanes", []), ("meanwhile_from", None), ("meanwhile_to", None)):
        data.setdefault(k, v)
    if LANG != "en":      # the chapter in the page's language: every translated string put back by its key (i18n.py)
        data = i18n.localize(data, i18n.load(LANG, chapter))
    check_era_line(data)
    span = data.get("page", {}).get("span")
    if data.get("number") == 0 and "era" not in data:
        data["era"] = 0          # design spec 3.8: the prelude era, a 19th-century book page (tokens.css [data-era="0"])
    if span and data.get("number") not in (0, 13) and "era" not in data:
        y = span[0]
        data["era"] = 1 if y <= 1650 else 2 if y <= 1750 else 3 if y <= 1820 else 4 if y <= 1880 else 5
    srcs = sources_csv()
    if LANG != "en":   # the credits a reader reads in the page's language: SOURCES' title, creator, date and licence by row id
        tr = i18n.load(LANG, "sources")   # i18n/<lang>/sources.<lang>.json, "<id>.<field>"; names and licence names kept
        srcs = {k: {**r, **{f: tr[f"{k}.{f}"] for f in ("title", "creator", "date", "licence") if tr.get(f"{k}.{f}")}}
                for k, r in srcs.items()}

    mods = Path(os.environ.get("STUDIO_MODULES", COURSE / "work" / "modules" / "studio-modules"))
    if not (mods / "modules.js").exists():
        raise SystemExit(f"studio modules not found at {mods}: run `uv run studio modules --out course/work/modules` "
                         "in studio/ (or set STUDIO_MODULES)")
    # the practice bundle is loaded only from the hub's copy (the basics page, ../../studio-modules/): never per page
    shutil.copytree(mods, out / "studio-modules", ignore=shutil.ignore_patterns("SPEC.md", "practice*"))
    shutil.copy(WEB / "course.css", out / "course.css")
    shutil.copy(WEB / "course.js", out / "course.js")

    prov = {}   # media file name -> (parent SOURCES ids, how it was made); every media file the page ships needs one

    def note(name, parents, how):
        prov[name] = (list(parents), how)

    def media(sid, suffix=None):
        """Copy (or encode) one SOURCES.csv item into media/ and return its relative URL."""
        r = srcs[sid]
        if r.get("licence_class") not in PUBLISHABLE:
            raise SystemExit(f"{sid}: licence {r.get('licence')!r} is not publishable")
        raw = COURSE / r["local_path"]
        if not raw.exists():
            raise SystemExit(f"missing {raw} for {sid}")
        if r.get("sha256") and r["sha256"] != sha256(raw):
            raise SystemExit(f"sha256 mismatch for {sid}: {raw}")
        p = COURSE / r["web_path"] if r.get("web_path") else raw
        name = sid + (suffix or p.suffix.lower())
        dst = out / "media" / name
        if not dst.exists():
            shutil.copy(p, dst)
        note(name, [sid], "web-sized copy" if r.get("web_path") else "copy")
        return f"media/{name}"

    # ---- tracks: excerpt + peaks; score sync from align.py output ----
    tracks = []
    score_svgs = {}     # track id -> its engraving's SVG text, for the highlights' excerpts (tokens.py, excerpt.py)
    loud = {}   # media file -> peak-limited? (loudness matched by plain gain in encode_excerpt)
    for t in data["tracks"]:
        r = srcs[t["source"]]
        if r.get("licence_class") not in PUBLISHABLE:
            raise SystemExit(f"{t['source']}: licence not publishable")
        start, end = t.get("start", 0.0), t.get("end")
        dst = out / "media" / f"{t['id']}.mp3"
        if t.get("render"):
            # our own render of an open score (studio render --assets): its audio, engraving and note timing,
            # so the score is synced exactly; `source` is the score's SOURCES row (content/SCHEMA.md)
            rdir = COURSE / t["render"] / "index"
            raw = rdir / "audio-0.ogg"
            if not raw.exists() and (rdir / "audio-0.mp3").exists():   # a studio render may come as MP3 (reading track)
                raw = rdir / "audio-0.mp3"
            if not raw.exists():
                raise SystemExit(f"render not found: {raw} (see content/SCHEMA.md, 'Rendered tracks')")
            nj = json.loads((rdir / "notes.json").read_text())
            t = dict(t, score=dict(t.get("score") or {}, svg=str((rdir / "score.svg").relative_to(COURSE)),
                                   source=t["source"], label=(t.get("score") or {}).get("label", T("guide.score_label_default", LANG)),
                                   _sync={"notes": [[n[0], n[1] / 1000, n[2] / 1000, n[3], n[4]] for n in nj["notes"]],
                                          "measures": [[m[0], m[1], m[2] / 1000] for m in nj["measures"]]}))
            g, lim = encode_excerpt(raw, dst, start, end, br="96k", fade=bool(end))
            loud[dst.name] = t.get("loudness_exception") if lim and t.get("loudness_exception") else lim
            note(dst.name, [t["source"]], f"render of the score (studio renderer, General MIDI sounds from MuseScore_General); gain {g:+.1f} dB to {LUFS_TARGET:g} LUFS")
        else:
            raw = COURSE / r["local_path"]
            if r.get("sha256") and r["sha256"] != sha256(raw):
                raise SystemExit(f"sha256 mismatch for {t['source']}")
            g, lim = encode_excerpt(raw, dst, start, end, br="96k", fade=bool(end))
            loud[dst.name] = t.get("loudness_exception") if lim and t.get("loudness_exception") else lim
            tagged = r.get("licence_class") in TAGGED
            if tagged:
                carry_tags(raw, dst)
            note(dst.name, [t["source"]], ("MP3 transcode" if not end else "MP3 excerpt") + f"; gain {g:+.1f} dB to {LUFS_TARGET:g} LUFS"
                 + (" (peak-limited)" if lim else "") + ("; the source's tags carried to ID3 unchanged" if tagged else ""))
        pk, dur = peaks(dst)
        tt = {k: v for k, v in t.items() if k not in ("source", "start", "end", "score", "render")}
        if (tt.get("quiz") or {}).get("held"):   # a quiz held while its times are disputed is not shipped (content/SCHEMA.md)
            del tt["quiz"]
        if tt.get("quiz") and start and "targets" in tt["quiz"]:
            tt["quiz"] = dict(tt["quiz"], targets=[round(x - start * 1000) for x in tt["quiz"]["targets"]])
        tt.update(file=f"media/{dst.name}", peaks=pk, duration=round(dur, 3))
        shift = -start
        for s in tt["sections"]:
            s["t0"] = round(max(0, s["t0"] + shift), 3)
            s["t1"] = round(min(dur, s["t1"] + shift), 3)
        for c in tt["cues"]:
            c["t"] = round(max(0, c["t"] + shift), 3)
        if t.get("score"):
            sc = t["score"]
            sync = sc.get("_sync") or json.loads((COURSE / sc["sync"]).read_text())
            svg = (COURSE / sc["svg"]).read_text()
            score_svgs[t["id"]] = svg      # the score in place: each highlight's excerpt is cropped from it (excerpt.py)
            svg_name = f"{t['id']}-score.svg"
            (out / "media" / (svg_name + ".js")).write_text(
                # registered under its build key and under the src it was loaded by, minus ".js" (the key the kit looks up): a
                # Spanish page loads the English tree's wrapper by ../../../listen/<slug>/media/... (Q-SCORELOAD, 2026-11-28)
                "(function(k,v){var w=window.__score=window.__score||{},c=document.currentScript,a=c&&c.getAttribute('src');"
                "w[k]=v;if(a)w[a.replace(/\\.js$/,'')]=v;})(" + json.dumps(f"media/{svg_name}") + "," + json.dumps(svg) + ");")
            prov[svg_name + ".js"] = ([sc["source"]], "engraved score, rendered by the studio (Verovio)")
            # the shipped wrapper's name (release 2026-11-29: a plain -score.svg does not ship; Q-SCOREJS)
            tt["score"] = {"svg": f"media/{svg_name}.js", "label": sc["label"],
                           "keys": [[max(0, round(k[0] + shift * 1000)), k[1], k[2]] for k in sc.get("keys", [])],
                           "notes": [[n[0], round(n[1] + shift, 3), round(n[2] + shift, 3), n[3], n[4]] for n in sync["notes"]],
                           "measures": [[m[0], m[1], round(m[2] + shift, 3)] for m in sync["measures"]]}
        tracks.append(tt)

    # ---- band (instrument explorer), demos ----
    band = data.get("band")
    insts, band_data, ens = [], None, None
    if band:
        ens = load_ensemble(src / band.get("ensemble", "ensemble.py"))
        # The studio InstrumentExplorer plays from per-key samples (`studio instrument-samples --spec
        # out/<chapter>/specs/explorer.json --out course/work/<chapter>/samples-mp3`, scripts/chapter-assets.sh).
        samples = Path(os.environ.get("COURSE_SAMPLES", COURSE / "work" / chapter / "samples-mp3"))
        if (samples / "index.js").exists():
            if any(p.name != "index.js" for p in samples.rglob("*.js")):
                raise SystemExit(f"{samples} holds sample scripts (.js): the public build ships .mp3 samples only (no --js)")
            shutil.copytree(samples, out / "samples")
        elif os.environ.get("COURSE_DRAFT") != "1":
            raise SystemExit(f"explorer samples not found at {samples}: run scripts/chapter-assets.sh {chapter}")
    for inst in (band or {}).get("instruments", []):
        i2 = dict(inst)
        if inst.get("range"):
            i2["low"], i2["high"] = inst["range"]
        if inst.get("range_cite"):
            i2["more"] = f'{inst.get("more", "")} {T("explorer.range", LANG, range_text=inst.get("range_text", ""))}[[{inst["range_cite"]}]]'
        if inst.get("real"):
            rr = inst["real"]
            raw = COURSE / srcs[rr["source"]]["local_path"]
            if srcs[rr["source"]]["sha256"] != sha256(raw):
                raise SystemExit(f"sha256 mismatch for {rr['source']}")
            dst = out / "media" / f"real-{inst['id']}.mp3"
            g, lim = encode_excerpt(raw, dst, rr["start"], rr["end"], br="96k")
            loud[dst.name] = rr.get("loudness_exception") if lim and rr.get("loudness_exception") else lim   # as tracks do
            tagged = srcs[rr["source"]].get("licence_class") in TAGGED
            if tagged:
                carry_tags(raw, dst)
            note(dst.name, [rr["source"]], f"MP3 excerpt {rr['start']}-{rr['end']} s; gain {g:+.1f} dB to {LUFS_TARGET:g} LUFS"
                 + (" (peak-limited)" if lim else "") + ("; the source's tags carried to ID3 unchanged" if tagged else ""))
            # Q-PROCTAG: a processed clip says so first, before the clamp
            i2["real"] = {"file": f"media/{dst.name}", "label": processed.lead(rr["source"], rr["label"], LANG), "source": rr["source"]}
        insts.append(i2)
    if band:
        # words in the chord row (not chord symbols, which stay as written) come from the chrome strings
        chord_words = {"Whole-tone": "explorer.chord_whole_tone", "Black keys": "explorer.chord_black_keys"}
        # a chord symbol shows its flat or sharp as the sign (Bb7 -> B♭7; design minor on 783d462: the site writes ♭ elsewhere);
        # the ensemble file keeps its ASCII names, and the audio was rendered before this
        sym = lambda c: re.sub(r"^([A-G])b(?=\d|m|M|$|/)", "\\1♭", re.sub(r"^([A-G])#", "\\1♯", c))
        ens["chords"] = [T(chord_words[c], LANG) if c in chord_words else sym(c) for c in ens["chords"]]
        band_data = {"chords": ens["chords"], "bar_seconds": ens["bar_ms"] / 1000,
                     "loop_seconds": round(ens["bars"] * ens["bar_ms"] / 1000, 4), "presets": band["presets"],
                     "instruments": insts}
        # each chord's job in the grid (course review A4, studio d911c06): codes in chapter.json, words from the chrome
        jobs = band.get("chord_jobs") or []
        if jobs and len(jobs) != len(ens["chords"]):
            raise SystemExit(f"{chapter}: band.chord_jobs has {len(jobs)} entries for {len(ens['chords'])} chords")
        band_data["chord_jobs"] = [T(f"explorer.job.{j}", LANG) if j else "" for j in jobs]
    demos = {}
    if data.get("demos"):
        from .demos import render_chapter
        dj = render_chapter(chapter, soundfont(), COURSE / "work" / chapter / "demos")
        for k, v in dj.items():
            if k == "_key":
                continue
            shutil.copy(COURSE / "work" / chapter / "demos" / v["file"], out / "media" / v["file"])
            note(v["file"], [], "render: concept demo written for the course, General MIDI sounds"
                 + (f"; gain {v['gain_db']:+.1f} dB to {LUFS_TARGET:g} LUFS" if "gain_db" in v else ""))
            loud[v["file"]] = v.get("peak_limited", False)
            demos[k] = dict({a: b for a, b in v.items() if a not in ("gain_db", "peak_limited")}, file=f"media/{v['file']}")
        # the render cache keeps the English labels; a variant's label is the page's own (the localized chapter data)
        names = {pv["name"]: pv.get("label") for dm in data["demos"] for pv in dm.get("pair", []) if pv.get("name")}
        for k in demos:
            if names.get(k):
                demos[k]["label"] = names[k]

    # ---- meanwhile images, instrument and figure images ----
    mw = []
    for m in data["meanwhile"]:
        m2 = dict(m)
        if m.get("img"):
            m2["img"] = media(m["img"])
            r = srcs[m["img"]]
            # the picture band by the file's shape (design spec 2026-11-30-spec-meanwhile-crop.md): h/w >= 1.45 shows the
            # whole page on a mat ("page"), 1.05 < h/w < 1.45 is held 30 % from the top ("tall"); a content fit/y wins
            if not m.get("fit"):
                from PIL import Image
                with Image.open(COURSE / (r.get("web_path") or r["local_path"])) as im:
                    w_, h_ = im.size
                k_ = h_ / w_
                if k_ >= 1.45:
                    m2["fit"] = "page"
                elif k_ > 1.05:
                    m2["fit"] = "tall"
            if r.get("licence_class") in ("CC-BY", "CC-BY-SA"):   # attribution licences: credit beside the image
                lic = re.search(r"CC BY(?:-SA)? \d\.\d", r["licence"])
                # design CH10-C: credits live outside the card's clamped paragraph (course.js draws m.credit after it)
                m2.setdefault("credit", []).append(T("credit.image", LANG, creator=html.escape(r["creator"]),
                                                     licence=lic.group(0) if lic else html.escape(r["licence"])))
        if m.get("real"):   # one clip cut from a declared media source (not a track), under the same checks as track clips
            rr = m2.pop("real")
            if m.get("hear"):
                raise SystemExit(f"meanwhile {m['id']}: a card plays one clip, from a track (hear) or a source (real), not both")
            r = srcs.get(rr.get("source"))
            if r is None:
                raise SystemExit(f"meanwhile {m['id']}: clip source {rr.get('source')!r} is not in SOURCES.csv")
            if r.get("licence_class") not in PUBLISHABLE or not r.get("licence", "").strip() or not r.get("creator", "").strip():
                raise SystemExit(f"meanwhile {m['id']}: clip source {rr['source']} needs a publishable licence and a creator")
            if not str(rr.get("label", "")).strip():
                raise SystemExit(f"meanwhile {m['id']}: clip needs a label")
            if not (3 <= rr["end"] - rr["start"] <= 15):
                raise SystemExit(f"meanwhile clip {m['id']} lasts {rr['end'] - rr['start']:.1f} s (3-15 s)")
            raw = COURSE / r["local_path"]
            if r["sha256"] != sha256(raw):
                raise SystemExit(f"sha256 mismatch for {rr['source']}")
            dst = out / "media" / f"mw-{m['id']}.mp3"
            g, lim = encode_excerpt(raw, dst, rr["start"], rr["end"], br="96k")
            loud[dst.name] = rr.get("loudness_exception") if lim and rr.get("loudness_exception") else lim
            tagged = r.get("licence_class") in TAGGED
            if tagged:
                carry_tags(raw, dst)
            note(dst.name, [rr["source"]], f"MP3 excerpt {rr['start']}-{rr['end']} s; gain {g:+.1f} dB to {LUFS_TARGET:g} LUFS"
                 + (" (peak-limited)" if lim else "") + ("; the source's tags carried to ID3 unchanged" if tagged else ""))
            m2["clip"] = {"src": f"media/{dst.name}", "t0": 0.0, "t1": round(rr["end"] - rr["start"], 3), "label": rr["label"]}
            lic = re.search(r"CC BY(?:-SA)? \d\.\d(?: [A-Z]{2}\b)?", r["licence"]) or re.search(r"CC0|Public domain", r["licence"])
            m2.setdefault("credit", []).append(T("credit.sound", LANG, creator=html.escape(r["creator"]),
                                                 licence=lic.group(0) if lic else html.escape(r["licence"])))
        mw.append(m2)

    text_md = (src / "text.md").read_text()
    loc_md = i18n.localize_text(text_md, i18n.load(LANG, chapter)) if LANG != "en" else text_md
    if LANG != "en" and chapter.startswith("reading-"):
        # a lesson's translation carries the English source-relative links (../4-keys/text.md, i18n-es 3c829e2) and this
        # second localize puts them back after reading.py turned them into page links: turn them again (pre-check on main
        # 899d44a: the Spanish lessons 5-7 linked ../4-keys/text.md, which is no page of the site)
        from . import reading as _rd
        loc_md = _rd.site_links(loc_md)
    blocks = md_blocks(loc_md)
    # a chapter's time (course review A10): every sound button's clip, plus the text read at 200 words a minute, rounded
    # to 5 minutes; from the English text, so both languages say the same
    data["minutes"] = reading_minutes((src / "text.md").read_text(),
                                      {t["id"]: t["duration"] for t in tracks}, {k: v.get("seconds", 0) for k, v in demos.items()})
    page = assemble_page(data, blocks)

    def img_tag(sid, alt, cls=""):
        return f'<img src="{media(sid)}" alt="{html.escape(alt)}" loading="lazy"{f" class={cls!r}" if cls else ""}>'

    page = re.sub(r"\{\{IMG:([\w-]+)\|([^}]*)\}\}", lambda mo: img_tag(mo.group(1), mo.group(2)), page)
    page = re.sub(r"\{\{SRC:([\w-]+)\}\}", lambda mo: media(mo.group(1)), page)

    tok = Tokens(tracks, demos, data.get("demos", []),
                 lambda b: f'<div class="prose">{md_html(blocks[b], img_tag)[0]}</div>', era=data.get("era"),
                 external=lambda slug, tid: external_track(out.parent, slug, tid, chapter),
                 external_full=lambda slug, tid: external_track_full(out.parent, slug, tid), score_svgs=score_svgs)

    plates = None
    if str(data.get("id", "")).startswith("reading-"):   # Reading music lessons: {{plate ID | caption}} (basics.py)
        from . import basics as _bs
        plates = _bs.lesson_hook(out, LANG, note)

    by_num = {c["number"]: c["slug"] for c in course_index()["chapters"]}

    for m2 in mw:          # design spec 3.7: a Meanwhile card that names a recording plays it (meanwhile[].hear)
        if m2.get("hear"):
            parts = m2.pop("hear").split()
            c = tok._clip("meanwhile", parts[0], parts[1] if len(parts) > 1 else None)
            if c and len(parts) > 1 and not (3 <= c[2] - c[1] <= 15):
                raise SystemExit(f"meanwhile clip {parts} lasts {c[2] - c[1]:.1f} s (3-15 s)")
            if c:
                m2["clip"] = {"src": c[0], "t0": c[1], "t1": c[2], "label": m2.pop("hear_label", T("common.hear_it", LANG))}
                if parts[0].startswith("ch:"):      # a borrowed record names its chapter on the card
                    slug, _, tid = parts[0][3:].partition("/")
                    m2["clip"]["from"] = (external_track(out.parent, slug, tid, chapter) or {}).get("from")

    def chapter_refs(h):
        """"chapter 8" in the prose links to chapter 8 when it is in this build (the link step of TEACHING.md); text
        inside tags and existing links is left alone. The word is borrowed.chapter_ref's ("capítulo" in Spanish), in
        either case, singular or plural."""
        parts, depth = re.split(r"(<[^>]+>)", h), 0
        w = T("borrowed.chapter_ref", LANG).split("{n}")[0].strip()
        ref = re.compile(rf"\b([{w[0].upper()}{w[0].lower()}]{re.escape(w[1:])}s? )(\d{{1,2}})\b")
        for i, p in enumerate(parts):
            if p.startswith("<"):
                depth += 1 if re.match(r"<a[\s>]", p) else -1 if p == "</a>" else 0
                continue
            if depth == 0:
                parts[i] = ref.sub(lambda m: (
                    f'<a class="ch-ref" href="../{by_num[int(m.group(2))]}/index.html">{m.group(1)}{m.group(2)}</a>'
                    if int(m.group(2)) in by_num and by_num[int(m.group(2))] != chapter and in_build(by_num[int(m.group(2))])
                    else m.group(0)), p)
        return "".join(parts)

    def md_place(mo):
        bid, _, variant = mo.group(1).partition("|")
        if bid not in blocks:
            raise SystemExit(f"text.md has no block {bid!r}")
        prose, figs = md_html(tok.extract(blocks[bid], bid), img_tag, pclass=variant or None)
        prose = chapter_refs(tok.restore(prose))
        if variant:
            return prose
        if figs:
            return f'<div class="two"><div class="prose">{prose}</div><div class="figs">{figs}</div></div>'
        return f'<div class="prose">{prose}</div>'

    page = re.sub(r"\{\{MD:([\w|-]+)\}\}", md_place, page)
    page = tok.restore(tok.extract(page, "page"))     # clips outside text.md blocks (What to hear next)


    # glossary
    page = page.replace("%%N_TERMS%%", str(len(data.get("glossary", []))))
    page = page.replace("{{GLOSSARY}}", "\n".join(f"<dt>{html.escape(g['term'])}</dt><dd>{g['html']}</dd>" for g in data.get("glossary", [])))
    # credits table: every media file the page uses
    used = (set(re.findall(r'media/([\w-]+)\.', page)) | {t["source"] for t in data["tracks"]}
            | {m["img"] for m in data["meanwhile"] if m.get("img")} | {m["real"]["source"] for m in data["meanwhile"] if m.get("real")}
            | {i["real"]["source"] for i in insts if i.get("real")}
            | {i["img"] for i in insts if i.get("img")} | {t["score"]["source"] for t in data["tracks"] if t.get("score")})
    rows = []
    for sid, r in srcs.items():
        if sid not in used:
            continue
        date = re.sub(r"(\b\d{4}(?:-\d{2}){1,2}\b|\b\d{4}-\d{4}\b|\b[A-Z]{1,3}-\d+(?:-\d+)?\b)", r'<span class="nw">\1</span>',
                      html.escape(r["date"]))    # dates and matrix numbers never split at their hyphens; the note around them wraps
        # hyphenated words, codes and initials ("H.-P. Haack": Q-WORDBREAK in Spanish) stay on one line
        keep = lambda t: re.sub(r"(\S*[\w.]-\w\S*)", lambda m: f'<span class="nw">{m.group(1)}</span>' if len(m.group(1)) <= 32 else m.group(1),
                                html.escape(t))   # hyphenated codes and names (C-12194-1, PD-old-100, Jean-Baptiste) stay whole
        rows.append(f'<tr><td>{ko(keep(r["title"]))}</td><td>{ko(keep(r["creator"]))}</td><td>{keep(r["date"])}</td>'
                    f'<td>{ko(keep(r["licence"]))}</td><td><a href="{html.escape(r["source_url"])}">{html.escape(_host(r["source_url"]))}</a></td></tr>')
    page = page.replace("{{CREDITS}}", "\n".join(rows))
    # citations: [[source-id,...]] -> numbers in order of first use (page top to bottom, then the player data)
    by_id = {x["id"]: x for x in data["sources"]}
    order = {}

    def cite(mo):
        nums = []
        for sid in mo.group(1).split(","):
            sid = sid.strip()
            if sid not in by_id:
                raise SystemExit(f"unknown source id {sid!r}")
            order.setdefault(sid, len(order) + 1)
            nums.append(order[sid])
        return '<sup class="c">' + ",".join(f'<a href="#src-{n}">{n}</a>' for n in nums) + "</sup>"

    rx = re.compile(r"\[\[([\w ,.-]+)\]\]")
    page = rx.sub(cite, page)
    for t in tracks:
        t["lede"] = rx.sub(cite, t.get("lede", ""))
        t["rec"] = ko(rx.sub(cite, t.get("rec", "")))
        for c in t["cues"]:
            c["text"] = rx.sub(cite, c["text"])
            if c.get("ask"):
                c["ask"] = rx.sub(cite, c["ask"])
    for i in (band_data or {}).get("instruments", []):
        i["role"] = rx.sub(cite, i["role"])
        i["more"] = rx.sub(cite, i.get("more", ""))
    for m in mw:
        m["text"] = rx.sub(cite, m["text"])
    for g in data.get("glossary", []):
        g["html"] = rx.sub(cite, g["html"])
    page = page.replace("{{SOURCES}}", "\n".join(
        f'<li id="src-{n}">{by_id[sid]["text"]}{src_link(by_id[sid].get("url"))}</li>'
        for sid, n in sorted(order.items(), key=lambda kv: kv[1])))
    page = page.replace("%%N_SOURCES%%", str(len(order)))
    # records borrowed from other built chapters (ch:SLUG/TRACK clips), keyed by their page path, for the scenes'
    # listening cards (spec 3.13); read from those chapters' built data.js, never written into this chapter's data
    ext = {}
    for slug, stem in set(re.findall(r'data-src="\.\./([a-z0-9-]+)/media/([^"/]+)\.mp3"', page)):
        dj = out.parent / slug / "data.js"
        if dj.exists():
            ch = read_ch(dj)
            t = next((x for x in ch.get("tracks", []) if x.get("file", "").endswith(f"/{stem}.mp3") or x.get("id") == stem), None)
            if t:
                ext[f"../{slug}/media/{stem}"] = t
    page = finish_page(page, dict(data, _ext_tracks=ext), order, by_id)   # presentation pass on the numbered page (sidenotes etc.)
    # chapter 0's one pointer to the Reading music track (director 2026-11-29), only while the track ships; none when off
    # (T, not Th: our own UI string, with its link)
    page = page.replace("{{READING_SENTENCE}}", (" " + T("chapter.reading_sentence", LANG)) if course_index().get("reading") else "")
    # chapter 0 scene 7's last line, "start here to read music" (director 2026-12-01): the same rule, only while the track ships
    page = page.replace("{{READING_START}}", (" " + T("chapter.reading_start", LANG)) if course_index().get("reading") else "")
    # hover and tap definitions (course review A7): bold glossary terms, and the first use of each A-list word
    from . import dfn as _dfn, glossary as _gl
    _idx = _gl.dfn_index(LANG)
    page, n_dfn_b, n_dfn_f = _dfn.apply(page, {**_idx, **_gl.own_index(LANG, chapter, _idx, src)}, "../glossary/", LANG)   # the page's own terms first (a lesson's too: src)
    unused = sorted(set(by_id) - set(order))
    if unused:
        print("note: sources not cited anywhere (left out of the list):", ", ".join(unused))

    js = {"minutes": data["minutes"], "tracks": tracks, "band": band_data, "demos": demos, "vis": tok.vis, "meanwhile": mw,
          "meanwhile_lanes": data["meanwhile_lanes"], "meanwhile_from": data["meanwhile_from"], "meanwhile_to": data["meanwhile_to"]}
    js["guides"], js["explorer"] = write_studio_specs(out, tracks, band_data and dict(band_data, _ens=ens, title=band.get("title", "")),
                                                      data, media, srcs)
    (out / "data.js").write_text("window.CH=" + json.dumps(public(js), ensure_ascii=False, separators=(",", ":")) + ";"
                                 + "\nwindow.UI=" + json.dumps(ui_strings(), ensure_ascii=False, separators=(",", ":")) + ";")
    # a lesson with plates, or a page with a score excerpt in place (aside.hl-ex is a plate: its box, fade, ring, Play and
    # taps): their player (src/web/plates.js), after the modules
    if (plates and plates.used) or '<aside class="rd-plate hl-ex"' in page:
        shutil.copy(WEB / "plates.js", out / "plates.js")
        if page.count("</body>") != 1:
            raise SystemExit("plates: the page has no single </body>")
        page = page.replace("</body>", '<script src="plates.js"></script>\n</body>')
    (out / "index.html").write_text(page)
    if LANG == "en":      # SOURCES describes the English files; a Spanish page shares them (build-public checks they match)
        write_derived_rows(chapter, out, prov, srcs)
    check_loudness(out, loud)
    check_links(OUT, strict=False)   # strict in --index, once every chapter of the build is in place
    leak_check(out)
    total = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    shown = out.relative_to(COURSE) if out.is_relative_to(COURSE) else out      # out-public is built from an archive
    print(f"wrote {shown}/index.html, {total / 1e6:.1f} MB in {sum(1 for _ in out.rglob('*'))} files")


MEDIA_EXT = {".mp3", ".ogg", ".oga", ".opus", ".wav", ".flac", ".m4a", ".aac", ".mid", ".midi", ".png", ".jpg",
             ".jpeg", ".gif", ".webp", ".svg", ".tif", ".tiff", ".avif", ".pdf", ".mp4", ".webm"}
OWN_LICENCE = "CC0 1.0 (musictheory render; General MIDI sounds from the MuseScore_General SoundFont, MIT)"


def _keep_dates(srcs, row, today):
    """A rebuilt file with the same bytes keeps its row's dates (retrieved, and date for our own renders), so
    SOURCES.csv changes only when a file does, not every day the build runs (build-public stops on any change)."""
    old = srcs.get(row["id"])
    if old and old.get("sha256") == row["sha256"]:
        row["retrieved"] = old.get("retrieved") or row["retrieved"]
        if row["date"] == today:
            row["date"] = old.get("date") or today
    return row


def write_derived_rows(chapter, out, prov, srcs):
    """Give every media file of the built page a SOURCES.csv row (kind=derived, its own sha256, parent ids in
    `source`), replacing this chapter's previous derived rows. The public export matches site media by sha256, so a
    rebuilt page needs its rows committed with it. Refuses any media file the build wrote without a provenance."""
    from datetime import date
    files = [p for p in sorted((out).rglob("*")) if p.is_file()
             and (p.suffix.lower() in MEDIA_EXT or p.name.endswith(".svg.js"))]   # a score is shipped as an .svg.js wrapper
    for p in files:   # the explorer's per-key samples: our own renders (studio instrument-samples, MuseScore_General)
        rel = p.relative_to(out)
        if rel.parts[0] == "samples":
            prov[str(rel)] = ([], f"render: per-key General MIDI sample, program {rel.parts[1]}, key {p.stem}")
    key = lambda p: p.name if p.parent.name == "media" else str(p.relative_to(out))
    unknown = [str(p.relative_to(out)) for p in files if key(p) not in prov]
    if unknown:
        raise SystemExit(f"media without a provenance (no SOURCES.csv row possible): {unknown}")
    rows = [r for r in srcs.values() if not (r.get("kind") == "derived" and r["id"].startswith(f"{chapter}/"))]
    today = date.today().isoformat()
    for p in files:
        parents, how = prov[key(p)]
        if parents:
            par = [srcs[x] for x in parents]
            lic = par[0]["licence"]
            cls = par[0]["licence_class"]
            title = f'{par[0]["title"]} ({how})'
            dt = par[0]["date"]
            url = par[0]["source_url"]
        else:
            lic, cls, title, dt, url = OWN_LICENCE, "CC0", f"{p.stem} ({how})", today, ""
        if cls not in PUBLISHABLE:
            raise SystemExit(f"{p.name}: parent licence not publishable")
        rel = p.relative_to(out).as_posix()
        rows.append({"id": f"{chapter}/{rel}", "kind": "derived", "title": title,
                     "creator": "musictheory (render)", "date": dt, "licence": lic, "licence_class": cls,
                     "source_url": url, "file_url": "", "local_path": f"out/{chapter}/{rel}",
                     "sha256": sha256(p), "web_path": "", "retrieved": today, "source": ";".join(parents)})
        _keep_dates(srcs, rows[-1], today)
    # derived rows sorted by id, so the file is the same whatever order the chapters were built in (build-public)
    rows = [r for r in rows if r.get("kind") != "derived"] + sorted((r for r in rows if r.get("kind") == "derived"), key=lambda r: r["id"])
    from .sources import FIELDS
    with open(COURSE / "assets" / "SOURCES.csv", "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def write_site_rows(out):
    """SOURCES.csv rows for the shared site media outside the chapter folders (out/assets/...: papers, era materials,
    openings), from content/_assets/ASSETS.tsv (columns: file relative to out/, title, creator, date, licence,
    source_url, parents as ;-separated SOURCES ids or empty). Refuses a media file with no entry."""
    from datetime import date
    from .sources import FIELDS, licence_class
    chapters = {c["slug"] for c in course_index()["chapters"]}
    files = [p for p in sorted(out.rglob("*")) if p.is_file() and p.suffix.lower() in MEDIA_EXT
             and p.relative_to(out).parts[0] not in chapters
             and not p.relative_to(out).parts[0].startswith("reading")   # Reading music lessons carry their own provenance, as chapters do
             and p.relative_to(out).parts[:2] != ("media", "films")]     # the course films: one row per cut, below
    tsv = COURSE / "content" / "_assets" / "ASSETS.tsv"
    known = {}
    if tsv.exists():
        for line in tsv.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                f, title, creator, dt, lic, url, parents = (line.split("\t") + [""] * 7)[:7]
                known[f] = dict(title=title, creator=creator, date=dt, licence=lic, source_url=url, source=parents)
    unknown = [str(p.relative_to(out)) for p in files if str(p.relative_to(out)) not in known]
    if unknown:
        raise SystemExit(f"site media without an entry in content/_assets/ASSETS.tsv: {unknown[:10]}")
    srcs = sources_csv()
    rows = [r for r in srcs.values() if not (r.get("kind") == "derived" and r["id"].startswith("_site/"))]
    today = date.today().isoformat()
    for p in files:
        rel = p.relative_to(out).as_posix()
        k = known[rel]
        cls = licence_class(k["licence"])
        if cls not in PUBLISHABLE:
            raise SystemExit(f"{rel}: licence {k['licence']!r} not publishable")
        rows.append({"id": f"_site/{rel}", "kind": "derived", "title": k["title"], "creator": k["creator"],
                     "date": k["date"], "licence": k["licence"], "licence_class": cls, "source_url": k["source_url"],
                     "file_url": "", "local_path": f"out/{rel}", "sha256": sha256(p), "web_path": "",
                     "retrieved": today, "source": k["source"]})
        _keep_dates(srcs, rows[-1], today)
    # the course films (owner 2026-11-29; release's spec): a row for EVERY cut the config names, whichever this build
    # ships (reading-r2 with the Reading music track, x11 without), so the flag-on and flag-off pairs from one commit
    # write the same SOURCES.csv; id _site/media/films/<file>#<cut>, web_path the shipped path, sha256 the cut's file
    films = course_index().get("films") or {}
    names = {"file": "course-short.mp4", "poster": "course-short-poster.jpg"}
    for kind, var, f in sorted((k, v, f) for k in ("short", "long") for v, f in (films.get(k) or {}).items()):
        for key, name in ((names.items()) if kind == "short" else (("poster", "course-long-thumb.jpg"),)):
            src = COURSE / f[key]
            if not src.is_file():
                raise SystemExit(f"films: {f[key]} not found (content/course.json films)")
            cut = f.get("cut", var)
            rows.append({"id": f"_site/media/films/{name}#{cut}", "kind": "derived",
                         # one title, creator, date, licence and source per film for every cut (release: CREDITS.md
                         # dedupes on those fields, so each film is credited once, under "shared")
                         "title": (films.get("titles") or {}).get(kind, "") + (" (poster frame)" if key == "poster" and kind == "short" else ""),
                         "creator": films.get("creator", "musictheory project"), "date": films.get("date", ""),
                         "licence": films.get("licence", "CC BY-SA 4.0"), "licence_class": licence_class(films.get("licence", "CC BY-SA 4.0")),
                         "source_url": films.get("source", ""), "file_url": "", "local_path": f[key], "sha256": sha256(src),
                         "web_path": f"media/films/{name}", "retrieved": today, "source": ""})
            _keep_dates(srcs, rows[-1], today)
    rows = [r for r in rows if r.get("kind") != "derived"] + sorted((r for r in rows if r.get("kind") == "derived"), key=lambda r: r["id"])
    with open(COURSE / "assets" / "SOURCES.csv", "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def plain_text(s):
    """A title or name with its markup removed, for places that set it as text (design: raw <em> in the guide's tabs)."""
    import html as _h
    return _h.unescape(re.sub(r"<[^>]+>", "", s or ""))


def leak_check(out):
    """Run the public export's leak-scan patterns over the built text files. The patterns are read at build time from
    release/scrub.yaml (never published) or a git-ignored course/.leak-patterns.yaml, so no leak word is spelled out in
    published source. Without either file the check is skipped with a note."""
    import yaml
    main_root = None
    try:   # the main checkout of this repository (a lane worktree has no release/ of its own)
        common = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=COURSE, capture_output=True, text=True).stdout.strip()
        main_root = (COURSE / common).resolve().parent if common else None
    except OSError:
        pass
    cands = [REPO / "release" / "scrub.yaml"] + ([main_root / "release" / "scrub.yaml"] if main_root else []) + [COURSE / ".leak-patterns.yaml"]
    for cand in cands:
        if cand.exists():
            cfg = yaml.safe_load(cand.read_text())
            break
    else:
        print("note: no scan patterns found (release/scrub.yaml or course/.leak-patterns.yaml); leak check skipped")
        return
    # a pattern's "paths" limits it to those files of the release (e.g. model-heard: the READMEs only) and "needs" to text
    # holding one of those strings; the course used to ignore both and failed every page on README-only rules (2026-11-28)
    pats = [(p["id"], re.compile(p["regex"], re.I if "i" in p.get("flags", "") else 0), p.get("paths") or [], p.get("needs") or [])
            for p in cfg.get("scan", {}).get("patterns", []) if p.get("severity") != "warn"]
    allows = cfg.get("scan", {}).get("allow", []) or []      # the export's own allow-list (e.g. an OFL file's upstream address)

    def allowed(rel, pid, hit):
        import fnmatch
        for a in allows:
            if a.get("pattern") == pid and (fnmatch.fnmatch(rel, a["path"]) or fnmatch.fnmatch("x/" + rel, a["path"])) \
                    and (not a.get("match") or re.fullmatch(a["match"], hit) or re.search(a["match"], hit)):
                return True
        return False
    hits = []
    root = out.parent if out.is_file() else out
    for f in ([out] if out.is_file() else out.rglob("*")):
        # samples/<program>/<midi>.js are base64 MP3 audio from the studio (no text of ours); random base64 can
        # match token patterns, so they are left to the release scan (and its allow-list) instead of this check.
        if f.is_file() and f.suffix in (".html", ".js", ".css", ".json", ".txt") and "samples" not in f.relative_to(root).parts:
            text = f.read_text(errors="ignore")
            rel = str(f.relative_to(root))
            for pid, rx, paths, needs in pats:
                import fnmatch
                if paths and not any(fnmatch.fnmatch(rel, g) or fnmatch.fnmatch("x/" + rel, g) for g in paths):
                    continue
                if needs and not any(n in text for n in needs):
                    continue
                m = next((m for m in rx.finditer(text) if not allowed(rel, pid, m.group(0))), None)
                if m:
                    hits.append(f"{rel}: {pid} ({m.group(0)[:40]!r})")
    if hits:
        raise SystemExit("leak check failed:\n  " + "\n  ".join(hits[:20]))


def write_studio_specs(out, tracks, band, data, media, srcs):
    """The chapter's data in the studio modules' specs (studio/src/studio/web/modules/SPEC.md, studio 6c7ec33):
    specs/guide-<track>.json (listening-guide/1) and specs/explorer.json (instrument-explorer/1). These files are the
    course's deliverable to the shared modules; course.js only previews them until the modules land. Fields marked
    "additive" below are optional extras proposed to the studio lane (they do not change the schema version)."""
    sd = out / "specs"
    sd.mkdir()
    order, guides = [], []
    for t in tracks:
        dur = round(t["duration"] * 1000)
        anns = [{"t_ms": round(x["t0"] * 1000), "end_ms": round(x["t1"] * 1000), "label": x["label"], "kind": "section",
                 "html": "", "form": x["k"]} for x in t["sections"]]                       # form: additive (A-E, i, x)
        anns += [dict({"t_ms": round(c["t"] * 1000), "label": c["title"], "kind": "moment", "html": c["text"]},
                      **({"ask_html": c["ask"]} if c.get("ask") else {}))   # ask_html: studio 55ff379 (answer hidden until played)
                 for c in t["cues"]]
        anns.sort(key=lambda x: (x["t_ms"], x["kind"] != "section"))
        spec = {"schema": "listening-guide/1", "id": t["id"], "title": plain_text(t["title"]), "performer": plain_text(t["performer"]),   # the studio sets these as text
                "recorded": "" if t.get("render") or str(t.get("year", "render")) == "render" else t["year"],   # a render without a year (a reading lesson's) records nothing "composer": t.get("composer", ""), "composed": t.get("composed", ""),
                "audio": {"src": t["file"], "duration_ms": dur, "peaks": _peaks01(t["peaks"], 480),
                          "first_onset_ms": round(music_onset(out / t["file"]) * 1000)},   # studio 6a8ba6a: fade past the hiss
                "credit_html": t["rec"],
                "lede_html": t.get("lede", ""), "annotations": anns}                          # lede_html: additive
        if t.get("quiz"):
            spec["quiz"] = t["quiz"]                                                        # quiz: studio, additive
        if t.get("features"):    # a Reading music track's ListeningGuide options ("names", "tap", "slow"): studio, additive
            spec["features"] = t["features"]
        if t.get("reading"):     # studio 5381bab: {"names": bool, "tap": "record"|"render", "slow": bool}, from reading.py
            spec["reading"] = t["reading"]
        if t.get("legend"):      # studio 35d79d7: "read" gives a Reading music score the reading legend ("Read along."),
            spec["legend"] = t["legend"]   # not the listening one (director 2026-11-29; reading.py sets it, 5aaa9ae)
        if t.get("loudness_exception"):    # a quieter file says why where it plays (studio d7e7535 does the same)
            # the reason as it is: a disc's click, or (a modern record) the music's own loudest moments (design f4a176e:
            # the disc sentence stood under ch 10's piano records and ch 6's nocturne, which have no disc)
            quiet = T("guide.quiet_note_click" if re.search(r"\bclick\b", t["loudness_exception"], re.I)
                      else "guide.quiet_note_own", LANG)
            spec["lede_html"] = (spec.get("lede_html", "") + f' <span class="quiet-note">{quiet}</span>').strip()
        if t.get("form_label"):                                                        # studio d5aa65f
            spec["form_label"] = t["form_label"]
        if data.get("era") is not None:
            spec["era"] = data["era"]                                                       # strip paper (studio 81df3f7)
        if t.get("score"):
            sc = t["score"]
            spec["score"] = {"svg": sc["svg"], "label_html": sc["label"],              # the wrapper itself (no fetch)               # label_html: additive
                             "notes": [[n[0], round(n[1] * 1000), round(n[2] * 1000), n[3], n[4]] for n in sc["notes"]],
                             "measures": [[m[0], m[1], round(m[2] * 1000)] for m in sc["measures"]],
                             "window_ms": [0, dur]}
            on_track = str(data.get("id", out.name)).startswith("reading")
            # Degrees overlay; not on a Reading music page (design on 0fbce50: L5's credit said "Degrees numbers each note"
            # under a score with no Degrees control, and L6/L7 showed a Degrees toggle beside Note names, the track's tool)
            if sc.get("keys") and not on_track:
                spec["score"]["keys"] = sc["keys"]
                # what Degrees does, said where the score is (course review re-walk A3: the toggle's note showed only once on)
                spec["score"]["label_html"] = f'{spec["score"]["label_html"]} <span class="deg-hint">{T("guide.degrees_hint", LANG)}</span>'.strip()
            # the legend's link to Reading music (studio 5381bab), only while the track ships, and never on the track's own
            # pages (director 2026-11-29: a lesson's score does not send its reader to the track it is in)
            if course_index().get("reading") and not on_track:
                spec["legend_more"] = {"href": "../reading/"}
            if on_track:   # director's ruling (c), 2026-11-29: every scored guide on a Reading music page has the reading
                spec["legend"] = "read"   # legend, a tapless one too (studio's read_how_notap says what it does there)
            kind = t.get("score_kind") or sc.get("kind")   # the legend's second line (course review A1, studio d911c06)
            if kind:
                spec["score_kind"] = kind
                spec["score"]["kind"] = kind
            staves = t.get("score_staves") or sc.get("staves")   # staff names from the second system on (A15), localized
            if staves:
                spec["score"]["staves"] = staves
        (sd / f"guide-{t['id']}.json").write_text(json.dumps(public(spec), ensure_ascii=False, indent=1))
        guides.append(spec)
        order.append(f"guide-{t['id']}.json")
    if not band:
        (sd / "index.json").write_text(json.dumps({"chapter": data.get("id", out.name), "guides": order}, indent=1))
        return guides, None
    ens_parts, bar_ms = band["_ens"]["parts"], band["_ens"]["bar_ms"]
    insts = []
    for i in band["instruments"]:
        r = srcs.get(i.get("img") or "", {})
        e = {"id": i["id"], "name": i["name"], "family": i["family"], "gm_program": i["gm_program"],
             "range": [i["low"], i["high"]] if "low" in i else None, "role_html": i["role"],
             "demo": ens_parts[i["id"]],
             "group": i["group"], "range_text": i.get("range_text"), "more_html": i.get("more")}   # additive
        if i.get("written"):
            e["written"] = i["written"]
        if i.get("img"):
            e["image"] = {"src": media(i["img"]), "alt": i.get("img_alt", ""),
                          "credit": T("explorer.image_credit", LANG, title=r.get("title"), creator=r.get("creator"),
                                      date=r.get("date"), licence=r.get("licence"))}
        if i.get("real"):                                                                   # recording: additive
            rr = srcs[i["real"]["source"]]
            e["recording"] = {"src": i["real"]["file"], "label": i["real"]["label"],
                              "credit_html": T("explorer.recording_credit", LANG, title=rr["title"], creator=rr["creator"],
                                               date=rr["date"], licence=rr["licence"])}
        if e["range"] is None:
            del e["range"]
        insts.append(e)
    ens = [[on, off, n, i["id"]] for i in band["instruments"] if i.get("in_ensemble", True)
           for on, off, n in ens_parts[i["id"]]]
    ex = {"schema": "instrument-explorer/1", "title": band["title"],
          "samples": "samples/{program}/{midi}.js", "instruments": insts,
          "ensemble_demo": {"notes": sorted(ens),
                            "loop_ms": round(band["_ens"]["bars"] * bar_ms),                         # additive
                            "chords": [dict({"t_ms": round(k * bar_ms), "end_ms": round((k + 1) * bar_ms), "label": c},
                                            **({"job": band["chord_jobs"][k]} if (band.get("chord_jobs") or [""] * (k + 1))[k] else {}))
                                       for k, c in enumerate(band["_ens"]["chords"])],               # additive; job: A4
                            "presets": [{"label": p["label"], "ids": p["parts"]} for p in band["presets"]]}}  # additive
    (sd / "explorer.json").write_text(json.dumps(public(ex), ensure_ascii=False, indent=1))
    (sd / "index.json").write_text(json.dumps({"chapter": data.get("id", out.name), "guides": order,
                                               "explorer": "explorer.json"}, indent=1))
    return guides, ex


def external_track(out_root, slug, tid, me):
    """Another chapter's guided record for a ch:SLUG/TRACK clip: its file and length from that chapter's built data.js,
    or None when the chapter is not in this build (the clip then shows as text). A missing track is an error."""
    if slug == me:
        raise SystemExit(f"ch:{slug}/{tid}: use the track id directly in its own chapter")
    if not (COURSE / "content" / slug / "chapter.json").exists():
        raise SystemExit(f"ch:{slug}/{tid}: no chapter {slug!r}")
    if not in_build(slug):
        return None
    # deterministic whatever the build order: the track comes from the chapter's content; its built data.js, when it is
    # already there, only checks the span against the real length
    cj = json.loads((COURSE / "content" / slug / "chapter.json").read_text())
    if not any(x["id"] == tid for x in cj.get("tracks", [])):
        raise SystemExit(f"ch:{slug}/{tid}: chapter {slug} has no track {tid!r} (have {[x['id'] for x in cj.get('tracks', [])]})")
    dur, dj = 1e9, out_root / slug / "data.js"
    if dj.exists():
        ch = read_ch(dj)
        dur = next((x["duration"] for x in ch.get("tracks", []) if x["id"] == tid), dur)
    if LANG != "en":   # the lending chapter's record line in this language (design minor on 783d462: "conducted by",
        cj = i18n.localize(cj, i18n.load(LANG, slug))   # "(violin)" in borrowed lines on the Spanish ch 6, 9, 11, 13)
    t = next(x for x in cj.get("tracks", []) if x["id"] == tid)
    num = next((c["number"] for c in course_index()["chapters"] if c["slug"] == slug), cj.get("number"))
    rec = (T("borrowed.rendered_rec", LANG, title=t.get("title"), composer=t.get("composer")) if t.get("render") else    # a rendered score
           ", ".join(plain_text(str(v)) for v in (t.get("title"), t.get("performer"), t.get("year")) if v))
    if processed.tag(t.get("source")):    # Q-PROCTAG: a processed record says so where it is borrowed too
        rec += f"\u00a0\u00b7 {processed.tag_text(t.get('source'), LANG)}"   # no line starts with the dot (Q-MIDDOT)
    return {"file": f"media/{tid}.mp3", "duration": dur, "title": "",
            "from": {"href": f"../{slug}/index.html", "text": T("borrowed.chapter_ref", LANG, n=num), "rec": rec}}   # the clip's source line


def external_track_full(out_root, slug, tid):
    """Another built chapter's whole track (sections, peaks, score, quiz) from its data.js, for a visual aid that draws a
    ch:SLUG/TRACK record (chapter 13); None while that chapter is not built (the aid then shows its caption only)."""
    dj = out_root / slug / "data.js"
    if not in_build(slug) or not dj.exists():
        return None
    ch = read_ch(dj)
    t = next((x for x in ch.get("tracks", []) if x["id"] == tid), None)
    return dict(t, file=f"../{slug}/{t['file']}") if t else None


def check_loudness(out, files):
    check_loudness_files(files, out / "media")


ERA_MIN_EVENTS = 10          # owner review 2026-11-24: an opening timeline is never sparse


def check_era_line(data):
    """The chapter's opening timeline (page.era_line): at least ERA_MIN_EVENTS dated events, spread so that no gap
    between neighbours or from the span's ends exceeds 15% of the span (at least 3 years). Each event is a checked
    fact, like any claim (content/SCHEMA.md)."""
    pg = data.get("page", {})
    span, ev = pg.get("span"), pg.get("era_line", [])
    if not span:
        return
    if len(ev) < ERA_MIN_EVENTS:
        raise SystemExit(f"{data['id']}: the opening timeline has {len(ev)} events; at least {ERA_MIN_EVENTS} are needed")
    pts = [span[0], *sorted(e["year"] for e in ev), span[1]]
    gap, limit = max(b - a for a, b in zip(pts, pts[1:])), max(0.15 * (span[1] - span[0]), 3)
    if gap > limit:
        raise SystemExit(f"{data['id']}: the opening timeline leaves a {gap}-year gap (limit {limit:g})")


def load_ensemble(path: Path) -> dict:
    """A chapter's ensemble.py (content/SCHEMA.md) -> the explorer's parts in ms: {"parts": {id: [[on, off, midi]]},
    "chords", "bars", "bar_ms"}. Off-beat eighths move SWING beats late, as the pilot's band was rendered."""
    import importlib.util
    if str(COURSE / "src") not in sys.path:
        sys.path.insert(0, str(COURSE / "src"))
    spec = importlib.util.spec_from_file_location(f"ensemble_{path.parent.name.replace('-', '_')}", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    spb, swing = 60_000 / m.TEMPO, getattr(m, "SWING", 0.0)
    parts = {}
    for name, notes in m.parts().items():
        rows = []
        for nt in notes:
            beat, dur, n = nt[0], nt[1], nt[2]
            if swing and (beat * 2) % 2 == 1:
                beat += swing
            rows.append([round(beat * spb), round((beat + dur) * spb), int(n)])
        parts[name] = sorted(rows)
    if len(m.CHORDS) != m.BARS:
        raise SystemExit(f"{path}: CHORDS has {len(m.CHORDS)} labels for {m.BARS} bars")
    return {"parts": parts, "chords": list(m.CHORDS), "bars": m.BARS,
            "bar_ms": getattr(m, "BEATS_PER_BAR", 4) * spb}


def soundfont():
    """The pinned MuseScore_General.sf2 (sha256 ee51d2c4...): $COURSE_SF, this checkout's studio/soundfonts, or a
    sibling worktree's. None when absent (demo renders then fail only if a render is needed)."""
    cands = [os.environ.get("COURSE_SF"), REPO / "studio" / "soundfonts" / "MuseScore_General.sf2",
             *sorted(REPO.parent.glob("*/studio/soundfonts/MuseScore_General.sf2"))]
    for c in cands:
        if c and Path(c).is_file():
            return str(c)
    return None


def _peaks01(minmax, n):
    """[min, max, min, max, ...] (-1..1) -> n values 0..1 (the studio ListeningGuide's audio.peaks)."""
    import numpy as np
    a = np.abs(np.array(minmax, dtype=float)).reshape(-1, 2).max(axis=1)
    cols = np.array_split(a, n)
    v = np.array([c.max() if len(c) else 0.0 for c in cols])
    return [round(float(x), 3) for x in v / (v.max() or 1)]


def md_blocks(text):
    """text.md -> {block id: markdown}. Blocks start with a line "@@ <id>"; an HTML comment at the top is ignored."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    out, cur = {}, None
    for line in text.splitlines():
        if line.startswith("@@ "):
            cur = line[3:].strip()
            out[cur] = []
        elif cur:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def md_html(md, img_tag, pclass=None):
    """A small Markdown subset: "### " headings, paragraphs, **bold**, *italic*, figures ![alt](img:id "caption"), and
    folds (":::more Title" ... ":::" on their own lines: a closed disclosure for side history, so a scene's listening
    is not interrupted and nothing is cut). Returns (prose html, figures html). Citation markers [[...]] pass through."""
    if ":::more" in md:
        parts, figs_all, pos = [], [], 0
        for mo in re.finditer(r"(?ms)^:::more[ \t]+(.+?)[ \t]*\n(.*?)^:::[ \t]*$", md):
            if md[pos:mo.start()].strip():
                ph, pf = md_html(md[pos:mo.start()], img_tag, pclass)
                parts.append(ph); figs_all.append(pf)
            ih, ifg = md_html(mo.group(2), img_tag, pclass)
            parts.append(f'<details class="more"><summary>{mo.group(1).strip()}</summary>{ih}{ifg}</details>')
            pos = mo.end()
        if md[pos:].strip():
            ph, pf = md_html(md[pos:], img_tag, pclass)
            parts.append(ph); figs_all.append(pf)
        return "\n".join(parts), "\n".join(x for x in figs_all if x)
    def inline(t):
        # [text](href): a link (Reading music lessons link scenes and chapters; course review on the preview: "Now you can
        # read" showed the raw brackets). Never an image ![..](..) or a citation [[..]]; href escaped
        t = re.sub(r"(?<![!\[])\[([^\[\]]+)\]\(([^()\s]+)\)", lambda mo: f'<a href="{html.escape(mo.group(2), quote=True)}">{mo.group(1)}</a>', t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        return re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", t)
    prose, figs = [], []
    for para in re.split(r"\n\s*\n", md):
        para = para.strip()
        if not para:
            continue
        lines = para.splitlines()
        if all(l.startswith("![") for l in lines):
            for l in lines:
                mo = re.match(r'!\[([^\]]*)\]\(img:([\w-]+)(?:\s+"((?:[^"\\]|\\.)*)")?\)', l)   # captions may hold \" quotes
                if not mo:
                    raise SystemExit(f"bad figure line: {l}")
                cap = (mo.group(3) or "").replace('\\"', '"')
                figs.append(f'<figure class="fig">{img_tag(mo.group(2), mo.group(1))}<figcaption>{inline(cap)}</figcaption></figure>')
            continue
        # a table: "| a | b |" rows, the second a "|---|---|" separator (design QA CZ11: it printed as pipe text)
        if len(lines) >= 2 and all(l.strip().startswith("|") for l in lines) and re.fullmatch(r"\|?(\s*:?-{3,}:?\s*\|)+\s*", lines[1].strip()):
            cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
            head = "".join(f"<th>{inline(c)}</th>" for c in cells(lines[0]))
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells(l)) + "</tr>" for l in lines[2:])
            prose.append(f'<div class="md-table" tabindex="0" role="region" aria-label="{T("md.table_aria", LANG)}"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        # a list: lines "- item", an item may run on over indented lines; a lead-in paragraph may sit right above it
        # (QA: a wrapped item had left the whole list as one paragraph with its "- " markers in the text)
        first = next((k for k, l in enumerate(lines) if re.match(r"\s*[-*] ", l)), None)
        if first is not None and all(re.match(r"\s*[-*] ", l) or l[:1].isspace() for l in lines[first:]):
            lead, items = lines[:first], []
            for l in lines[first:]:
                if re.match(r"\s*[-*] ", l):
                    items.append(re.sub(r"^\s*[-*] ", "", l).strip())
                else:
                    items[-1] += " " + l.strip()
            if lead:
                cls = f' class="{pclass}"' if pclass else ""
                prose.append(f"<p{cls}>{inline(' '.join(l.strip() for l in lead))}</p>")
            prose.append("<ul>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ul>")
            continue
        if para.startswith("### "):
            head, _, rest = para.partition("\n")
            prose.append(f'<h3 class="title sub">{inline(head[4:])}</h3>')
            para = rest.strip()
            if not para:
                continue
        cls = f' class="{pclass}"' if pclass else ""
        prose.append(f"<p{cls}>{inline(' '.join(l.strip() for l in para.splitlines()))}</p>")
    return "\n".join(prose), "\n".join(figs)


KO_RUN = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]+(?:[\s'\u2018\u2019.,\-]+[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]+)*")


def ko(h):
    """Wrap each run of Korean (Hangul words and the spaces between them) in <span lang="ko">, in the text of an HTML
    string (tags left alone). course.css gives :lang(ko) word-break: keep-all, so a line breaks only at the spaces
    between Korean words, as Korean is typeset; screen readers read it as Korean."""
    return "".join(part if part.startswith("<") else KO_RUN.sub(lambda m: f'<span lang="ko">{m.group(0)}</span>', part)
                   for part in re.split(r"(<[^>]*>)", h))


def _host(url):
    m = re.match(r"https?://([^/]+)", url or "")
    return m.group(1).removeprefix("www.") if m else url


def src_link(url):
    """A source line's link, " <a href=...>host</a>" ("" without a url). The address is HTML-escaped in double quotes,
    never json.dumps'd: a JSON escape (Fa\\u00edlde) is read by a browser as a "/" and opens the wrong page (Q-HREF)."""
    if not url:
        return ""
    return f' <a href="{html.escape(url, quote=True)}">{html.escape(_host(url))}</a>'


if __name__ == "__main__":
    main()
