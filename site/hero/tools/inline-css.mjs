// After `vite build`: inline each page's one stylesheet into its HTML (saves a round trip before first paint): the
// English page at the root and the Spanish one under es/.
import fs from 'node:fs';
import path from 'node:path';
const dist = process.argv[2] ? path.resolve(process.argv[2]) : path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'dist');   // node tools/inline-css.mjs [dist]
for (const page of ['index.html', 'es/index.html']) {
  const f = path.join(dist, page);
  if (!fs.existsSync(f)) continue;
  let html = fs.readFileSync(f, 'utf8');
  html = html.replace(/<link rel="stylesheet"[^>]*href="((?:\.\.?\/)+)(assets\/[^"]+\.css)"[^>]*>/, (m, up, href) => {
    // url(../fonts/...) is relative to assets/; from the page it is <up>fonts/... (./ at the root, ../ under es/)
    const css = fs.readFileSync(path.join(dist, href), 'utf8').replaceAll('url(../fonts/', `url(${up}fonts/`);
    return `<style>${css}</style>`;
  });
  fs.writeFileSync(f, html);
  console.log('inlined css into', f);
}
