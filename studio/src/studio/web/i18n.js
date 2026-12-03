/* MT_I18N (i18n/1): the strings a page's script shows, by key, in the page's language (owner, 2026-11-28: every
   published page in English and Spanish). Shared by the studio pages and the studio modules a course page installs;
   the first script to load defines it, the others reuse it.
   - add(tables, lang): tables is {en: {key: text}, es: {...}}; a page's build writes the one language it is in and
     names it, a bundle (the modules) carries both and lets the page decide;
   - the page's language: window.MT_LANG if set, else <html lang> ("es" or "es-*" is Spanish, anything else English),
     else the language add() was last told;
   - t(key, {name: value}): the text with its {name} placeholders filled; a key with no text in the page's language
     falls back to English and is logged (console.error), so a check can find it;
   - tn(key, count, {name: value}): key.one or key.other by the language's plural rule for count;
   - num(n): a number written the page's way (5,134 in English, 5.134 in Spanish). */
(function () {
  'use strict';
  if (window.MT_I18N) return;
  const tables = { en: {}, es: {} }, missing = new Set();
  let told = null;
  const lang = () => {
    const l = String(window.MT_LANG || document.documentElement.getAttribute('lang') || told || 'en').toLowerCase();
    return l === 'xx' ? 'xx' : l.startsWith('es') ? 'es' : 'en';
  };
  const add = (t, l) => { for (const [k, v] of Object.entries(t || {})) tables[k] = Object.assign(tables[k] || {}, v); if (l) told = l; };
  const t = (key, vals) => {
    const L = lang(), own = tables[L] || {};
    let s = own[key];
    if (s == null) {
      if (!missing.has(L + ':' + key)) { missing.add(L + ':' + key); console.error('i18n: no ' + L + ' text for ' + key); }
      s = tables.en[key];
      if (s == null) s = key;
    }
    return vals ? s.replace(/\{(\w+)\}/g, (m, n) => (vals[n] != null ? String(vals[n]) : m)) : s;
  };
  // tn(key, count, vals): key.one or key.other by the page language's plural rule for count (Intl.PluralRules: in
  // English and Spanish only 1 is 'one'); vals as for t(), with {n} the count unless given
  const tn = (key, count, vals) => {
    const L = lang() === 'es' ? 'es' : 'en', c = Number(count);
    const one = typeof Intl !== 'undefined' && Intl.PluralRules ? new Intl.PluralRules(L).select(c) === 'one' : c === 1;
    return t(key + (one ? '.one' : '.other'), Object.assign({ n: count }, vals || {}));
  };
  const num = (n, opts) => n == null ? '—' : Number(n).toLocaleString(lang() === 'es' ? 'es-ES' : 'en-US', opts);
  window.MT_I18N = { add, t, tn, num, lang, missing };
})();
