"""Teaching tokens in text.md (content/SCHEMA.md "Teaching tokens"; course/TEACHING.md rules 2-3, 7, 14-16):
sound buttons, hidden-answer questions, choices, visual aids and demos inside the scenes.

Tokens are swapped for placeholders before the small Markdown renderer runs (so its * and ** rules never touch them)
and restored as HTML after it. A token alone in its paragraph becomes a block; a `hear` token may sit in a sentence.
Visual aids carry their data in CH.vis (data.js), computed here from the chapter's real data: demo tempi and notes,
a track's measured downbeats, its sections, its waveform peaks, its synced score.
"""
from __future__ import annotations

import html
import json
import os
import re
import statistics

from .i18n import Th

LANG = os.environ.get("COURSE_LANG", "en")   # the chrome's language (i18n/ui-en.json, ui-<lang>.json)

TOKEN = re.compile(r"\{\{(hear|ask|choose|visual|demo)\s+(.*?)\}\}", re.S)
# more token kinds, registered by another module (Reading music, Route A): TOKEN_HOOKS[kind] = fn(tokens, bid, body, ctx)
# -> (html, is_block); a kind nobody registers stays as text, as before
TOKEN_HOOKS = {}
BASE_KINDS = ("hear", "ask", "choose", "visual", "demo")
SPAN = re.compile(r"^(-?[\d.]+)-([\d.]+)$")
CLIP_MIN, CLIP_MAX = 3.0, 15.0          # design spec 3.4 / TEACHING rule 5: inline clips 3-15 s (comparisons 5-15)
EXTRAPOLATE_BARS = 4                    # beats may run at most this many bars past the last measured downbeat

esc = html.escape


class Tokens:
    def __init__(self, tracks, demos, demo_specs, render_md, era=None, external=None, external_full=None, score_svgs=None):
        self.tracks = {t["id"]: t for t in tracks}
        self.score_svgs = score_svgs or {}     # track id -> its engraving's SVG text (the score in place, excerpt.py)
        self._sysinfo = {}
        self.demos = {k: v for k, v in demos.items() if k != "_key"}     # variant name -> meta (file, tempo, beats, melody)
        self.demo_specs = {d.get("id"): d for d in demo_specs if d.get("id")}
        self.render_md = render_md        # md -> html, for a demo's own text block
        self.vis = {}                     # visual id -> data for course.js
        self.slots = []                   # placeholder index -> (html, is_block)
        self.used_demos = set()
        self.n = 0
        self.counts = {}                  # block id -> {"hear": n, "visual": n, "interactive": n}
        self.era = f' data-era="{era}"' if era is not None else ""     # aids sit on the chapter's era paper, in its ink (spec 3.4)
        self.external = external or (lambda slug, tid: None)   # ch:SLUG/TRACK -> {"file", "duration", "title"} or None
        self.external_full = external_full or (lambda slug, tid: None)   # ch:SLUG/TRACK -> the whole built track, for aids

    # ---- helpers ----
    def _err(self, bid, msg):
        raise SystemExit(f"text.md block {bid!r}: {msg}")

    def _id(self, kind):
        self.n += 1
        return f"{kind}{self.n}"

    def _clip(self, bid, ref, span=None):
        """(src, t0, t1) for TRACK + span, demo-NAME, or ch:SLUG/TRACK (another built chapter's record)."""
        if ref.startswith("ch:") and ref not in self.tracks:
            slug, _, tid = ref[3:].partition("/")
            x = self.external(slug, tid)
            if x is None:
                return None
            t = {"file": f"../{slug}/{x['file']}", "duration": x["duration"]}
            if not span:
                return t["file"], 0.0, float(t["duration"])
            m = SPAN.match(span) or self._err(bid, f"bad span {span!r}")
            a, b = float(m.group(1)), float(m.group(2))
            if not (0 <= a < b <= t["duration"] + 0.05):
                self._err(bid, f"span {span} outside {ref} (0-{t['duration']:.1f} s)")
            return t["file"], a, b
        if ref.startswith("demo-"):
            d = self.demos.get(ref[5:])
            if not d:
                self._err(bid, f"no demo variant {ref[5:]!r} (have {sorted(self.demos)})")
            return d["file"], 0.0, float(d["seconds"])
        t = self.tracks.get(ref)
        if not t:
            self._err(bid, f"no track {ref!r} (have {sorted(self.tracks)})")
        if not span:
            return t["file"], 0.0, float(t["duration"])
        m = SPAN.match(span)
        if not m:
            self._err(bid, f"bad span {span!r} (want 12.5-20)")
        a, b = float(m.group(1)), float(m.group(2))
        if not (0 <= a < b <= t["duration"] + 0.05):
            self._err(bid, f"span {span} outside {ref} (0-{t['duration']:.1f} s)")
        return t["file"], a, b

    # ---- tokens ----
    def hear(self, bid, body, ctx):
        spec, _, label = body.partition("|")
        parts = spec.split()
        if not parts or not label.strip():
            self._err(bid, f"hear needs a source and a label: {{{{hear {body}}}}}")
        clip = self._clip(bid, parts[0], parts[1] if len(parts) > 1 else None)
        if clip is None:            # another chapter not in this build: the label stays as text, with no sound
            return f'<span class="hear-off">{_md(label)}</span>', False
        src, a, b = clip
        if not parts[0].startswith("demo-") and len(parts) > 1 and not (CLIP_MIN <= b - a <= CLIP_MAX):
            self._err(bid, f"hear clip {parts[0]} {parts[1]} lasts {b - a:.1f} s (clips run {CLIP_MIN:g}-{CLIP_MAX:g} s)")
        hid = self._id("h")
        ctx["last_hear"] = hid
        self.counts[bid]["hear"] += 1
        src_line = ""
        if parts[0].startswith("ch:"):     # a borrowed record names where it comes from, linked (context chapter rule)
            slug, _, tid = parts[0][3:].partition("/")
            fr = (self.external(slug, tid) or {}).get("from")
            if fr:
                src_line = (f'<span class="hear-from mono">'
                            + Th("tokens.from_chapter", LANG, chapter_link=f'<a class="ch-ref" href="{esc(fr["href"])}">{esc(fr["text"])}</a>',
                                 rec=esc(fr["rec"])) + '</span>')
        return (f'<button type="button" class="hear" id="{hid}" data-src="{esc(src)}" data-t0="{a:g}" data-t1="{b:g}">'
                f'<span class="hear-i" aria-hidden="true"></span><span class="hear-l">{_md(label)}</span>'
                f'<span class="hear-t mono">{Th("time.clip_range", LANG, start=_mmss(a), end=_mmss(b))}</span></button>{src_line}'), False

    def ask(self, bid, body, ctx):
        q, sep, a = body.partition("|")
        if not sep or not q.strip() or not a.strip():
            self._err(bid, f"ask needs 'question | answer': {{{{ask {body}}}}}")
        aid = self._id("a")
        self.counts[bid]["interactive"] += 1
        after = ctx.get("last_hear", "")
        return (f'<aside class="ask" id="{aid}" data-after="{after}"><p class="ask-q">{_md(q)}</p>'
                f'<button type="button" class="ask-show">{Th("tokens.show_answer", LANG)}</button>'
                f'<span class="ask-a" hidden><span class="ask-ap">{_md(a)}</span></span></aside>'), True

    def choose(self, bid, body, ctx):
        parts = [p.strip() for p in body.split("|")]
        if len(parts) < 4:
            self._err(bid, f"choose needs 'question | option | option | feedback': {{{{choose {body}}}}}")
        q, opts, fb = parts[0], parts[1:-1], parts[-1]
        right = [i for i, o in enumerate(opts) if o.endswith("*")]
        if len(right) != 1:
            self._err(bid, f"choose needs exactly one option marked * : {{{{choose {body}}}}}")
        cid = self._id("c")
        self.counts[bid]["interactive"] += 1
        btns = "".join(f'<button type="button" class="choose-o" data-right="{int(i == right[0])}">{_md(o.rstrip("*"))}</button>'
                       for i, o in enumerate(opts))
        return (f'<aside class="choose" id="{cid}" data-after="{ctx.get("last_hear", "")}"><p class="choose-q">{_md(q)}</p>'
                f'<span class="choose-os" role="group">{btns}</span><span class="choose-fb" hidden>{_md(fb)}</span></aside>'), True

    def demo(self, bid, body, ctx):
        did = body.strip()
        d = self.demo_specs.get(did)
        if not d:
            self._err(bid, f"no demo {did!r} in chapter.json demos (have {sorted(self.demo_specs)})")
        self.used_demos.add(did)
        self.counts[bid]["visual"] += 1
        self.counts[bid]["hear"] += 1
        self.counts[bid]["interactive"] += 1
        names = ",".join(v["name"] for v in d["pair"])
        labels = "|".join(esc(v["label"]) for v in d["pair"])
        return (f'<section class="demo in-scene" data-pair="{names}" data-labels="{labels}"><h4>{esc(d["title"])}</h4>'
                f'{self.render_md(d["block"])}</section>'), True

    def _excerpt(self, bid, ref, type_, vid, at=None):
        """the score in place (design cc59580): an excerpt of the guide's own engraving under the question, its box at its
        final size from the first paint (data-vb, the svg's viewBox); course.js fills it as it nears the viewport. "" when
        the track has no engraving here (the button then lights the guide below, as before)."""
        from . import excerpt as _ex
        t, svg = self.tracks.get(ref) or {}, self.score_svgs.get(ref)
        sc = t.get("score") or {}
        if not svg or not sc.get("measures"):
            return ""
        if ref not in self._sysinfo:
            self._sysinfo[ref] = _ex.systems(svg)
        info = self._sysinfo[ref]
        labels = {}
        for m in sc["measures"]:
            labels.setdefault(m[0], str(m[1]))
        ch = _ex.choose(info, type_, labels, at)
        if not ch:
            return ""
        src, _, dur = self._clip(bid, ref)
        first_t = {}
        for m in sc["measures"]:
            first_t.setdefault(str(m[1]), m[2])
        on = sorted(m[2] for m in sc["measures"] if m[0] in set(ch["measures"]))
        # the window: the bars' first pass, from the first bar's first onset to the first bar outside the range (a repeat
        # back to bar 1 after "bars 7-8" ends it; a repeat inside "bars 1-12" plays, as written); a window under 1 s
        # starts a bar or more earlier, so it can be heard. A bars:A-B target whose last bar ends on a D.C. / D.S.
        # follows the jump as written (to Fine, or the end), and Play says so (course-review's gate walk, P2-G1 and
        # L8 ex-v7). Sign and staff targets cover their shown systems' bars the same way.
        jump, play_from = None, None
        seq = sorted(sc["measures"], key=lambda m: m[2])
        if ch["bars"] and re.match(r"^bars:", type_):
            a, b = ch["bars"]
            last = next((m for m in seq if str(m[1]) == str(b)), None)
            jump = (info.get("jumps") or {}).get(last[0]) if last else None
        else:
            nums = sorted(int(labels[m]) for m in ch["measures"] if m in labels and str(labels[m]).isdigit())
            a, b = (nums[0], nums[-1]) if nums else (None, None)
        i0 = next((i for i, m in enumerate(seq) if a is not None and str(m[1]) == str(a)), None)
        t0 = seq[i0][2] if i0 is not None else (on[0] if on else 0.0)
        if jump:
            # to Fine: the next bar's first onset, or (the D.C. ends the piece) the last note's end plus 0.5 s (its ring), not the
            # record's end (L8 ex-v7: a 4.3 s silent tail after Fine; studio's SHIP gate, week 1)
            last_off = max((n[2] for n in sc.get("notes", [])), default=dur)
            t1 = first_t.get(str(b + 1), min(dur, last_off + 0.5))
        else:
            t1 = dur
            for m in seq[(i0 + 1 if i0 is not None else 0):]:
                if not (str(m[1]).isdigit() and a is not None and a <= int(m[1]) <= b):
                    t1 = m[2]
                    break
            k = i0
            while k is not None and k > 0 and t1 - t0 < 1.0:
                k -= 1
                t0 = seq[k][2]
            if k != i0 and ch["bars"] and str(seq[k][1]).isdigit() and int(seq[k][1]) < ch["bars"][0]:
                play_from = int(seq[k][1])      # Play starts a bar or more earlier: its words name the bars it plays
        if t1 <= t0:
            t1 = dur
        notes = [[n[0], n[1], n[2]] for n in sc.get("notes", []) if n[0] in ch["notes"]]
        y0, h = ch["vb"]
        words = _ex.strings(ch["bars"], LANG, jump)      # one bar, a range, or none known (i18n-es b2372e0); a D.C./D.S. named
        if play_from is not None:      # course-review SHIP P3-S2 (L4 ex-v25: "Play this bar", bars 7-8 played; week 1)
            words["play"] = _ex.strings((play_from, ch["bars"][1]), LANG, jump)["play"]
        aria = words["aria"]
        more = (f' <a class="hl-more" href="#lg" data-sm-highlight="{esc(ref)} {esc(type_)}">{esc(words["more"])}</a>'
                if ch["more"] else "")
        first_bar = re.match(r"^bars:(\d+)-", type_) or (re.match(r"(\d+)", at) if at else None)
        rng = f" data-range={ch['bars'][0]}-{ch['bars'][1]}" if first_bar and ch["bars"] else ""      # Q-INPLACE: the window holds only these bars
        # an <aside>, not a div (page.py's story() drops every div but a plate's .rp-box) nor a figure (a figure inside the
        # highlight figure would end page.py's first-figure match early); role="group" with its label, so 71 of them are no
        # landmarks (design f02bcf7); the box keeps the plates' "scrolls sideways" label
        label = words["label"]
        return (f'<aside class="rd-plate hl-ex" id="ex-{vid}" role="group" aria-label="{esc(label)}" data-track="{esc(ref)}" data-src="{esc(src)}" data-t0="{round(t0 * 1000)}"'
                f' data-t1="{round(t1 * 1000)}" data-keep="{",".join(map(str, ch["keep"]))}" data-h0="{info["h"]:g}"'
                f' data-sfx="{esc(info["suffix"])}"{f" data-bar={first_bar.group(1)}" if first_bar else ""}{" data-window" if ch.get("window") else ""}'
                f'{rng}{f" data-jump={jump}" if jump else ""}'
                f" data-notes='{json.dumps(notes, separators=(',', ':'))}'>"
                f'<div class="rp-box rp-wide" data-scroll-label="{esc(aria)}">'
                f'<svg class="rp-svg" viewBox="0 {y0:g} {info["w"]:g} {h:g}" style="--pw:{info["w"]:g}" aria-hidden="true"></svg></div>'
                f'<p class="rp-acts hl-acts"><button type="button" class="hl-play" aria-pressed="false" data-mt-play><span class="rp-i" aria-hidden="true"></span><span class="rp-l">{esc(words["play"])}</span></button>{more}</p></aside>')

    def visual(self, bid, body, ctx):
        spec, _, rest_txt = body.partition("|")
        target, _, answer = rest_txt.partition("|")      # "Listen for ..." above the aid; the answer after playback
        parts = spec.split()
        if len(parts) < 2:
            self._err(bid, f"visual needs a kind and a source: {{{{visual {body}}}}}")
        kind, ref, rest = parts[0], parts[1], parts[2:]
        if kind == "highlight":    # Reading music: lights one kind of sign on the page's own guide score (studio 5381bab)
            if ref not in self.tracks or not rest:
                self._err(bid, f"visual highlight needs this page's track and a sign type: {{{{visual highlight TRACK TYPE | target | answer}}}}")
            if not target.strip():
                self._err(bid, "visual highlight needs a target: {{visual highlight TRACK TYPE | Look for ... | answer}}")
            self.counts[bid]["visual"] += 1
            self.counts[bid]["interactive"] += 1
            vid = self._id("v")
            ans = (f'<figcaption class="vis-answer" hidden><span class="vis-answer-k mono">{Th("tokens.answer_label", LANG)}</span> {_md(answer)}</figcaption>'
                   if answer.strip() else "")
            # at:N: show the system with bar N; at:A-B: the systems with bars A to B (design SHIP P2-1, week 1)
            from . import excerpt as _exm
            at = next((x[3:] for x in rest[1:] if _exm.AT_RE.match(x)), None)
            ex = self._excerpt(bid, ref, rest[0], vid, at)
            return (f'<figure class="vis vis-highlight" id="{vid}"{self.era}{f" data-hl-ex=ex-{vid}" if ex else ""}><span class="vis-target">{_md(target)}</span>'
                    f'{ex}<button type="button" class="hl-btn" data-sm-highlight="{esc(ref)} {esc(rest[0])}">{Th("tokens.highlight_button", LANG)}</button>{ans}</figure>'), True
        if ref.startswith("ch:") and ref not in self.tracks:     # another chapter's record (chapter 13)
            slug, _, tid = ref[3:].partition("/")
            full = self.external_full(slug, tid)
            if full is None:      # that chapter is not built yet: the target and answer stay, no drawing
                return f'<p class="vis-off">{_md(target)}</p>', True
            self.tracks[ref] = full
        vid = self._id("v")
        opts = dict(p.split("=", 1) for p in rest if "=" in p and not p.startswith("@"))
        spans = [p for p in rest if SPAN.match(p)]
        span = spans[0] if spans else None
        if kind == "beats":
            data = self._beats(bid, ref, span, int(opts.get("group", 0)))
        elif kind == "contour":
            data = self._contour(bid, ref, span, int(opts["staff"]) if "staff" in opts else None)
        elif kind == "form":
            data = self._form(bid, ref, span)
        elif kind == "wave":
            data = self._wave(bid, ref, span, [p for p in rest if p.startswith("@")], body)
        elif kind == "spot":       # SpotIt: tap each ONE, scored against the measured downbeats in the span
            b = self._beats(bid, ref, span, int(opts.get("group", 0)))
            ones = [x for i, x in enumerate(b["beats"]) if (i - b.get("phase", 0)) % b["group"] == 0]
            data = {"src": b["src"], "t0": b["t0"], "t1": b["t1"], "targets": ones}
            self.counts[bid]["interactive"] += 1
        elif kind == "voices":     # one band per voice, the subject marked at each entry (track "voices" in chapter.json)
            data = self._voices(bid, ref, span)
            self.counts[bid]["interactive"] += 1      # each entry plays on its own (course.js)
        elif kind == "ab":
            if len(parts) < 3:
                self._err(bid, "visual ab needs two demos: {{visual ab demo-A demo-B}}")
            data = {"a": self._contour(bid, parts[1], None), "b": self._contour(bid, parts[2], None),
                    "la": self.demos[parts[1][5:]].get("label", parts[1]), "lb": self.demos[parts[2][5:]].get("label", parts[2])}
            self.counts[bid]["interactive"] += 1
        else:
            self._err(bid, f"unknown visual kind {kind!r} (beats, contour, form, wave, ab, spot, voices)")
        data["kind"] = kind
        self.vis[vid] = data
        self.counts[bid]["visual"] += 1
        if not target.strip():
            self._err(bid, f"visual needs a listening target: {{{{visual {spec.strip()} | Listen for ... | answer}}}}")
        ans = (f'<figcaption class="vis-answer" hidden><span class="vis-answer-k mono">{Th("tokens.answer_label", LANG)}</span> {_md(answer)}</figcaption>'
               if answer.strip() else "")
        tie = "" if kind == "voices" else ctx.get("last_hear", "")     # a voices aid plays its own (longer) span
        return (f'<figure class="vis vis-{kind}" id="{vid}" data-vis="{vid}" data-for="{tie}"{self.era}>'
                f'<span class="vis-target">{_md(target)}</span><span class="vis-box" aria-hidden="true"></span>{ans}</figure>'), True

    # ---- visual data ----
    def _beats(self, bid, ref, span, group):
        if ref.startswith("demo-"):
            d = self.demos.get(ref[5:]) or self._err(bid, f"no demo variant {ref[5:]!r}")
            spb = 60 / d["tempo"]
            g = group or d.get("beat_group", 4)
            return {"src": d["file"], "t0": 0, "t1": d["seconds"], "group": g,
                    "beats": [round(i * spb, 3) for i in range(int(d["beats"]))]}
        src, a, b = self._clip(bid, ref, span)
        t = self.tracks[ref]
        sc = t.get("score") or {}
        if sc.get("measures"):      # a synced score: its bar starts are the measured downbeats
            downs = sorted({round(m[2], 3) for m in sc["measures"]})
        else:                       # else the quiz's downbeat targets, or chapter.json track "beats"
            downs = sorted({round(x / 1000, 3) for x in (t.get("quiz") or {}).get("targets", [])} | set(t.get("beats", [])))
        if len(downs) < 2:
            self._err(bid, f"visual beats {ref}: no measured downbeats (quiz targets or chapter.json track beats)")
        if not group:
            self._err(bid, f"visual beats {ref}: say group=N (beats in a bar)")
        bar = statistics.median(y - x for x, y in zip(downs, downs[1:]))
        lo, hi = downs[0] - EXTRAPOLATE_BARS * bar, downs[-1] + EXTRAPOLATE_BARS * bar
        if a < lo - 0.01 or b > hi + 0.01:
            self._err(bid, f"visual beats {ref} {span}: measured downbeats cover only {lo:.1f}-{hi:.1f} s")
        grid = list(downs)
        while grid[0] - bar >= a - bar:
            grid.insert(0, round(grid[0] - bar, 3))
        while grid[-1] <= b:
            grid.append(round(grid[-1] + bar, 3))
        beats = []
        for x, y in zip(grid, grid[1:]):
            beats += [round(x + (y - x) * k / group, 3) for k in range(group)]
        beats = [x for x in beats if a - 0.02 <= x <= b]
        first_down = min(range(len(beats)), key=lambda i: min(abs(beats[i] - d) for d in grid)) if beats else 0
        return {"src": src, "t0": a, "t1": b, "group": group, "beats": beats, "phase": first_down % group}

    def _contour(self, bid, ref, span, staff=None):
        if ref.startswith("demo-"):
            d = self.demos.get(ref[5:]) or self._err(bid, f"no demo variant {ref[5:]!r}")
            spb = 60 / d["tempo"]
            vel = sorted(n[3] for n in d["melody"] if len(n) > 3) if d.get("show_accents") else []
            med = vel[len(vel) // 2] if vel else 0       # "show_accents": a note 20 or more above the median velocity is drawn taller
            notes = [[round(n[0] * spb, 3), round(n[1] * spb, 3), n[2]] + ([1] if len(n) > 3 and vel and n[3] >= med + 20 else [])
                     for n in d["melody"]]
            acc = [[round(b * spb, 3), round(dur * spb, 3), p] for b, dur, p, *_ in d.get("accomp", [])]
            return {"src": d["file"], "t0": 0, "t1": d["seconds"], "notes": notes, "accomp": acc,     # the beat grid shows the metre
                    "beats": [round(i * spb, 3) for i in range(int(d["beats"]) + 1)], "group": d.get("beat_group", 4),
                    "unpitched": d.get("program") == "drums"}     # a drum demo (the clave): its bars are strokes, not pitches
        src, a, b = self._clip(bid, ref, span)
        sc = self.tracks[ref].get("score")
        if not sc:
            self._err(bid, f"visual contour {ref}: the track has no synced score (use a demo)")
        notes = [[round(n[1], 3), round(max(0.05, n[2] - n[1]), 3), int(n[3])] for n in sc["notes"]
                 if a <= n[1] < b and (staff is None or (len(n) > 4 and n[4] == staff))]     # staff=1 the top staff (voice)
        if not notes:
            self._err(bid, f"visual contour {ref} {span}: no score notes in the span")
        return {"src": src, "t0": a, "t1": b, "notes": notes}

    def _voices(self, bid, ref, span):
        src, a, b = self._clip(bid, ref, span)
        t = self.tracks[ref]
        sc, vd = t.get("score"), t.get("voices")
        if not sc or not vd:
            self._err(bid, f"visual voices {ref}: needs a synced score and a chapter.json track \"voices\" (scripts/fugue-voices.py)")
        upper = {(round(x, 2), int(p)) for x, p in vd["upper"]}
        names = vd["names"]
        voices, seen = {nm: [] for nm in names}, set()
        for n in sc["notes"]:
            if not a <= n[1] < b:
                continue
            note, k = [round(n[1], 3), round(max(0.05, n[2] - n[1]), 3), int(n[3])], (round(n[1], 2), int(n[3]))
            if len(n) > 4 and n[4] == 2:
                voices[names[2]].append(note)
            elif k in upper:
                voices[names[0]].append(note); seen.add(k)
            else:
                voices[names[1]].append(note)
        lost = sorted(k for k in upper if a <= k[0] < b and k not in seen)
        if lost:
            self._err(bid, f"visual voices {ref}: {len(lost)} upper-voice notes not in the score, e.g. {lost[:3]}")
        ents = [e for e in vd["entries"] if e["t0"] < b and e["t1"] > a]
        return {"src": src, "t0": a, "t1": b, "voices": [{"name": nm, "notes": voices[nm]} for nm in names], "entries": ents}

    def _form(self, bid, ref, span):
        src, a, b = self._clip(bid, ref, span)
        t = self.tracks[ref]
        secs = [{"k": s["k"], "label": s["label"], "t0": max(a, s["t0"]), "t1": min(b, s["t1"]), **({"short": s["short"]} if s.get("short") else {})}
                for s in t["sections"] if s["t1"] > a and s["t0"] < b]
        if not secs:
            self._err(bid, f"visual form {ref}: no sections in the span")
        return {"src": src, "t0": a, "t1": b, "sections": secs}

    def _wave(self, bid, ref, span, marks, body):
        src, a, b = self._clip(bid, ref, span)
        t = self.tracks[ref]
        pk, dur = t["peaks"], t["duration"]          # [min, max] pairs flattened over the whole track
        n = len(pk) // 2
        i0, i1 = int(a / dur * n), max(int(a / dur * n) + 2, int(b / dur * n))
        cols = [[pk[2 * i], pk[2 * i + 1]] for i in range(i0, min(n, i1))]
        ms = []
        for m in marks:
            mo = re.match(r"@([\d.]+):(.+)", m)
            if not mo:
                self._err(bid, f"visual wave mark {m!r} (want @5.3:label, use _ for spaces)")
            x = float(mo.group(1))
            if not a <= x <= b:
                self._err(bid, f"visual wave mark at {x} s outside {span}")
            ms.append([x, mo.group(2).replace("_", " ")])
        return {"src": src, "t0": a, "t1": b, "cols": cols, "marks": ms}

    # ---- pass ----
    def extract(self, md, bid):
        """md -> md with placeholders; slots keep the HTML."""
        self.counts.setdefault(bid, {"hear": 0, "visual": 0, "interactive": 0})
        ctx = {}

        def sub(mo):
            k = mo.group(1)
            fn = getattr(self, k) if k in BASE_KINDS else (lambda b, body, c: TOKEN_HOOKS[k](self, b, body, c))
            out, block = fn(bid, mo.group(2).strip(), ctx)
            self.slots.append((out, block))
            return f"\u0000T{len(self.slots) - 1}\u0000"
        rx = TOKEN if not TOKEN_HOOKS else re.compile(r"\{\{(" + "|".join([*BASE_KINDS, *map(re.escape, TOKEN_HOOKS)]) + r")\s+(.*?)\}\}", re.S)
        return rx.sub(sub, md)

    def restore(self, h):
        def blk(mo):
            out, block = self.slots[int(mo.group(1))]
            return out
        h = re.sub(r'<p(?: class="[^"]*")?>\u0000T(\d+)\u0000</p>', blk, h)
        return re.sub(r"\u0000T(\d+)\u0000", blk, h)


def _md(t):
    """The renderer's inline rules (**bold**, *italic*) for text inside tokens."""
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t.strip())
    return re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", t)


def _mmss(s):
    s = max(0, int(round(s)))
    return f"{s // 60}:{s % 60:02d}"
