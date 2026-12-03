// A small static server for tests, with gzip for text (as GitHub Pages does). Localhost only.
//   node tools/serve.mjs <dir> <port> [<site root>]
// <site root>: the assembled site (release's export, its site/ folder, where this hero is site/index.html). The other
// lanes' sections that the hero links to (listen/, explore/, experiment/) are served from it, so a link check resolves
// them as the site will. Nothing else falls back: a file the hero itself ships (its data, audio, fonts) comes from
// <dir> only, and a link the site does not have either still answers 404.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
const [dir, port] = [path.resolve(process.argv[2] || 'dist'), Number(process.argv[3] || 8942)];
const site = process.argv[4] ? path.resolve(process.argv[4]) : null;
const SECTIONS = new Set(['listen', 'explore', 'experiment']);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.m4a': 'audio/mp4', '.png': 'image/png', '.txt': 'text/plain; charset=utf-8' };
const TEXT = new Set(['.html', '.js', '.mjs', '.css', '.json', '.svg', '.txt']);
http.createServer((req, res) => {
  const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  let f = path.join(dir, u);
  if (!f.startsWith(dir)) { res.writeHead(403).end(); return; }
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f) && site && SECTIONS.has(u.split('/')[1])) {
    f = path.join(site, u);
    if (!f.startsWith(site + path.sep)) { res.writeHead(403).end(); return; }
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  }
  if (!fs.existsSync(f)) { res.writeHead(404).end('not found'); return; }
  const ext = path.extname(f), body = fs.readFileSync(f);
  const h = { 'content-type': TYPES[ext] || 'application/octet-stream', 'cache-control': 'no-cache' };
  if (TEXT.has(ext) && /gzip/.test(req.headers['accept-encoding'] || '')) { h['content-encoding'] = 'gzip'; res.writeHead(200, h).end(zlib.gzipSync(body, { level: 6 })); }
  else res.writeHead(200, h).end(body);
}).listen(port, '127.0.0.1');
