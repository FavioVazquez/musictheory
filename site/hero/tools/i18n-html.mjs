// The home page in each language from one template (owner via director, 2026-11-28: English at /, Spanish at /es/,
// static; design spec 2026-11-28-spec-language-picker.md): src/page.html + src/i18n/<lang>.json -> index.html (en) and
// es/index.html (es). Never edit those two by hand: the build runs this first, and tools/q-i18n.mjs fails when either
// differs from what this writes.
//   node tools/i18n-html.mjs [--check]      (--check: write nothing, exit 1 if a page is out of date)
// In the template: data-i18n="key" sets the element's content (HTML allowed: the tables keep <em>, <a>, entities);
// data-i18n-attr="attr:key;attr:key" sets attributes; data-i18n-data="field" puts the element's English data value
// through the table's data_fields (a date note); {{LANG}}, <!--i18n:head-->, <!--i18n:picker-->, <!--i18n:picker-one-->
// and <!--i18n:picker-sheet--> are filled per language, and <!--mt-theme:head--> and <!--mt-theme:button--> with the theme
// switch's kit (src/theme/). The Spanish page sits one folder down and shares the English
// page's favicon, fonts, data and scripts (../); the doors' ./listen/ links stay relative, so they land on the same
// language's page.
import fs from 'node:fs';
import path from 'node:path';

const here = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const tpl = fs.readFileSync(path.join(here, 'src/page.html'), 'utf8');
const T = { en: JSON.parse(fs.readFileSync(path.join(here, 'src/i18n/en.json'), 'utf8')), es: JSON.parse(fs.readFileSync(path.join(here, 'src/i18n/es.json'), 'utf8')) };
const OUT = { en: 'index.html', es: 'es/index.html' };
const OG = { en: 'en_US', es: 'es_ES' };
const esc = (s) => String(s).replace(/&(?!(?:[a-z]+|#\d+);)/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

function page(L) {
  const D = T[L], other = L === 'en' ? 'es' : 'en';
  const str = (k) => { const v = D.strings[k]; if (v == null) throw new Error(`i18n-html: ${L}.json has no ${k}`); return v; };
  // a code's link from this page: itself, or the other language's twin (the hash is added by the page's script)
  const href = (code) => (code === L ? './' : L === 'en' ? './es/' : '../');
  const code = (c) => `<a class="lang-code${c === L ? ' lang-cur' : ''}" data-lang="${c}" lang="${c}" hreflang="${c}" href="${href(c)}"${c === L ? ' aria-current="true"' : ''}>${c.toUpperCase()}</a>`;
  const nav = (cls) => `<nav class="lang-nav${cls}" aria-label="${esc(str('nav.picker_aria'))}">${code('en')}<span class="lang-dot" aria-hidden="true">·</span>${code('es')}</nav>`;
  let s = tpl.replaceAll('{{LANG}}', L);
  s = s.replace('<!--i18n:head-->', [
    `<link rel="alternate" hreflang="en" href="${href('en')}" vite-ignore>`, `<link rel="alternate" hreflang="es" href="${href('es')}" vite-ignore>`,
    `<link rel="alternate" hreflang="x-default" href="${href('en')}" vite-ignore>`,
    `<meta property="og:locale" content="${OG[L]}">`, `<meta property="og:locale:alternate" content="${OG[other]}">`,
    `<meta property="og:title" content="${esc(str('meta.title'))}">`, `<meta property="og:description" content="${esc(str('meta.description'))}">`].join('\n'));
  s = s.replace('<!--i18n:picker-->', nav(' lang-bar'));
  s = s.replace('<!--i18n:picker-one-->', `<a class="lang-one" data-lang="${other}" lang="${other}" hreflang="${other}" href="${href(other)}" aria-label="${esc(str(other === 'es' ? 'nav.to_es_aria' : 'nav.to_en_aria'))}">${other.toUpperCase()}</a>`);
  s = s.replace('<!--i18n:picker-sheet-->', nav(' lang-sheet'));
  // the theme switch's kit (design, 2026-11-30), byte for byte: its head lines (before any style sheet, so the stored theme
  // is on <html> before the first paint) and the button in this language
  const kit = (f) => fs.readFileSync(path.join(here, 'src/theme', f), 'utf8').replace(/\n$/, '');
  s = s.replace('<!--mt-theme:head-->', kit('head.html'));
  // the home's note (design's ruling, 2026-11-30): a press on the first screen changes only the icon there (the line keeps
  // its paper), so the button's title says so and points to a visually hidden note for screen readers; its name stays the kit's
  // (wording and markup: the spec's "The page note", 48dddd7)
  const btn = kit(`button.${L}.html`);
  if (!/ title="[^"]*"/.test(btn)) throw new Error('i18n-html: the theme kit button has no title');
  s = s.replace('<!--mt-theme:button-->', `${btn.replace(/ title="[^"]*"/, ` title="${esc(str('theme.note'))}" aria-describedby="mt-theme-note"`)}<span class="mt-theme-note" id="mt-theme-note">${esc(str('theme.note_text'))}</span>`);
  // content by key: the element's own closing tag is the first one after it (the template nests no marked element in
  // another of the same tag)
  s = s.replace(/<([a-z0-9]+)\b([^>]*?)\sdata-i18n="([^"]+)"([^>]*)>([\s\S]*?)<\/\1>/g, (m, tag, a, key, b) => `<${tag}${a} data-i18n="${key}"${b}>${str(key)}</${tag}>`);
  s = s.replace(/<([a-z0-9]+)\b([^>]*?)\sdata-i18n-data="([^"]+)"([^>]*)>([\s\S]*?)<\/\1>/g, (m, tag, a, field, b, inner) => `<${tag}${a} data-i18n-data="${field}"${b}>${D.data_fields?.[field]?.[inner] ?? inner}</${tag}>`);
  s = s.replace(/<([a-z0-9]+)\b([^>]*\sdata-i18n-attr="([^"]+)"[^>]*)>/g, (m, tag, attrs, spec) => {
    let out = attrs;
    for (const pair of spec.split(';')) {
      const [attr, key] = pair.split(':'); const re = new RegExp(`(\\s${attr}=)"[^"]*"`);
      out = re.test(out) ? out.replace(re, `$1"${esc(str(key))}"`) : `${out} ${attr}="${esc(str(key))}"`;
    }
    return `<${tag}${out}>`;
  });
  if (L === 'es') s = s.replace(/(\s(?:href|src)=")\.\/(favicon\.svg|favicon-32\.png|apple-touch-icon\.png|fonts\/|data\/|src\/)/g, '$1../$2');
  return s.replace(/^<!doctype html>\n/i, (d) => `${d}<!-- written by tools/i18n-html.mjs from src/page.html and src/i18n/${L}.json: do not edit -->\n`);
}

const check = process.argv.includes('--check');
let stale = 0;
for (const L of ['en', 'es']) {
  const f = path.join(here, OUT[L]), want = page(L);
  if (check) { const have = fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : ''; if (have !== want) { console.log(`i18n-html: ${OUT[L]} is out of date (run node tools/i18n-html.mjs)`); stale++; } }
  else { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, want); console.log('i18n-html: wrote', OUT[L]); }
}
process.exit(stale ? 1 : 0);
