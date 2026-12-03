// weight.mjs: the page-weight budget (director 2026-11-27, after design's archive build of 5e8a638 found the story page
// at 10.4 MB, over the export's 10 MB per file; the story's first load was 0.96 MB gzipped, 0.71 of it thumbnail drawings):
// - PW1: a page's first load, everything the browser fetches from a cold cache until 3 s after the load event with
//   nothing scrolled, is at most FIRST_LOAD_GZ bytes as a gzip-serving host sends it (text at gzip -6, media as is);
//   PW1b: and none of it is a recording or the engraver's wasm (fetched only when the reader acts);
// - PW2 (director's ruling 2026-11-27): no file of a page's own data (the page, its pieces/<n>.js and thumbs/<n>.js,
//   the fonts it ships) over FILE_MAX bytes raw; recordings are exempt from FILE_MAX (fetched on play, with byte
//   ranges; never re-encoded without an ear check) but fail over the export's REC_MAX, and those over FILE_MAX are named
//   in the line; vendor files (third party, byte for byte) are exempt, as the export has them;
// - LZ: walked as a reader scrolls (700 px steps, as design's probe-thumbs.mjs walks), every thumbnail panel laid out
//   on the page has its drawing: none left waiting for thumbs/<n>.js.
import zlib from 'node:zlib';
export const FIRST_LOAD_GZ = 600 * 1024, FILE_MAX = 5 * 1024 * 1024, REC_MAX = 10 * 1000 * 1000;  // REC_MAX: site.MAX_FILE
export const WEIGHT_PAGES = ['index.html', 'story/index.html', 'showcase/index.html', 'model-samples/phase-one/index.html', 'experiment/index.html', 'atlas/index.html'];
const LATE = /\.(ogg|mp3|wav|flac|m4a|wasm)(\?|$)|verovio/i;  // never in a first load
const TEXT = /html|javascript|json|css|svg|xml|text\//;

export async function firstLoad(b, url, vp) {
  const { width, height, ...rest } = vp;
  const ctx = await b.newContext({ viewport: { width, height }, ...rest }), p = await ctx.newPage();
  const files = [], jobs = [];
  p.on('response', r => jobs.push((async () => {
    let body = null; try { body = await r.body(); } catch (e) { return; }
    const type = (r.headers()['content-type'] || ''), raw = body.length;
    const gz = TEXT.test(type) ? zlib.gzipSync(body, { level: 6 }).length : raw;
    files.push({ url: r.url().replace(/^https?:\/\/[^/]+\//, ''), type: type.split(';')[0], raw, gz });
  })()));
  await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(3000);
  await Promise.all(jobs); await ctx.close();
  files.sort((x, y) => y.gz - x.gz);
  return { gz: files.reduce((s, f) => s + f.gz, 0), raw: files.reduce((s, f) => s + f.raw, 0), n: files.length, top: files.slice(0, 5),
    late: files.filter(f => LATE.test(f.url) || /^audio\//.test(f.type)).map(f => `${f.url} ${Math.round(f.raw / 1024)} KB`) };
}

// the files a studio page owns, from its index: the page, each piece's and thumbnail's script, each recording
export async function pageFiles(base, pg) {
  const r = await fetch(base + pg); if (!r.ok) return null;
  const html = await r.text(), m = html.match(/id="studio-index">([\s\S]*?)<\/script>/);
  const dir = pg.replace(/[^/]*$/, ''), out = [{ path: pg, kind: 'page', raw: Buffer.byteLength(html) }], want = [];
  for (const f of html.matchAll(/url\(([^)"']+\.(?:woff2?|ttf|otf))\)/g)) if (!/^data:/.test(f[1])) want.push([f[1], 'data']);  // the fonts it ships
  for (const f of html.matchAll(/<script[^>]+src="([^"]+)"/g)) if (!/vendor\//.test(f[1])) want.push([f[1], 'data']);
  if (m) {
  const idx = JSON.parse(m[1]);
  for (const p of idx.pieces || []) {
    if (p.src) want.push([p.src, 'data']); if (p.thumb) want.push([p.thumb, 'data']);
    for (const a of p.audio || []) if (a.src) want.push([a.src, 'recording']);
  }
  }
  for (const [src, kind] of [...new Map(want.map(x => [x[0], x])).values()]) {
    const h = await fetch(base + dir + src, { method: 'HEAD' }).catch(() => null);
    out.push({ path: dir + src, kind, raw: h && h.ok ? +h.headers.get('content-length') : -1 });
  }
  return out;
}

// in the page: walk it as a reader scrolls, then count the thumbnail panels still waiting for their drawings
export async function lazyWalk() {
  for (let y = 0; y < document.body.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
  window.scrollTo(0, 0); await new Promise(r => setTimeout(r, 1500));
  const laid = e => e.getClientRects().length > 0;
  const waiting = [...document.querySelectorAll('[data-thumb-wait]')].filter(laid);
  const drawn = [...document.querySelectorAll('.inc > svg, .gen-inc > svg, .stop-inc > svg, .hf-inc > svg')].filter(laid).length;
  return { drawn, waiting: waiting.length, first: waiting.slice(0, 4).map(e => (e.closest('[data-id]') || {}).dataset?.id || e.className) };
}

// the three checks on every page of WEIGHT_PAGES, at one width (PW2 once: files do not change with the width)
export async function weightPages(b, base, w, vp, chk, page) {
  for (const pg of WEIGHT_PAGES) {
    const fl = await firstLoad(b, base + pg, vp).catch(e => ({ err: String(e) }));
    chk(`PW1 ${pg}: first load <= ${FIRST_LOAD_GZ / 1024} KB gzipped${fl.err ? '' : ` (${Math.round(fl.gz / 1024)} KB, ${fl.n} files)`}`, w, fl.err ? 0 : fl.n, !fl.err && fl.gz <= FIRST_LOAD_GZ,
      fl.err || { kb_gz: Math.round(fl.gz / 1024), kb_raw: Math.round(fl.raw / 1024), files: fl.n, top: fl.top.map(f => `${f.url} ${Math.round(f.gz / 1024)} KB`) }, 'page not built');
    chk(`PW1b ${pg}: no recording or wasm before the reader acts`, w, fl.err ? 0 : fl.n, !fl.err && !fl.late.length, fl.late, 'page not built');
    if (w === 1440) {
      const fs_ = await pageFiles(base, pg).catch(() => null) || [];
      const data = fs_.filter(f => f.kind !== 'recording'), rec = fs_.filter(f => f.kind === 'recording');
      const big = data.filter(f => f.raw > FILE_MAX || f.raw < 0), over5 = rec.filter(f => f.raw > FILE_MAX), over10 = rec.filter(f => f.raw > REC_MAX || f.raw < 0);
      const mb = f => `${f.path.split('/').pop()} ${(f.raw / 1048576).toFixed(1)} MB`;
      chk(`PW2 ${pg}: no page data file over ${FILE_MAX / 1048576} MB raw (${data.length} files, largest ${data.length ? mb(data.reduce((x, y) => (y.raw > x.raw ? y : x))) : '-'})`, 'any', data.length, !big.length, big.map(f => `${f.path} ${(f.raw / 1048576).toFixed(2)} MB`), 'page not built');
      chk(`PW2 ${pg}: no recording over the export's ${REC_MAX / 1e6} MB (${rec.length} recordings; over 5 MB, exempt: ${over5.map(mb).join(', ') || 'none'})`, 'any', rec.length, !over10.length, over10.map(f => `${f.path} ${(f.raw / 1e6).toFixed(2)} MB`), 'no recordings');
    }
    if (/story|showcase|phase-one/.test(pg)) {
      const p = await page(vp, base + pg, 1500, { lazy: true }).catch(() => null); if (!p) continue;
      const lz = await p.evaluate(lazyWalk).catch(e => ({ err: String(e), drawn: 0 }));
      chk(`LZ ${pg}: walked through, every thumbnail panel drawn (none waiting for its drawing)`, w, lz.drawn + (lz.waiting || 0), !lz.err && lz.waiting === 0, lz, 'no thumbnail');
      await p._close();
    }
  }
}
