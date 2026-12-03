// frame.mjs: ST6 (design's ruling on the studio sheet, 6430372; the piece views at 390 scaled the whole score down to
// fit, staff lines 2.8 px apart), on a piece view at a phone's width:
// - the staff lines FRAME_FLOOR px or more apart (the desktop staff size);
// - the page no wider than the screen;
// - where the score is wider than its frame: the frame scrolls sideways, not up and down (every staff at full height),
//   a vertical swipe passes to the page (touch-action pan-x pan-y), a "more" cue marks the side with more score, and the
//   frame takes focus (its arrow keys scroll it);
// - ST6-A (design's gate on 96213f9): a frame scrolls only where the music runs past it, and not on into blank paper;
//   no "more" cue where it does not scroll;
// - (design's gate on 96213f9) no caption is seen cut at the frame's edge ("The model con"): one that would be waits,
//   faded out, until the frame scrolls it fully into view;
// - ST6-B (design's gate on 4ab387e): on a phone no frame is capped in height, a fitted one too: no scroll of its own and
//   no staff below its bottom edge (the compare panes' frames too);
// - (design's gate on bf606af) a phone frame keeps at most UNDER_MAX px of paper under its last ink (it kept 42-50, the
//   page's bottom margin and the desktop's fade room); the compare pane that is not playing while the other plays has
//   no notes lit;
// - ST7-A (design's gate on 51828c3): a frame that scrolls keeps room under its last staff for the "more" cue: the cue's
//   word at the frame's foot touches no ink of the last system (it sat on the last system's stems and noteheads once the
//   paper went), and it keeps at most UNDER_WIDE px of paper there;
// - follow: after a mid seek, playing, a lit note lies inside the frame; paused, a reader's scroll of the frame stays
//   where the reader left it; playing again, a lit note is back inside the frame.
export const FRAME_FLOOR = 3.95;  // design's probes' floor for 4 px (screen rounding)

export function frameMeasure() {
  const box = document.querySelector('.stage .score'), svg = box && box.querySelector('svg');
  if (!svg) return null;
  // every page of the engraving (a long piece is drawn as several <svg>s): the smallest staff gap of any page
  const pages = [...box.querySelectorAll(':scope > svg')];
  const gapOf = s => {
    const st = s.querySelector('g.staff');
    const ys = st ? [...st.querySelectorAll(':scope > path')].map(q => q.getBoundingClientRect()).filter(r => r.width > 20).map(r => (r.top + r.bottom) / 2).sort((a, b) => a - b) : [];
    return ys.length >= 5 ? +((ys[4] - ys[0]) / 4).toFixed(2) : null;
  };
  const gaps = pages.map(gapOf).filter(x => x != null), gap = gaps.length ? Math.min(...gaps) : null;
  const cs = getComputedStyle(box), cue = box.parentElement && box.parentElement.querySelector('.more-cue.r');
  // the music's right end in the frame's scroll coordinates: its notes and barlines
  const br = box.getBoundingClientRect(), ink = [...box.querySelectorAll('svg g.note, svg g.barLine')].map(e => e.getBoundingClientRect()).filter(r => r.width || r.height);
  // a prompt or model caption (a sample started from a corpus prompt) seen cut at the frame's left or right edge as it stands
  // (a caption faded out while it straddles the edge is not seen cut)
  const cr = br.left + box.clientWidth, capCut = [...svg.querySelectorAll('text.pm-label')].some(c => {
    const q = c.getBoundingClientRect();
    return q.width > 0 && getComputedStyle(c).opacity !== '0' && ((q.left < cr && q.right > cr + 1) || (q.left < br.left - 1 && q.right > br.left));
  });
  const end = ink.length ? Math.round(Math.max(...ink.map(r => r.right)) - br.left + box.scrollLeft) : null;
  return {
    gap, page: document.documentElement.scrollWidth, screen: innerWidth,
    wider: pages.some(s => s.getBoundingClientRect().width > box.clientWidth + 1), pages: pages.length,
    scrolls: box.scrollWidth > box.clientWidth + 1, vscroll: box.scrollHeight > box.clientHeight + 1,
    cue: !!cue && !cue.hidden && cue.getClientRects().length > 0 && cue.textContent.trim() === (window.MT_I18N ? MT_I18N.t('app.score.more_right') : cue.textContent).trim() && /\S/.test(cue.textContent),  // its word in the page's language
    focus: box.tabIndex >= 0, touch: cs.touchAction, cw: box.clientWidth, sw: box.scrollWidth, end, capCut,
    clip: Math.round(pages[pages.length - 1].getBoundingClientRect().bottom - br.bottom),  // CSS px of score below the frame's bottom edge
    under: ink.length ? Math.round(br.bottom - Math.max(...ink.map(r => r.bottom))) : null,  // paper under the last ink
    cueInk: cueOnInk(box),
  };
  function cueOnInk(b) {  // a shown "more" cue's word over the ink of the frame's last system
    const ps = [...b.querySelectorAll(':scope > svg')], sy = ps.length ? [...ps[ps.length - 1].querySelectorAll('g.system')] : [], last = sy[sy.length - 1];
    if (!last || !b.parentElement) return false;
    const lr = [...last.querySelectorAll('g.measure > :not(.mband)')].map(e => e.getBoundingClientRect()).filter(r => r.width || r.height);
    // the word at the frame's foot, where a short frame (or the end of a tall one) puts it; in a tall frame the word
    // stays at 45vh, over whatever system is there (not ST7-A: the same on bf606af, design's gate on 51828c3)
    const fb = b.getBoundingClientRect().bottom;
    return [...b.parentElement.querySelectorAll(':scope > .more-cue')].filter(c => !c.hidden).some(c => {
      const q = c.querySelector('span').getBoundingClientRect();
      return q.bottom >= fb - 20 && lr.some(r => r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top);
    });
  }
}
export const PHONE = 700;  // widths below this are phones: the ST6 frame rules apply
export const UNDER_MAX = 30;
export const UNDER_WIDE = 44;  // a frame that scrolls: the cue's room (its word 14-26 px over the frame's bottom) and a gap
const phoneOk = m => m.screen >= PHONE || (!m.vscroll && m.clip <= 1 && !m.cueInk && (m.under == null || m.under <= (m.scrolls ? UNDER_WIDE : UNDER_MAX)));
export const TAIL_MAX = 40;  // CSS px of paper past the music's end where the frame scrolls (the page's right margin)
export const frameOk = m => !!m && m.gap != null && m.gap >= FRAME_FLOOR && m.page <= m.screen &&
  (!m.wider || (m.scrolls && !m.vscroll && m.cue && m.focus && /pan-x/.test(m.touch) && /pan-y/.test(m.touch))) &&
  phoneOk(m) && !m.capCut && (m.scrolls || !m.cue) && (!m.scrolls || (m.end != null && m.end > m.cw - 4 && m.sw - m.end <= TAIL_MAX));

// a caption faded out at the frame's edge shows again once the frame is scrolled to put it fully in view
export async function capReturns() {
  const box = document.querySelector('.stage .score'), cut = box ? [...box.querySelectorAll('text.pm-label.cut')] : [];
  if (!cut.length) return null;
  const wait = ms => new Promise(r => setTimeout(r, ms)), x0 = box.scrollLeft, out = [];
  for (const c of cut) {
    const br = box.getBoundingClientRect(), q = c.getBoundingClientRect();
    box.scrollLeft = box.scrollLeft + q.left - br.left - (box.clientWidth - q.width) / 2; await wait(450);
    out.push(getComputedStyle(c).opacity === '1');
  }
  box.scrollLeft = x0; await wait(300);
  return out.every(Boolean);
}

export async function frameFollow() {
  const pl = window.studio && window.studio.player, box = document.querySelector('.stage .score');
  if (!pl || !box || !box.querySelector('svg')) return null;
  const wait = ms => new Promise(r => setTimeout(r, ms));
  // within 3 s of play, a lit note's box inside the frame (true); lit notes seen but never inside (false); none lit (null).
  // Polled from play on: a short piece's notes can all sound in its first second, its recording running on after them.
  const inFrame = async () => {
    let seen = false;
    for (let k = 0; k < 20; k++) {
      await wait(150);
      const on = [...box.querySelectorAll('g.note.on')], br = box.getBoundingClientRect();
      if (on.length) seen = true;
      // inside the frame both ways (ST6-B: a capped frame's lowest staves sounded out of sight below its edge)
      if (on.length && on.every(n => { const r = n.getBoundingClientRect(); return !r.width || (r.top >= br.top - 1 && r.bottom <= br.bottom + 1); }) &&
        on.some(n => { const r = n.getBoundingClientRect(); return r.width && r.left >= br.left - 1 && r.right <= br.right + 1; })) return true;
    }
    return seen ? false : null;
  };
  const P = window.studio.piece, mid = P && P.on && P.on.length ? P.on[Math.floor(P.on.length / 2)] : pl.dur / 2;  // the middle note's onset (the recording's middle may be a rest)
  pl.seek(mid); await pl.play();
  const played = await inFrame();
  pl.pause(); await wait(300);
  // paused: back to the middle note (a paused seek moves nothing), then the reader scrolls the frame away from it
  pl.seek(mid); await wait(300);
  const max = box.scrollWidth - box.clientWidth, to = box.scrollLeft > max / 2 ? 0 : max;
  box.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); box.scrollLeft = to; await wait(200);
  const left = box.scrollLeft; await wait(1500);
  const kept = Math.abs(box.scrollLeft - left) < 2;
  await pl.play();
  const resumed = await inFrame();
  pl.pause();
  return { wide: max > 1, played, kept, resumed };
}
export const followOk = f => !!f && (!f.wide || (f.played === true && f.kept && f.resumed === true));

// ST6-B: each compare pane's frame on a phone: no scroll of its own, no staff below its bottom edge
export function paneMeasure() {
  return [...document.querySelectorAll('.pane div.score')].filter(b => b.querySelector('svg')).map(b => {
    const br = b.getBoundingClientRect(), sr = b.querySelector('svg').getBoundingClientRect();
    return { vscroll: b.scrollHeight > b.clientHeight + 1, clip: Math.round(sr.bottom - br.bottom), h: Math.round(sr.height), cueInk: cueOnInk(b) };
  });
  function cueOnInk(b) {  // as in frameMeasure (ST7-A): a shown "more" cue's word over the ink of the frame's last system
    const ps = [...b.querySelectorAll(':scope > svg')], sy = ps.length ? [...ps[ps.length - 1].querySelectorAll('g.system')] : [], last = sy[sy.length - 1];
    if (!last || !b.parentElement) return false;
    const lr = [...last.querySelectorAll('g.measure > :not(.mband)')].map(e => e.getBoundingClientRect()).filter(r => r.width || r.height);
    // the word at the frame's foot, where a short frame (or the end of a tall one) puts it; in a tall frame the word
    // stays at 45vh, over whatever system is there (not ST7-A: the same on bf606af, design's gate on 51828c3)
    const fb = b.getBoundingClientRect().bottom;
    return [...b.parentElement.querySelectorAll(':scope > .more-cue')].filter(c => !c.hidden).some(c => {
      const q = c.querySelector('span').getBoundingClientRect();
      return q.bottom >= fb - 20 && lr.some(r => r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top);
    });
  }
}
export const paneOk = ps => ps.length > 0 && ps.every(q => !q.vscroll && q.clip <= 1 && !q.cueInk);
// play the first pane, then the second: the first, paused by the second's start, shows no lit notes
export async function paneLit() {
  const wait = ms => new Promise(r => setTimeout(r, ms)), btn = [...document.querySelectorAll('.pane .mini .pbtn')], panes = [...document.querySelectorAll('.pane')];
  if (btn.length < 2) return null;
  const lit = k => panes[k].querySelectorAll('g.note.on').length;
  btn[0].click(); await wait(2500); const a = lit(0);
  btn[1].click(); await wait(2000); const after = lit(0), b = lit(1);
  btn[1].click(); await wait(300);
  return { aPlaying: a, aAfterB: after, bPlaying: b };
}

// on every piece view of the story with a score, at one width (qa-regress: 390 and 320)
export async function storyFrames(w, vp, page, base, chk) {
  const p = await page(vp, base + 'story/index.html', 1500).catch(() => null);
  if (!p) { chk('ST6 piece views: desktop staff size in a sideways frame', w, 0, true, null, 'no story in this tree'); return; }
  const ids = await p.evaluate(() => window.__studioIndex.pieces.filter(e => e.n_notes > 0 && !(e.render && e.render.error)).map(e => e.id));
  const bad = [], badF = []; let n = 0, wide = 0, minGap = null, faded = 0;
  for (const id of ids) {
    await p.evaluate(id => { location.hash = '#/p/' + encodeURIComponent(id); }, id);
    await p.waitForSelector('.stage .score svg', { timeout: 20000 }).catch(() => {}); await p.waitForTimeout(800);
    const m = await p.evaluate(frameMeasure).catch(() => null);
    if (!m) continue;
    n++; if (m.wider) wide++; if (m.gap != null) minGap = minGap == null ? m.gap : Math.min(minGap, m.gap);
    const back = await p.evaluate(capReturns).catch(e => String(e));  // null: no caption faded out at rest
    if (back != null) faded++;
    if (!frameOk(m) || (back != null && back !== true)) bad.push({ id: id.split('-').pop(), ...m, back });
    const f = await p.evaluate(frameFollow).catch(e => ({ err: String(e) }));
    if (!followOk(f)) badF.push({ id: id.split('-').pop(), ...f });
  }
  chk(`ST6 piece views: staff lines ${FRAME_FLOOR}+ px apart, page within the screen, a sideways frame with its cue where wider, scrolling only as far as the music runs, at most ${UNDER_MAX} px of paper under the last ink (${UNDER_WIDE} where the frame scrolls, its cue's word clear of the last system) (${n} views, ${wide} framed, smallest gap ${minGap}, ${faded} with a caption faded out at the edge until scrolled in)`, w, n, !bad.length, { n: bad.length, first: bad.slice(0, 4) }, 'no piece view');
  chk(`ST6 follow: playing after a mid seek the lit note is in the frame; a paused reader's scroll stays; play resumes (${n} views)`, w, n, !badF.length, { n: badF.length, first: badF.slice(0, 4) }, 'no piece view');
  // the compare panes, with the two tallest one-system pieces (design's ST6-B views) and the tallest pieces overall
  const tall = await p.evaluate(() => window.__studioIndex.pieces.filter(e => e.n_notes > 0 && !(e.render && e.render.error)).map(e => e.id));
  const pick = ['s1422311', 's10410883'].map(s => tall.find(id => id.endsWith('-' + s))).filter(Boolean);
  if (pick.length === 2) {
    await p.evaluate(([a, b]) => { location.hash = `#/compare/${encodeURIComponent(a)}/${encodeURIComponent(b)}`; }, pick);
    await p.waitForSelector('.pane .score svg', { timeout: 20000 }).catch(() => {}); await p.waitForTimeout(1500);
    const ps = await p.evaluate(paneMeasure).catch(() => []);
    chk('ST6-B compare panes on a phone: no inner scroll, no staff below the frame, no cue on the last system (s1422311 / s10410883)', w, ps.length, paneOk(ps), ps, 'no compare panes');
    const pl = await p.evaluate(paneLit).catch(e => ({ err: String(e) }));
    chk('Compare: the pane not playing while the other plays has no notes lit', w, pl && pl.aPlaying != null ? 1 : 0, !!pl && pl.aPlaying > 0 && pl.aAfterB === 0, pl, 'no compare players');
  } else chk('ST6-B compare panes on a phone: no inner scroll, no staff below the frame (s1422311 / s10410883)', w, 0, true, null, 'pieces not in this tree');
  await p._close();
}
