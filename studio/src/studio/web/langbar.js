/* MTLang (lang/1): the language picker for the shared chrome (design's picker spec, 2026-11-28; director: under 520 px
   the doors go into a Menu sheet in both languages; the choice is not stored and nothing redirects: the URL decides).
   Needs MT_I18N (web/i18n.js and the page's `lang` table) and nothing else.
   MTLang.bar({doors, sound, narrow, brand}) returns the elements for the bar's right group, to go after the doors and
   before the sound control: [the inline picker, the one-code link] (with sound already in the bar, they are put before
   it). With doors (the bar's <nav> of page links) it also makes a Menu (returned as .menu; with brand given and in the
   bar it is placed right after the brand mark, else the host places it). Call it once the bar is built (the elements
   given are in it); .update() re-applies the layout.
   - at 520 px and up (the narrow query does not match): nav[aria-label="Language · Idioma"] with "EN · ES": the page's
     own code aria-current="true" (weight 600, a 2 px underline at 0.5 opacity), the other a plain link
     <a lang hreflang href>; the dot aria-hidden; each code box at least 44 x 44 by padding. The Menu and the one-code
     link are hidden.
   - under 520 px (narrow, default '(max-width:519px)'): the bar shows [Menu] ... [the other code] [sound]: the doors nav
     moves into the Menu's sheet (one door per row, 44 px tall, the current one marked as the selected code is), with
     the full picker as its last row; the one-code link names its target in both languages (lang.to_other_aria).
     The sheet follows the sound sheet's pattern: anchored under the bar, Escape and an outside tap close it, focus
     moves in on open and back to Menu on close.
   The other language's href is the page's <link rel="alternate" hreflang="..">, with the current location.hash
   (updated on hashchange and on click). A page without its twin's alternate link gets no picker (the Menu still holds
   the doors). The narrow layout is a class (.mt-lang-narrow) set from the same media query, so CSS and behaviour agree.
   Ink: the bar's (currentColor); focus: a 2 px outline in currentColor, offset 2 px. */
(function () {
'use strict';
if (window.MTLang) return;
const T = (k, v) => (window.MT_I18N ? MT_I18N.t(k, v) : k);
const LANGS = ['en', 'es'];
const CSS = `.mt-lang-pick{display:inline-flex;align-items:center;margin-inline:-10px;color:inherit;font:inherit;white-space:nowrap}
.mt-lang-pick a{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;padding:0 10px;color:inherit;font-weight:400;text-decoration:none;box-sizing:border-box}
.mt-lang-pick a:hover,.mt-lang-pick a:focus-visible{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.22em}
.mt-lang-pick a[aria-current="true"]{font-weight:600;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:.3em;text-decoration-color:color-mix(in srgb,currentColor 50%,transparent)}
.mt-lang-pick .mt-lang-dot{flex:none}
.mt-lang-pick.mt-lang-narrow{display:none}
.mt-lang-other{display:none;align-items:center;justify-content:center;min-width:44px;min-height:44px;padding:0 6px;box-sizing:border-box;color:inherit;font:inherit;text-decoration:none;white-space:nowrap}
.mt-lang-other.mt-lang-narrow{display:inline-flex}
.mt-lang-other:hover{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.22em}
.mt-lang-menu{position:relative;display:none;align-items:center;color:inherit}
.mt-lang-menu.mt-lang-narrow{display:inline-flex}
.mt-lang-menu-btn{display:inline-flex;align-items:center;min-height:44px;min-width:44px;padding:0 10px;margin:0;border:0;background:none;color:inherit;font:inherit;cursor:pointer;white-space:nowrap}
.mt-lang-menu-btn[aria-expanded="true"]{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.22em}
.mt-lang-sheet{position:absolute;top:calc(100% + 10px);left:0;z-index:60;width:min(300px,calc(100vw - 16px));padding:6px 14px;display:flex;flex-direction:column;box-sizing:border-box;
  background:var(--paper,var(--bg,#FAF7F0));color:var(--ink,#1B1A17);box-shadow:var(--shadow-sheet,0 12px 32px -12px rgba(0,0,0,.35));border:1px solid var(--line,rgba(0,0,0,.12));font-size:1rem;text-align:left}
.mt-lang-sheet[hidden]{display:none}
.mt-lang-sheet .mt-lang-doors{display:flex;flex-direction:column;align-items:stretch;gap:0;margin:0;padding:0;font:inherit}
.mt-lang-sheet .mt-lang-doors > a{display:flex;align-items:center;min-height:44px;padding:0 4px;margin:0;color:inherit;font:inherit;font-weight:400;text-decoration:none;box-shadow:none;border-radius:0;background:none;white-space:normal}
.mt-lang-sheet .mt-lang-doors > a:hover,.mt-lang-sheet .mt-lang-doors > a:focus-visible{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.22em}
.mt-lang-sheet .mt-lang-doors > a[aria-current="page"]{font-weight:600;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:.3em;text-decoration-color:color-mix(in srgb,currentColor 50%,transparent)}
.mt-lang-sheet .mt-lang-doors > :not(a){display:none}
.mt-lang-sheet .mt-lang-pick{display:flex;margin:0 0 0 -6px;border-top:1px solid var(--line,rgba(0,0,0,.12))}
.mt-lang-pick a:focus-visible,.mt-lang-other:focus-visible,.mt-lang-menu-btn:focus-visible,.mt-lang-sheet a:focus-visible{outline:2px solid currentColor;outline-offset:2px;border-radius:2px}
@media (forced-colors:active){.mt-lang-pick a[aria-current="true"],.mt-lang-sheet .mt-lang-doors > a[aria-current="page"]{text-decoration-color:currentColor}}`;
function style() {
  if (document.getElementById('mt-lang-css')) return;
  const st = document.createElement('style'); st.id = 'mt-lang-css'; st.textContent = CSS; (document.head || document.documentElement).append(st);
}
const el = (tag, cls, attrs, text) => {
  const e = document.createElement(tag); if (cls) e.className = cls;
  for (const [k, v] of Object.entries(attrs || {})) if (v != null) e.setAttribute(k, v);
  if (text != null) e.textContent = text; return e;
};
// the page's language (MT_I18N's: window.MT_LANG, else <html lang>); the pseudo-language reads as English here
const here = () => { const l = window.MT_I18N ? MT_I18N.lang() : String(document.documentElement.getAttribute('lang') || 'en').toLowerCase(); return l.startsWith('es') ? 'es' : 'en'; };
// a language's page: the head's alternate link (its href as written: relative to the page), with the current hash
const alt = l => { const ln = document.querySelector(`link[rel~="alternate"][hreflang="${l}"]`); return ln ? ln.getAttribute('href') : null; };
const withHash = href => href.split('#')[0] + (location.hash || '');
const links = new Set();
const relink = () => { for (const a of links) a.setAttribute('href', withHash(a._mtHref)); };
window.addEventListener('hashchange', relink);
function codeLink(l, cls, attrs) {
  const a = el('a', cls, Object.assign({ lang: l, hreflang: l }, attrs || {}), T(`lang.code.${l}`));
  a._mtHref = alt(l) || (l === here() ? location.pathname.split('/').pop() || './' : null);
  if (a._mtHref == null) return null;
  links.add(a); a.setAttribute('href', withHash(a._mtHref));
  a.addEventListener('click', () => a.setAttribute('href', withHash(a._mtHref)), true);  // the hash at the moment of the click
  return a;
}
// "EN · ES": the page's own code selected, the other a link (null when the page has no twin)
function picker() {
  const cur = here();
  if (!LANGS.some(l => l !== cur && alt(l))) return null;
  const nav = el('nav', 'mt-lang-pick', { 'aria-label': T('lang.nav_aria') });
  LANGS.forEach((l, i) => {
    if (i) nav.append(el('span', 'mt-lang-dot', { 'aria-hidden': 'true' }, '·'));
    const a = codeLink(l, null, l === cur ? { 'aria-current': 'true' } : null);
    if (a) nav.append(a); else nav.append(el('span', null, { lang: l }, T(`lang.code.${l}`)));
  });
  return nav;
}
const MQ_DEFAULT = '(max-width:519px)';
const bar = (opts = {}) => {
  style();
  const cur = here(), other = LANGS.find(l => l !== cur);
  const MQ = typeof matchMedia === 'function' ? matchMedia(opts.narrow || MQ_DEFAULT) : null;
  const narrow = () => !!(MQ && MQ.matches);
  const inline = picker();
  const one = inline ? codeLink(other, 'mt-lang-other', { 'aria-label': T('lang.to_other_aria') }) : null;
  const out = [inline, one].filter(Boolean);
  out.menu = null;
  const doors = opts.doors || null;
  let wrap = null, btn = null, sheet = null, slot = null;
  if (doors) {
    wrap = el('div', 'mt-lang-menu');
    btn = el('button', 'mt-lang-menu-btn', { type: 'button', 'aria-haspopup': 'dialog', 'aria-expanded': 'false' }, T('lang.menu'));
    sheet = el('div', 'mt-lang-sheet', { role: 'dialog', 'aria-label': T('lang.sheet_aria') }); sheet.hidden = true;
    const sheetPick = picker();
    if (sheetPick) sheet.append(sheetPick);
    wrap.append(btn, sheet);
    slot = document.createComment('mt-lang doors');
    const isOpen = () => !sheet.hidden;
    const place = () => {  // keep the sheet on the screen: it opens from the Menu's left edge, shifted left if it would run past
      sheet.style.left = '0px';
      const r = sheet.getBoundingClientRect(), vw = document.documentElement.clientWidth || innerWidth;
      if (r.right > vw - 8) sheet.style.left = `${Math.round(vw - 8 - r.right)}px`;
    };
    const open = on => {
      sheet.hidden = !on; btn.setAttribute('aria-expanded', String(on));
      if (on) { place(); const f = sheet.querySelector('a[href],button'); if (f) f.focus(); }
    };
    const close = () => { if (!isOpen()) return; const back = sheet.contains(document.activeElement); open(false); if (back) btn.focus(); };
    btn.addEventListener('click', () => open(!isOpen()));
    document.addEventListener('pointerdown', e => { if (isOpen() && !wrap.contains(e.target)) close(); });
    wrap.addEventListener('keydown', e => { if (e.key === 'Escape' && isOpen()) { e.stopPropagation(); open(false); btn.focus(); } });
    wrap.addEventListener('focusout', e => { if (isOpen() && e.relatedTarget && !wrap.contains(e.relatedTarget)) open(false); });
    sheet.addEventListener('click', e => { if (e.target.closest('a[href]')) open(false); });  // a door or a hash link: the sheet closes
    out.menu = wrap;
    if (opts.brand && opts.brand.parentNode) opts.brand.after(wrap);
  }
  if (opts.sound && opts.sound.parentNode) opts.sound.before(...out);  // the right group: after the doors, before the sound control
  const mark = () => {
    const n = narrow();
    for (const e of [inline, one, wrap]) if (e) e.classList.toggle('mt-lang-narrow', n);
    if (doors) {
      if (n && doors.parentNode !== sheet) {  // the doors into the sheet, before its picker row
        doors.replaceWith(slot); doors.classList.add('mt-lang-doors'); sheet.insertBefore(doors, sheet.firstChild);
      } else if (!n && doors.parentNode === sheet) {
        sheet.hidden = true; btn.setAttribute('aria-expanded', 'false');
        doors.classList.remove('mt-lang-doors'); slot.replaceWith(doors);
      }
    }
  };
  // the doors move once they are in the document (the host builds the bar first, then appends it)
  const ready = () => { if (!doors || doors.parentNode || !narrow()) mark(); else requestAnimationFrame(ready); };
  if (doors && !doors.parentNode) requestAnimationFrame(ready); else mark();
  if (MQ) { const re = () => mark(); MQ.addEventListener ? MQ.addEventListener('change', re) : MQ.addListener(re); }
  out.update = mark;
  return out;
};
window.MTLang = { version: 'lang/1', bar, picker };
})();
