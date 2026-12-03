"""Q-AUTOPLAY and Q-FILM (director 2026-11-29, the course films on the hub): in a built pair,
- Q-AUTOPLAY: no <video> or <audio> on any page autoplays (no autoplay attribute), and every <video> loads nothing
  before the reader asks (preload="none") and plays inline (its native controls appear once it plays: design);
- Q-FILM: the hub's film has a poster, its mp4 source, an English and a Spanish subtitle track that resolve, and the
  page's own language's track as the default (the Spanish hub opens with Spanish subtitles on); the long film's card
  links out over https and its poster resolves; every film file the hub names (but the subtitles: text) has a SOURCES.csv
  row with its web_path and its sha256 (one row per cut: _site/media/films/<file>#<cut>).
  check-films.py EN_TREE ES_SITE_LISTEN [SOURCES.csv]     (ES_SITE_LISTEN: the Spanish tree in the site layout, so its
  shared files resolve to the English tree)          exit 1 on a finding"""
import csv, hashlib, re, sys
from pathlib import Path
from urllib.parse import urlsplit

en, es = Path(sys.argv[1]), Path(sys.argv[2])
src = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).resolve().parents[1] / "assets" / "SOURCES.csv"
rows = list(csv.DictReader(open(src, newline=""))) if src.exists() else []
have = {((r.get("web_path") or "").lstrip("/"), r.get("sha256", "")) for r in rows}
bad, n_media, films = [], 0, 0


def resolve(page, u):
    p = urlsplit(u).path
    return (page.parent / p).resolve()


for tree in (en, es):
    for page in sorted(tree.rglob("*.html")):
        s = page.read_text(errors="replace")
        rel = page.relative_to(tree.parent)
        for m in re.finditer(r"<(video|audio)\b([^>]*)>", s):
            n_media += 1
            tag, attrs = m.group(1), m.group(2)
            if re.search(r"\sautoplay\b", attrs):
                bad.append(f"{rel}: <{tag}> autoplays (Q-AUTOPLAY)")
            if tag == "video":
                if 'preload="none"' not in attrs:
                    bad.append(f"{rel}: <video> without preload=\"none\" (Q-AUTOPLAY)")
                if not re.search(r"\splaysinline\b", attrs):
                    bad.append(f"{rel}: <video> without playsinline (Q-AUTOPLAY)")
        if re.search(r"\.autoplay\s*=\s*true|\bautoplay\s*:\s*true", s):
            bad.append(f"{rel}: a script sets autoplay (Q-AUTOPLAY)")
    hub = tree / "index.html"
    if not hub.exists():
        continue
    h = hub.read_text()
    lang = "es" if tree == es else "en"
    for fig in re.findall(r'<figure class="hub-film".*?</figure>', h, re.S):
        films += 1
        v = re.search(r"<video\b([^>]*)>", fig)
        poster = re.search(r'poster="([^"]+)"', v.group(1) if v else "")
        mp4 = re.search(r'<source src="([^"]+\.mp4)" type="video/mp4">', fig)
        tracks = re.findall(r'<track kind="subtitles" src="([^"]+)" srclang="(\w+)"[^>]*?( default)?>', fig)
        if not poster:
            bad.append(f"{lang} hub film: no poster (Q-FILM)")
        if not mp4:
            bad.append(f"{lang} hub film: no mp4 source (Q-FILM)")
        if sorted(t[1] for t in tracks) != ["en", "es"]:
            bad.append(f"{lang} hub film: subtitle tracks {[t[1] for t in tracks]}, want en and es (Q-FILM)")
        if [t[1] for t in tracks if t[2]] != [lang]:
            bad.append(f"{lang} hub film: default track {[t[1] for t in tracks if t[2]]}, want {lang} (Q-FILM)")
        for u in ([poster.group(1)] if poster else []) + ([mp4.group(1)] if mp4 else []) + [t[0] for t in tracks]:
            f = resolve(hub, u)
            if not f.is_file():
                bad.append(f"{lang} hub film: {u} does not resolve (Q-FILM)")
            elif lang == "en" and not u.endswith(".vtt") and (f.relative_to(en.resolve()).as_posix(), hashlib.sha256(f.read_bytes()).hexdigest()) not in have:
                bad.append(f"{lang} hub film: {u} has no SOURCES.csv row with its path and sha256 (Q-FILM)")
    for card in re.findall(r'<div class="film-card">.*?</div>', h, re.S):
        href = re.search(r'<a class="fc-t" href="([^"]+)"', card).group(1)
        if not href.startswith("https://"):
            bad.append(f"{lang} long-film card: link {href!r} is not https (Q-FILM)")
        img = re.search(r'<img class="fc-img" src="([^"]+)"', card)
        if not img or not resolve(hub, img.group(1)).is_file():
            bad.append(f"{lang} long-film card: poster does not resolve (Q-FILM)")
for lang, tree in (("en", en), ("es", es)):
    h = (tree / "index.html").read_text() if (tree / "index.html").exists() else ""
    if re.search(r"<a [^>]*>(?:(?!</a>).)*<a ", h, re.S):
        bad.append(f"{lang} hub: a link inside a link (Q-FILM)")
    if 'class="hf-play"' not in h and "<figure class=\"hub-film\"" in h:
        bad.append(f"{lang} hub film: no play button (Q-FILM)")
print(f"{'ok  ' if not bad else 'FAIL'} Q-AUTOPLAY/Q-FILM: {n_media} media element(s), {films} hub film(s), {len(bad)} finding(s)")
for b in bad[:40]:
    print("FAIL", b)
sys.exit(1 if bad else 0)
