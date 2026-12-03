"""H3 (extended / jazz-adjacent harmony) and H4 (blues) detectors.

All rates are per piece. Roman-numeral degrees are taken relative to the *local* key of the bar (8-bar
Krumhansl-Schmuckler window). Rules encoded here, with their pre-1910 precedents, are documented in
eval/PREREGISTRATION.md section "Feature definitions".
"""

from __future__ import annotations

import numpy as np

from ..theory import (
    DOMINANT_QUALITIES,
    EXTENDED_QUALITIES,
    MAJORISH,
    SEVENTH_QUALITIES,
    Analysis,
    Chord,
)

STEPS = "CDEFGAB"


def _is_phrase_end(a: Analysis, c: Chord) -> bool:
    """Chord sounding at the end of the piece or at a section end (repeat sign or volta end)."""
    bars = a.piece.bars
    if c.bar >= len(bars) - 1:
        return True
    b = bars[c.bar]
    return b.repeat_end or (c.bar + 1 < len(bars) and bars[c.bar + 1].repeat_start)


def _last_chord_in_bar(chords: list[Chord], i: int) -> bool:
    return i == len(chords) - 1 or chords[i + 1].bar != chords[i].bar


def _interval_above(spell_lo: tuple[str, int], spell_hi: tuple[str, int]) -> tuple[int, int]:
    """(letter steps, semitones) from spell_lo up to spell_hi within an octave."""
    from ..piece import STEP_SEMI

    steps = (STEPS.index(spell_hi[0]) - STEPS.index(spell_lo[0])) % 7
    semis = (STEP_SEMI[spell_hi[0]] + spell_hi[1] - STEP_SEMI[spell_lo[0]] - spell_lo[1]) % 12
    return steps, semis


def classify_bII7(a: Analysis, chords: list[Chord], i: int) -> str | None:
    """Classify a dominant-quality chord whose root falls a semitone to the next chord.

    Returns one of:
      * "tritone_sub": dominant 7th on bII resolving to the local tonic, spelled as a minor 7th above the root
        (e.g. Db-F-Ab-Cb -> C). The jazz reading.
      * "aug6": the same sonority spelled with an augmented 6th above the bass (Db-F-Ab-B) or resolving to the
        local *dominant* (bVI(+6) -> V, or bII(+6) -> I that is then followed by V-I, i.e. I is a cadential 6/4).
        Present since the 18th century; never counted as invention.
      * "ambiguous": neither reading is clear (no spelling information, target not tonic or dominant).
      * None: not a half-step-down resolution of a dominant-quality chord.
    """
    c = chords[i]
    if c.quality not in DOMINANT_QUALITIES or i + 1 >= len(chords):
        return None
    nxt = chords[i + 1]
    if (c.root - nxt.root) % 12 != 1 or abs(c.start + c.dur - nxt.start) > 1e-6:
        return None
    key = a.local_keys[min(nxt.bar, len(a.local_keys) - 1)]
    # spelling: find the spelled root and the spelled tone 10 semitones above it
    root_sp = [s for s in c.spells if (_spc(s) == c.root)]
    sev_sp = [s for s in c.spells if (_spc(s) == (c.root + 10) % 12)]
    spelled_aug6 = spelled_min7 = False
    for r in root_sp:
        for t in sev_sp:
            steps, semis = _interval_above(r, t)
            if semis == 10 and steps == 5:
                spelled_aug6 = True
            elif semis == 10 and steps == 6:
                spelled_min7 = True
    target_is_tonic = nxt.root == key.tonic
    target_is_dominant = nxt.root == (key.tonic + 7) % 12
    # cadential 6/4 test: target followed directly by a dominant chord on the target's fifth
    followed_by_v = i + 2 < len(chords) and chords[i + 2].root == (nxt.root + 7) % 12 and (
        chords[i + 2].quality in DOMINANT_QUALITIES or chords[i + 2].quality == "maj"
    )
    if spelled_aug6 or target_is_dominant or (target_is_tonic and followed_by_v and nxt.bass == (nxt.root + 7) % 12):
        return "aug6"
    if target_is_tonic and (spelled_min7 or not sev_sp):
        return "tritone_sub" if spelled_min7 else "ambiguous"
    return "ambiguous"


def _spc(s: tuple[str, int]) -> int:
    from ..piece import STEP_SEMI

    return (STEP_SEMI[s[0]] + s[1]) % 12


def harmony_features(a: Analysis) -> dict[str, float]:
    chords = a.chords
    beats = a.beat_chords
    nbeats = len(beats)
    labelled = [l for l in beats if l is not None]
    out: dict[str, float] = {}
    nl = max(1, len(labelled))
    out["h3_labelled_beat_share"] = len(labelled) / max(1, nbeats)
    out["h3_seventh_beat_share"] = sum(1 for l in labelled if l[1] in SEVENTH_QUALITIES | EXTENDED_QUALITIES) / nl
    out["h3_extended_beat_share"] = sum(1 for l in labelled if l[1] in EXTENDED_QUALITIES) / nl
    out["h3_ninth_plus_beat_share"] = sum(1 for l in labelled if l[1] in {"dom11", "dom13", "dom7s11"}) / nl

    # five or more pitch classes, each sounding >= half the beat, including a 7th above some chord root
    w = a.beat_weights
    durs = np.array([b[1] for b in a.beats]) if a.beats else np.zeros(0)
    if len(w):
        strong = w >= 0.5 * durs[:, None]
        big = strong.sum(1) >= 5
        out["h3_five_pc_sonority_share"] = float(big.mean())
    else:
        out["h3_five_pc_sonority_share"] = 0.0

    # stable tonic 7th / added 6th at phrase ends
    ends = [(i, c) for i, c in enumerate(chords) if _is_phrase_end(a, c) and _last_chord_in_bar(chords, i)]
    stable7 = added6 = 0
    for i, c in ends:
        key = a.local_keys[min(c.bar, len(a.local_keys) - 1)]
        if c.root != key.tonic:
            continue
        if c.quality in {"dom7", "maj7", "min7", "maj9", "min9", "dom9", "dom13", "minmaj7"}:
            stable7 += 1
        elif c.quality == "maj6":
            added6 += 1
    out["h3_tonic_seventh_end_share"] = stable7 / max(1, len(ends))
    out["h3_tonic_added6_end_share"] = added6 / max(1, len(ends))
    out["h3_tonic_seventh_final"] = float(bool(ends) and ends[-1][1].root == a.global_key.tonic and
                                          ends[-1][1].quality in {"dom7", "maj7", "min7", "maj9", "min9", "dom9",
                                                                  "dom13", "maj6"})

    # dominant-seventh behaviour
    doms = [i for i, c in enumerate(chords) if c.quality in DOMINANT_QUALITIES]
    unresolved = 0
    for i in doms:
        if i + 1 >= len(chords):
            continue
        d = (chords[i + 1].root - chords[i].root) % 12
        # resolutions: down a 5th (up a 4th), deceptive (up a step), down a semitone, or same root
        if d not in (5, 2, 11, 0):
            unresolved += 1
    out["h3_unresolved_dom7_share"] = unresolved / max(1, len(doms))
    # chains of dominants: consecutive dominant-quality chords whose roots fall by fifths
    best = cur = 0
    chains3 = 0
    for i in range(len(chords)):
        if chords[i].quality in DOMINANT_QUALITIES:
            if cur and (chords[i - 1].root - chords[i].root) % 12 == 7 and chords[i - 1].quality in DOMINANT_QUALITIES:
                cur += 1
            else:
                cur = 1
            best = max(best, cur)
            if cur == 3:
                chains3 += 1
        else:
            cur = 0
    out["h3_dom_chain_max"] = float(best)
    out["h3_dom_chains_ge3_per100"] = 100.0 * chains3 / max(1, len(chords))
    # ii-V and ii-V-I
    iiv = iivi = 0
    iiv_chain_best = 0
    run = 0
    i = 0
    while i + 1 < len(chords):
        c1, c2 = chords[i], chords[i + 1]
        if c1.quality in {"min7", "min9", "min", "hdim7"} and c2.quality in DOMINANT_QUALITIES and \
                (c2.root - c1.root) % 12 == 5:
            iiv += 1
            if i + 2 < len(chords) and (chords[i + 2].root - c2.root) % 12 == 5:
                iivi += 1
            run += 1
            iiv_chain_best = max(iiv_chain_best, run)
            i += 2
            continue
        run = 0
        i += 1
    out["h3_iiV_per100"] = 100.0 * iiv / max(1, len(chords))
    out["h3_iiVI_per100"] = 100.0 * iivi / max(1, len(chords))
    out["h3_iiV_chain_max"] = float(iiv_chain_best)
    # bII7 -> I versus augmented sixths
    kinds = {"tritone_sub": 0, "aug6": 0, "ambiguous": 0}
    for i in range(len(chords)):
        k = classify_bII7(a, chords, i)
        if k:
            kinds[k] += 1
    out["h3_tritone_sub_per100"] = 100.0 * kinds["tritone_sub"] / max(1, len(chords))
    out["h3_aug6_halfstep_per100"] = 100.0 * kinds["aug6"] / max(1, len(chords))
    out["h3_bII7_ambiguous_per100"] = 100.0 * kinds["ambiguous"] / max(1, len(chords))
    # planing: >= 3 consecutive chords of one seventh/extended quality moving in parallel by step (1-2 semitones)
    plan = 0
    runlen = 1
    for i in range(1, len(chords)):
        p, c = chords[i - 1], chords[i]
        if c.quality == p.quality and c.quality in SEVENTH_QUALITIES | EXTENDED_QUALITIES and \
                min((c.root - p.root) % 12, (p.root - c.root) % 12) in (1, 2):
            runlen += 1
            if runlen == 3:
                plan += 1
        else:
            runlen = 1
    out["h3_planing_per100"] = 100.0 * plan / max(1, len(chords))
    return out


# ---------------------------------------------------------------------------------------------- H4 blues

# 12-bar template: allowed bar-level roots (semitones above the window's own tonic = root of its first bar).
# Roots ignore chord quality (I and i, IV and iv count alike), so the minor blues (i i i i / iv iv i i / bVI7 V7 i i)
# is covered by allowing bVI in bar 9. A bar's root is the chord with the most beat-time in it.
BLUES_12 = [
    {0}, {0, 5}, {0}, {0},
    {5}, {5}, {0}, {0, 9},
    {7, 2, 8}, {5, 7}, {0}, {0, 7},
]


def blues_12bar_matches(roots: list[int | None], min_match: int = 12) -> list[int]:
    """Start indices of 12 consecutive bars fitting the template in any transposition (strains are often in the
    trio's or another strain's key). Anchors: bar 5 on IV and bar 9 on V, ii or bVI, so a static passage cannot
    match. `roots` are absolute pitch classes per bar (None = no harmony)."""
    hits = []
    i = 0
    while i + 12 <= len(roots):
        if roots[i] is None:
            i += 1
            continue
        t = roots[i]
        win = [None if r is None else (r - t) % 12 for r in roots[i:i + 12]]
        ok = sum(1 for d, allowed in zip(win, BLUES_12) if d is not None and d in allowed)
        if ok >= min_match and win[4] == 5 and win[8] in (7, 2, 8):
            hits.append(i)
            i += 12
        else:
            i += 1
    return hits


def _letter_steps(lo: str, hi: str) -> int:
    return (STEPS.index(hi) - STEPS.index(lo)) % 7


def blues_features(a: Analysis) -> dict[str, float]:
    out: dict[str, float] = {}
    order = a.piece.expanded_bar_order()
    roots = a.bar_roots
    keys = a.local_keys
    g = a.global_key
    abs_roots: list[int | None] = []
    for b in order:
        r = roots[b] if b < len(roots) else None
        abs_roots.append(None if r is None else r[0])
    hits = blues_12bar_matches(abs_roots)
    out["h4_12bar_count"] = float(len(hits))
    out["h4_12bar_any"] = float(bool(hits))
    out["h4_12bar_bar_share"] = 12.0 * len(hits) / max(1, len(abs_roots))
    # stronger variant: dominant-quality harmony on I and IV inside matched choruses
    strong = 0
    for h in hits:
        win = order[h:h + 12]
        q = [roots[b][1] if roots[b] else None for b in win]
        if q[0] in DOMINANT_QUALITIES or q[4] in DOMINANT_QUALITIES:
            strong += 1
    out["h4_12bar_dom7_count"] = float(strong)

    # blue notes: b3 / b5 / b7 in the melody sounding against a major-quality tonic chord in a major key
    mel = a.melody
    chords = a.chords
    starts = np.array([c.start for c in chords]) if chords else np.zeros(0)
    n_mel = len(mel)
    b3 = b5 = b7 = 0
    for j, n in enumerate(mel):
        if not len(starts):
            break
        i = int(np.searchsorted(starts, float(n.onset), side="right")) - 1
        if i < 0:
            continue
        c = chords[i]
        if float(n.onset) >= c.start + c.dur:
            continue
        key = keys[min(c.bar, len(keys) - 1)]
        # the chord decides, not the key mode: a blues full of b3s is often key-found as minor
        if c.root != key.tonic or c.quality not in MAJORISH:
            continue
        iv = (n.pc - key.tonic) % 12
        if iv not in (3, 6, 10):
            continue
        nxt_mel = mel[j + 1] if j + 1 < len(mel) else None
        # spelling: a blue third/fifth/seventh is spelled as a lowered 3rd/5th/7th above the chord root's letter;
        # #2 and #4 (D#, F# over C) are chromatic passing or leading tones of classical harmony
        root_sp = [sp for sp in c.spells if (_spc(sp) == c.root)]
        want_steps = {3: 2, 6: 4, 10: 6}[iv]
        if n.spell is not None and root_sp and _letter_steps(root_sp[0][0], n.spell[0]) != want_steps:
            continue
        if iv in (3, 6) and nxt_mel is not None and nxt_mel.midi - n.midi == 1:
            continue  # rising a semitone: #2 -> 3 or #4 -> 5 whatever the spelling
        if iv == 3:
            b3 += 1
        elif iv == 6:
            b5 += 1
        else:
            # b7 over I is the classical V7/IV unless it is left unresolved (next chord not on IV)
            nxt = chords[i + 1] if i + 1 < len(chords) else None
            if nxt is None or (nxt.root - c.root) % 12 != 5:
                b7 += 1
    denom = max(1, n_mel)
    out["h4_blue3_per100"] = 100.0 * b3 / denom
    out["h4_blue5_per100"] = 100.0 * b5 / denom
    out["h4_blue7_per100"] = 100.0 * b7 / denom
    out["h4_blue_any_per100"] = 100.0 * (b3 + b5 + b7) / denom

    # minor-pentatonic melody share: 2-bar windows of a major-key piece whose melody pitch classes (>= 4 distinct)
    # all lie in the minor pentatonic on the tonic and include b3 or b7
    tonic_beats = [l for l in a.beat_chords if l is not None and l[0] == g.tonic]
    major_tonic = bool(tonic_beats) and sum(1 for l in tonic_beats if l[1] in MAJORISH) > 0.5 * len(tonic_beats)
    if major_tonic and mel:
        pent = {(g.tonic + i) % 12 for i in (0, 3, 5, 7, 10)}
        nb = len(a.piece.bars)
        by_bar: list[set[int]] = [set() for _ in range(nb)]
        for n in mel:
            by_bar[a.piece.bar_index_at(n.onset)].add(n.pc)
        wins = hit = 0
        for b in range(0, max(0, nb - 1)):
            pcs = by_bar[b] | by_bar[b + 1]
            if len(pcs) < 4:
                continue
            wins += 1
            if pcs <= pent and ({(g.tonic + 3) % 12, (g.tonic + 10) % 12} & pcs):
                hit += 1
        out["h4_minor_pent_window_share"] = hit / max(1, wins)
    else:
        out["h4_minor_pent_window_share"] = 0.0
    return out
