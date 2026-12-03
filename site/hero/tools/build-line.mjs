// Builds the line's data from the studio's PUBLIC atlas build (open-licence pieces only).
//
//   node tools/build-line.mjs --atlas <studio out-public/atlas> --public-build <studio out-public/public-build.json>
//
// For each piece in tools/line.json: checks it is 'open' with engraving and audio allowed in public-build.json,
// takes its MEI from the atlas's score shards, engraves the opening bars as ONE long system with Verovio, and
// writes public/data/line/<n>.json: metadata, licence and source, the SVG, and every note as
// [svg id, onset ms, end ms, midi pitch, staff]. public/data/line.json is the index. Outputs are git-ignored.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import vm from 'node:vm';
import createVerovioModule from 'verovio/wasm';
import { VerovioToolkit } from 'verovio/esm';

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, all) => (v.startsWith('--') ? [...a, [v.slice(2), all[i + 1]]] : a), []));
if (!args.atlas || !args['public-build']) { console.error('usage: build-line.mjs --atlas DIR --public-build FILE'); process.exit(2); }
const here = path.dirname(new URL(import.meta.url).pathname);
const root = path.resolve(here, '..');
const out = path.join(root, 'public', 'data', 'line');
fs.mkdirSync(out, { recursive: true });

const cfg = JSON.parse(fs.readFileSync(path.join(here, 'line.json'), 'utf8'));
const pub = JSON.parse(fs.readFileSync(args['public-build'], 'utf8'));
if (pub.public !== true) throw new Error('public-build.json is not a public build');
const pubById = new Map(pub.pieces.map((p) => [p.id, p]));

const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(args.atlas, 'atlas-data.js'), 'utf8'), ctx);
const A = ctx.window.__ATLAS, P = A.points;
const ranges = JSON.parse(fs.readFileSync(path.join(args.atlas, 'mei', 'ranges.json'), 'utf8'));
const shardCache = new Map();
function meiOf(i) {
  const k = ranges.findIndex(([a, b]) => i >= a && i <= b);
  if (k < 0) throw new Error(`no score shard for ${i}`);
  if (!shardCache.has(k)) {
    const s = fs.readFileSync(path.join(args.atlas, 'mei', `${k}.js`), 'utf8');
    const b64 = s.match(/"([A-Za-z0-9+/=]{100,})"/)[1];
    shardCache.set(k, JSON.parse(zlib.gunzipSync(Buffer.from(b64, 'base64')).toString('utf8')));
  }
  const mei = shardCache.get(k)[String(i)];
  if (!mei) throw new Error(`piece ${i} has no score in shard ${k}`);
  return mei;
}

// OpenScore titles arrive as file paths ("Composer/Collection/Song/lc123.mxl", with #U00e4 escapes): keep the song as
// the title and its collection as the subtitle
function cleanTitle(t) {
  const dec = (x) => x.replace(/#U([0-9a-fA-F]{4})/g, (_, h) => String.fromCharCode(parseInt(h, 16))).trim();
  if (!t.includes('/')) return { title: dec(t) };
  const parts = t.split('/').map(dec).filter((x) => x && !/\.(mxl|xml|krn)$/i.test(x));
  const song = (parts.at(-1) || '').replace(/^\d+\s+/, '').replace(/Op\.(\d)/g, 'Op. $1').replace(/No\.(\d)/g, 'No. $1').replace(/K\.(\d)/g, 'K. $1');
  const coll = parts.length > 2 ? parts.at(-2).replace(/Op\.(\d)/g, 'Op. $1') : '';
  return coll && !/^\s*$/.test(coll) ? { title: song, subtitle: coll } : { title: song };
}

// Each staff gets the clef a modern edition would give its range (the encodings often keep one clef for every part,
// which leaves inner and low parts hanging on ledger lines). Pitches are unchanged; only how they sit on the staff.
const PC = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 };
// bar rests as an engraver writes them (design QA of b4e82a8, 1440 #at=1697): an early edition's long or breve rest
// standing for "this voice rests for the bar" was read at its face value, so the bar ran four bars long (6.9 s, 5 s
// of it silence) while the other voices played one. A layer holding nothing but one rest longer than the bar's metre
// is drawn as a bar rest (mRest); the bar is then as long as the voices that play in it.
const WHOLES = { maxima: 8, long: 4, breve: 2, 1: 1, 2: 0.5, 4: 0.25, 8: 0.125, 16: 0.0625, 32: 0.03125 };
function barRests(mei) {
  let n = 0, count = 4, unit = 4;
  const out = mei.replace(/<meterSig\b[^>]*>|<measure\b[\s\S]*?<\/measure>/g, (m) => {
    if (m.startsWith('<meterSig')) { const c = /count="(\d+)"/.exec(m), u = /unit="(\d+)"/.exec(m); if (c && u) { count = +c[1]; unit = +u[1]; } return m; }
    const bar = count / unit;
    return m.replace(/(<layer\b[^>]*>)\s*(<rest\b[^>]*\/>)\s*(<\/layer>)/g, (all, open, rest, close) => {
      const d = /\bdur="([^"]+)"/.exec(rest), dots = +(/\bdots="(\d)"/.exec(rest) || [0, 0])[1];
      const w = d && WHOLES[d[1]] != null ? WHOLES[d[1]] * (2 - 0.5 ** dots) : 0;
      if (w <= bar + 1e-9) return all;
      n += 1; const id = /xml:id="([^"]+)"/.exec(rest);
      return `${open}<mRest${id ? ` xml:id="${id[1]}"` : ''}/>${close}`;
    });
  });
  return { mei: out, n };
}
// a model sample's silences as rests (design QA of b4e82a8, 1440 sample-02): its MusicXML skips silent beats with
// <forward>, which Verovio keeps as invisible space, so a voice's bar looked empty; drawn as rests of the same length
const spacesToRests = (mei) => mei.replace(/<space\b([^>]*)\/>/g, '<rest$1/>');
function modernClefs(mei) {
  const med = {};
  for (const m of mei.matchAll(/<staff\b[^>]*\bn="(\d+)"[^>]*>([\s\S]*?)<\/staff>/g)) {
    const arr = (med[m[1]] = med[m[1]] || []);
    for (const n of m[2].matchAll(/<note\b[^>]*>/g)) { const t = n[0], pn = /pname="([a-g])"/.exec(t), oc = /oct="(\d)"/.exec(t); if (pn && oc) arr.push(12 * (+oc[1] + 1) + PC[pn[1]]); }
  }
  // the clef that needs the fewest ledger lines over the staff's notes (semitones outside the five lines, summed);
  // the median rule picked a treble-8 for a left hand that also reaches the low octave
  // (the notes each clef holds without a ledger line: D4 to G5, D3 to G4, F2 to B3)
  const RANGE = { G: [62, 79], G8: [50, 67], F: [41, 59] };
  const cost = (a, c) => a.reduce((s, m) => s + Math.max(0, RANGE[c][0] - m, m - RANGE[c][1]), 0);
  const want = (v, a, cur) => {
    const byMed = v >= 60 ? 'G' : v >= 53 ? 'G8' : 'F';
    const best = ['G', 'G8', 'F'].map((c) => [c, cost(a, c)]).sort((x, y) => x[1] - y[1])[0];
    // the median's clef unless another saves a good many ledger lines (a staff that spans two registers)
    const pick = cost(a, byMed) > 1.6 * best[1] + 2 * a.length ? best[0] : byMed;
    // never trade the source's clef for one that needs more ledger lines
    return cur !== 'other' && cost(a, pick) >= cost(a, cur) ? cur : pick;
  };
  return mei.replace(/(<staffDef\b[^>]*\bn="(\d+)"[^>]*>\s*)<clef\b([^>]*?)\/>/g, (all, head, n, attrs) => {
    const a = (med[n] || []).slice().sort((x, y) => x - y); if (a.length < 4) return all;
    const v = a[Math.floor(a.length / 2)], shape = (/shape="(\w)"/.exec(attrs) || [])[1], dis = /\bdis="8"/.test(attrs);
    const cur = shape === 'G' ? (dis ? 'G8' : 'G') : shape === 'F' ? 'F' : 'other';
    const w = want(v, a, cur);
    if (cur === 'other' || cur === w) return all;
    const id = (/xml:id="([^"]+)"/.exec(attrs) || [])[1];
    const idA = id ? ` xml:id="${id}"` : '';
    console.log(`  clef staff ${n}: median ${v}, ${cur} -> ${w}`);
    return head + (w === 'F' ? `<clef${idA} shape="F" line="4"/>` : w === 'G8' ? `<clef${idA} shape="G" line="2" dis="8" dis.place="below"/>` : `<clef${idA} shape="G" line="2"/>`);
  });
}

const tk = new VerovioToolkit(await createVerovioModule());
const index = [];
// a piece is either an atlas piece (open in the public build) or a MusicXML file made by tools/to-musicxml.py from
// an open showcase source (Solace, Mutopia, public domain) or a phase-one model sample (arm A, the model's ink)
const xmlDir = path.join(root, '.work', 'xml');
// every phase-one sample, so the page can step through all ten (owner, 2026-11-24): the model entry's own sample is
// the one shown first; the others are engraved the same way into line/model-<k>.json, listed in the index's samples
// HERO_MODEL=0 builds the line without the model's music (ends at the double bar; the page says where the model's
// pieces are). The default shows them (owner's decision, 2026-11-24: phase-one samples go public)
const withModel = process.env.HERO_MODEL !== '0';
const jobs = [...cfg.pieces.entries()].filter(([, c]) => withModel || !c.model);
const samples = [];
const modelEntry = withModel ? cfg.pieces.find((c) => c.model && c.samples) : null;
if (modelEntry) {
  // exactly the final report's list (a), in its order (director's ruling 2026-11-25; written by tools/list-a-xml.py,
  // which reads the ids from the report): never the folder's contents, never a recomputed list
  const listA = JSON.parse(fs.readFileSync(path.join(xmlDir, 'list-a.json'), 'utf8'));
  if (!Array.isArray(listA.ids) || listA.ids.length !== 10) throw new Error('list-a.json: expected the report\'s ten ids');
  const ids = listA.ids.filter((id) => fs.existsSync(path.join(xmlDir, `${id}.musicxml`)));
  for (const [k, id] of ids.entries()) jobs.push([`model-${k}`, { ...modelEntry, model: id, _sample: k }]);
}
// samples the studio could not read as music stay in the count, with the opening of their text
const unreadable = modelEntry ? fs.readdirSync(xmlDir).filter((f) => /^A-ts0-step788-.*\.unreadable\.json$/.test(f) && JSON.parse(fs.readFileSync(path.join(xmlDir, 'list-a.json'), 'utf8')).ids.includes(f.replace(/\.unreadable\.json$/, ''))).map((f) => { const u = JSON.parse(fs.readFileSync(path.join(xmlDir, f), 'utf8')); return { label: 'research output', id: u.id, unreadable: true, abcHead: u.abc_head, abcChars: u.abc_chars, voices: u.voices }; }) : [];
// a sample's voices that write bars far longer than the rest (design QA of b4e82a8, 1440 sample-09): the model wrote
// sample 9's voice 4 in bars of 42 2/3 quarters against the others' 4, and a reduction lines the voices up bar by bar,
// so each bar there lasts as long as its longest voice. Read from the full score, for the page to say so.
function longBars(id, shown) {
  const f = path.join(xmlDir, 'full', `${id}.musicxml`);
  if (!fs.existsSync(f)) return null;
  const x = fs.readFileSync(f, 'utf8'), parts = x.split(/<part\s+id=/).slice(1);
  const med = (a) => { const b = [...a].sort((p, q) => p - q); return b.length ? b[b.length >> 1] : 0; };
  const per = parts.map((p) => p.split(/<measure\b/).slice(1).map((m) => {
    let t = 0;
    for (const e of m.matchAll(/<(note|backup|forward)\b([\s\S]*?)<\/\1>/g)) {
      const d = +(/<duration>(\d+)<\/duration>/.exec(e[2]) || [0, 0])[1];
      if (e[1] === 'note' && /<chord\s*\/>/.test(e[2])) continue;
      t += e[1] === 'backup' ? -d : d;
    }
    return t; }));
  // over the bars the line shows: a voice whose bar runs over three times the voices' median for that bar
  const long = new Set(); let ratio = 0;
  for (let b = 0; b < shown; b++) {
    const L = per.map((v) => v[b]).filter((v) => v != null), m = med(L);
    per.forEach((v, k) => { if (m > 0 && v[b] > m * 3) { long.add(k); ratio = Math.max(ratio, v[b] / m); } });
  }
  return long.size ? { voices: long.size, ratio: Math.round(ratio) } : null;
}
for (const [n, c] of jobs) {
  let data, meta;
  if (c.own) {
    // our own typesetting of a public-domain print (own/<file>.krn, CC BY 4.0), standing in for an atlas piece whose
    // encoding the site may not ship (director, 2026-11-27: the DDMAL chorales are GPL-3.0). The atlas point keeps the
    // piece's place in the sky and its metadata (the same work is in the training corpus, so "it learned from" holds);
    // the engraving, the notes and the credit are ours. The corpus id is not written: the record carries notes
    const i = c.atlas, t = cleanTitle(P.title[i]);
    if (c.expectTitle && t.title !== c.expectTitle) throw new Error(`atlas ${i} is "${t.title}", not "${c.expectTitle}"`);
    // the JS Verovio cannot read Humdrum: tools/own-mei.py writes own/<name>.mei from the .krn (studio venv's Verovio)
    const krn = path.join(root, 'own', c.own), mei = krn.replace(/\.krn$/, '.mei');
    if (!fs.existsSync(mei) || fs.statSync(mei).mtimeMs < fs.statSync(krn).mtimeMs) throw new Error(`${mei} is missing or older than ${c.own}: run tools/own-mei.py`);
    // the line's look (director: keep the line's design): no voice names, staff bracket or fermatas, as on every atlas
    // piece's engraving; the encoding itself keeps them as printed
    data = fs.readFileSync(mei, 'utf8').replace(/<label\b[^>]*>[^<]*<\/label>/g, '').replace(/(<staffGrp\b[^>]*?) symbol="bracket"/g, '$1')
      .replace(/<fermata\b[^>]*\/>/g, '');
    meta = { atlas: i, id: `own/${c.own.replace(/\.krn$/, '')}`, ...t, composer: P.composers[P.composer[i]], year: P.year[i], yearSource: P.year_sources[P.year_source[i]], voices: P.voices[i],
      licence: c.licence, source: c.source, sourceUrl: c.sourceUrl, key: P.keys[P.key[i]], metre: P.metres[P.metre[i]], kind: 'real' };
  } else if (c.atlas != null) {
    const i = c.atlas, id = P.id[i];
    const pb = pubById.get(id);
    if (!pb || pb.licence_class !== 'open' || !pb.engraving || !pb.audio) throw new Error(`piece ${i} (${id}) is not open for engraving and audio in the public build`);
    if (P.lic_names[P.lic[i]] !== 'open') throw new Error(`piece ${i} is not open in the atlas`);
    data = meiOf(i);
    data = modernClefs(data);
    { const r = barRests(data); data = r.mei; if (r.n) console.log(`  piece ${i}: ${r.n} over-long lone rest(s) drawn as bar rests`); }
    meta = { atlas: i, id, ...cleanTitle(P.title[i]), composer: P.composers[P.composer[i]], year: P.year[i], yearSource: P.year_sources[P.year_source[i]], voices: P.voices[i],
      licence: P.licenses[P.license[i]], source: P.sources[P.source[i]], sourceUrl: P.source_urls[P.source[i]], key: P.keys[P.key[i]], metre: P.metres[P.metre[i]], kind: 'real' };
  } else if (c.showcase) {
    const pb = pubById.get(`showcase/${c.showcase}`);
    if (!pb || pb.licence_class !== 'open' || !pb.engraving || !pb.audio) throw new Error(`showcase/${c.showcase} is not open in the public build`);
    // the MIDI-derived metronome mark is not in the 1909 print: drop it from the engraving
    data = fs.readFileSync(path.join(xmlDir, `${c.showcase}.musicxml`), 'utf8').replace(/<direction\b[^>]*>(?:(?!<\/direction>)[\s\S])*?<metronome\b[\s\S]*?<\/direction>/g, '');
    meta = { id: `showcase/${c.showcase}`, kind: 'real', ...c.meta };
  } else if (c.model) {
    if (!/^A-ts0-step788-/.test(c.model)) throw new Error('only phase-one arm A samples go on the line');
    data = fs.readFileSync(path.join(xmlDir, `${c.model}.musicxml`), 'utf8');
    meta = { id: c.model, kind: 'generated', ...c.meta };
    // a many-voice sample is engraved as a two-staff reduction of all its voices (tools/reduce-samples.py): say so
    const red = path.join(xmlDir, `${c.model}.reduced.json`);
    if (fs.existsSync(red)) meta.reducedFrom = JSON.parse(fs.readFileSync(red, 'utf8')).voices;
  } else throw new Error('piece needs atlas, showcase or model');
  tk.setOptions({
    breaks: 'none', adjustPageHeight: true, header: 'none', footer: 'none', scale: 40, pageMarginLeft: 14, pageMarginRight: 14,
    pageMarginTop: 30, pageMarginBottom: 30, svgViewBox: true, svgHtml5: true, svgRemoveXlink: true, lyricSize: 4.2,
    midiTempoAdjustment: 1, spacingLinear: 0.3, spacingNonLinear: 0.6,
    // an excerpt plays its bars once (tools/frames-check.py BARS, 2026-11-27): with repeats expanded, 1867's bar 8 (a
    // repeat end) lasted until bars 1-8 had played again, 11.6 s, 9 s of it silence on the line; the signs stay drawn
    expandNever: true,
  });
  tk.loadData(data);
  if (c.model) { const r = barRests(spacesToRests(tk.getMEI())); tk.loadData(r.mei); }
  // long enough to hear (owner, 2026-11-24: "some are too short"): the opening grows bar by bar until it plays for at
  // least MIN_SEC at its curated tempo, up to MAX_BARS; a piece that ends sooner stays whole
  const MIN_SEC = cfg.minSec ?? 12, MAX_BARS = cfg.maxBars ?? 12;
  let bars = c.bars, q = 120, nAll = 0;
  for (;;) {
    tk.setOptions({ midiTempoAdjustment: 1 });
    tk.select({ measureRange: `1-${bars}` }); tk.redoLayout();
    // tempo: the MEI's own tempo is replaced by the curated one through an adjustment factor
    const tm0 = tk.renderToTimemap({ includeMeasures: true });
    q = tm0.find((e) => e.tempo)?.tempo || 120;
    tk.setOptions({ midiTempoAdjustment: c.qbpm ? c.qbpm / q : 1 }); tk.redoLayout();
    // the timemap covers the whole piece whatever is selected: the excerpt of `bars` bars ends where bar bars+1 starts
    const tmx = tk.renderToTimemap({ includeMeasures: true }), mOn = tmx.filter((e) => e.measureOn).map((e) => e.tstamp), nMeas = mOn.length;
    nAll = nMeas;
    const endx = nMeas > bars ? mOn[bars] : Math.max(0, ...tmx.map((e) => e.tstamp || 0));
    if (process.env.DBG_BARS) console.log('  bars', bars, 'end', endx, 'measures', nMeas);
    // a model sample is shown as written, but no longer than 20 s (some of the ten run to 70 s in eight bars)
    if (c.model) { if (endx <= 20000 || bars <= 2) break; bars -= 1; continue; }
    if (endx >= MIN_SEC * 1000 || bars >= MAX_BARS || nMeas < bars || c.kind === 'fixed') break;
    bars += 1;
  }
  c.bars = bars;
  const svg = tk.renderToSVG(1);
  const tm = tk.renderToTimemap({ includeMeasures: true });
  // staff of every engraved note: staves are counted from 1 inside each measure, in SVG order
  const staffOf = new Map();
  let st = 0;
  for (const m of svg.matchAll(/data-id="([^"]+)" data-class="(measure|staff|note)"/g)) {
    if (m[2] === 'measure') st = 0; else if (m[2] === 'staff') st += 1; else staffOf.set(m[1], st);
  }
  const notes = [];
  const seen = new Set();
  for (const e of tm) for (const nid of e.on || []) {
    if (seen.has(nid) || !staffOf.has(nid)) continue; seen.add(nid);
    const mv = tk.getMIDIValuesForElement(nid);
    if (!mv || mv.pitch == null || mv.pitch <= 0) continue;
    notes.push([nid, Math.round(mv.time), Math.round(mv.time + mv.duration), mv.pitch, staffOf.get(nid)]);
  }
  notes.sort((a, b) => a[1] - b[1] || b[3] - a[3]);
  const measures = tm.filter((e) => e.measureOn && svg.includes(`data-id="${e.measureOn}"`)).map((e) => [e.measureOn, Math.round(e.tstamp)]);
  const end = Math.round(Math.max(...notes.map((x) => x[2])));
  const vb = svg.match(/viewBox="([^"]+)"/)[1].split(/\s+/).map(Number);
  if (c.title) meta = { ...meta, title: c.title, subtitle: c.subtitle ?? meta.subtitle };   // a shorter display title, chosen by hand
  const rec = { n, ...meta, dateNote: c.dateNote, era: c.era, voice: c.voice, qbpm: c.qbpm, bars: c.bars, vb: [vb[2], vb[3]], end_ms: end, measures, notes, svg };
  fs.writeFileSync(path.join(out, `${n}.json`), JSON.stringify(rec));
  if (c._sample != null) { samples.push({ label: 'research output', k: c._sample, n, id: rec.id, reducedFrom: rec.reducedFrom, whole: nAll <= c.bars, bars: Math.min(c.bars, nAll), longBars: rec.reducedFrom ? longBars(rec.id, Math.min(c.bars, nAll)) : null, vb: rec.vb, end_ms: end, staves: staffOf.size ? new Set(notes.map((x) => x[4])).size : 0, bytes: Buffer.byteLength(JSON.stringify(rec)) }); continue; }
  index.push({ ...(rec.kind === 'generated' ? { label: 'research output', reducedFrom: rec.reducedFrom } : {}), n, atlas: rec.atlas, id: rec.id, kind: rec.kind, vb: rec.vb, scale: c.scale, title: rec.title, composer: rec.composer, year: rec.year, dateNote: rec.dateNote, era: rec.era, voice: rec.voice, end_ms: end, licence: rec.licence, source: rec.source, sourceUrl: rec.sourceUrl, bytes: Buffer.byteLength(JSON.stringify(rec)) });
  console.log(`${n}: ${rec.year} ${rec.composer} | ${rec.title} | ${notes.length} notes, ${(end / 1000).toFixed(1)} s, ${(index.at(-1).bytes / 1024).toFixed(0)} KB, staves ${new Set(notes.map((x) => x[4])).size}, ${staffOf.size} engraved`);
}
// how many atlas scores per decade (all 15,044, counts only), for the timeline's density strip
const decades = {};
for (let i = 0; i < P.n; i++) { const d = Math.floor(P.year[i] / 10) * 10; decades[d] = (decades[d] || 0) + 1; }
fs.writeFileSync(path.join(root, 'public', 'data', 'line.json'), JSON.stringify({ decades, atlasN: P.n, built: new Date().toISOString(), atlasBuilt: A.meta.built, publicBuild: { built: pub.built, git: pub.git }, noModel: !withModel, pieces: index, samples: [...samples, ...unreadable].sort((x, y) => x.id.localeCompare(y.id)).map((x, k) => ({ ...x, k })),
  samplesRule: modelEntry ? (() => { const L = JSON.parse(fs.readFileSync(path.join(xmlDir, 'list-a.json'), 'utf8')); return { list: 'a', label: L.label, report: L.report, report_sha256: L.report_sha256, ids: L.ids }; })() : null }, null, 1));
