// The page's words by key (owner via director, 2026-11-28: English at /, Spanish at /es/; the URL decides, nothing is
// stored and the browser's language is not read). <html lang> picks the table; both are bundled. The static text of
// each page is already in its language (tools/i18n-html.mjs writes index.html and es/index.html from src/page.html);
// this module gives the text the scripts set, and ROOT, the folder the data, audio and materials live in.
import en from './en.json';
import es from './es.json';

export const LANG = document.documentElement.lang === 'es' ? 'es' : 'en';
const D = LANG === 'es' ? es : en;
// the Spanish page sits one folder down (es/index.html) and shares the English page's data, audio and materials
export const ROOT = LANG === 'es' ? '../' : './';
export const LOCALE = LANG === 'es' ? 'es-ES' : 'en-US';

// t('samples.counter', { k: 2, n: 10 }): the key's text in this page's language, each {name} filled from vars
export function t(key, vars) {
  let s = D.strings[key];
  if (s == null) { s = en.strings[key]; if (s == null) return key; }
  return vars ? s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m)) : s;
}
// a descriptive data value (a date note, 'Anonymous / traditional', a source's name) in this page's language
export const td = (field, value) => (value && D.data_fields?.[field]?.[value]) || value;
// a number as this language writes it (15,044 / 15.044)
export const num = (n) => Number(n).toLocaleString(LOCALE);
// upper case by the language's own rules (the covers' titles)
export const upper = (s) => String(s).toLocaleUpperCase(LOCALE);
