// The sky the line pulls back into: every score in the studio's public atlas build as one point, placed where the
// atlas map puts it (a UMAP of what the notes do: pitch classes, intervals, onsets, density; see the atlas meta).
// Only positions, years and sizes are written: no titles, no ids, no incipits.
//   node tools/build-sky.mjs --atlas <studio out-public>/atlas      -> public/data/sky.bin, public/data/sky.json
// sky.bin: n records of 8 bytes, little-endian: uint16 x, uint16 y (0..65535 over the map), uint16 year, uint8 size
// (log of the note count, 0..255), uint8 spare.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, all) => (v.startsWith('--') ? [...a, [v.slice(2), all[i + 1]]] : a), []));
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(args.atlas, 'atlas-data.js'), 'utf8'), ctx);
const A = ctx.window.__ATLAS, P = A.points;
if (A.meta.public !== true) throw new Error('not a public atlas build');
const n = P.n, buf = Buffer.alloc(n * 8);
let ymax = 0; for (let i = 0; i < n; i++) ymax = Math.max(ymax, P.y[i]);
const lmax = Math.log10(Math.max(...P.notes) + 1);
for (let i = 0; i < n; i++) {
  buf.writeUInt16LE(Math.round(Math.max(0, Math.min(1, P.x[i])) * 65535), i * 8);
  buf.writeUInt16LE(Math.round(Math.max(0, Math.min(1, P.y[i] / ymax)) * 65535), i * 8 + 2);
  buf.writeUInt16LE(P.year[i] || 0, i * 8 + 4);
  buf.writeUInt8(Math.round((Math.log10((P.notes[i] || 0) + 1) / lmax) * 255), i * 8 + 6);
}
const out = path.join(root, 'public', 'data');
fs.mkdirSync(out, { recursive: true });
fs.writeFileSync(path.join(out, 'sky.bin'), buf);
// the line's own pieces, by atlas index (Solace's point is the atlas's own copy of the piece)
const SOLACE = P.title.findIndex((t, i) => /^Solace\b/.test(t) && P.year[i] === 1909);
fs.writeFileSync(path.join(out, 'sky.json'), JSON.stringify({ n, built: A.meta.built, map: 'UMAP of note descriptors (studio atlas)', solace: SOLACE }));
console.log(`sky: ${n} points, ${(buf.length / 1024).toFixed(0)} KB; Solace at ${SOLACE}`);
