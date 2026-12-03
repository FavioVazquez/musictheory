// Copies the OFL fonts the page uses into public/fonts/ with their licence files (the export needs a licence file
// beside every font). Run by `npm run data`.
import fs from 'node:fs';
import path from 'node:path';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const dst = path.join(root, 'public', 'fonts');
fs.mkdirSync(dst, { recursive: true });
const sets = [
  ['@fontsource-variable/newsreader', ['newsreader-latin-standard-normal.woff2', 'newsreader-latin-ext-standard-normal.woff2', 'newsreader-latin-standard-italic.woff2', 'newsreader-latin-ext-standard-italic.woff2'], 'OFL-newsreader.txt'],
  ['@fontsource/ibm-plex-mono', ['ibm-plex-mono-latin-400-normal.woff2', 'ibm-plex-mono-latin-ext-400-normal.woff2'], 'OFL-ibm-plex-mono.txt'],
];
// era faces for the 1909 world (design lane's folder, all SIL OFL 1.1, with their licence files)
const design = process.env.MT_DESIGN_FONTS;
if (design) for (const [dir, file] of [['federant', 'federant-latin-400-normal.woff2'], ['bigelow-rules', 'bigelow-rules-latin-400-normal.woff2'], ['eb-garamond', 'eb-garamond-latin-wght-normal.woff2'], ['eb-garamond', 'eb-garamond-latin-ext-wght-normal.woff2'], ['im-fell-english', 'im-fell-english-latin-400-normal.woff2'], ['bodoni-moda', 'bodoni-moda-latin-opsz-normal.woff2'], ['abril-fatface', 'abril-fatface-latin-400-normal.woff2']]) {
  fs.copyFileSync(path.join(design, dir, file), path.join(dst, file));
  fs.copyFileSync(path.join(design, dir, 'OFL.txt'), path.join(dst, `OFL-${dir}.txt`));
}
for (const [pkg, files, lic] of sets) {
  const base = path.join(root, 'node_modules', pkg);
  for (const f of files) fs.copyFileSync(path.join(base, 'files', f), path.join(dst, f));
  fs.copyFileSync(path.join(base, 'LICENSE'), path.join(dst, lic));
}
console.log('fonts copied to', dst);
