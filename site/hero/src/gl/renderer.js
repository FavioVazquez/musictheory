// The WebGL tier: paper by era, engraving, the light of sounding notes, the 1909 cover and roll, the double bar.
import * as THREE from 'three';
import { paperBakeFrag, fullVert, paperFrag, inkVert, inkFrag, glowVert, glowFrag, slotVert, slotFrag, chadVert, chadFrag, trackerFrag, coverFrag, barFrag, playheadFrag } from './shaders.js';
import { rasterize } from '../raster.js';
import { periodise } from '../periodise.js';
import { ERAS, AFTER, FILL_K, PHONE_W } from '../eras.js';
import { platePad, plateTop } from './frame.js';

const v3 = (rgb) => new THREE.Vector3(...rgb);
const full = (frag, uniforms, order, extra = {}) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ vertexShader: fullVert, fragmentShader: frag, glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms, ...extra }));
  m.frustumCulled = false; m.renderOrder = order; return m;
};

export class GLView {
  constructor(canvas, line, eraData) {
    if (!canvas.getContext('webgl2', { antialias: false })) throw new Error('no WebGL 2 context');
    this.line = line;
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance' });
    // ?perf: frame intervals and GPU time per frame (EXT_disjoint_timer_query_webgl2), for the frame-time report
    if (/[?&]perf\b/.test(location.search)) {
      const gl = r.getContext(), ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'), out = (window.__perf = { gpu: [], dt: [], calls: [], tris: [], ext: !!ext, dpr: 0, buf: '' });
      try { new PerformanceObserver((l) => { for (const e of l.getEntries()) (out.loaf || (out.loaf = [])).push([Math.round(e.duration), Math.round(e.styleAndLayoutDuration || 0), Math.round((e.scripts || []).reduce((a, x) => a + x.duration, 0)), Math.round(e.renderStart ? e.startTime + e.duration - e.renderStart : 0)]); }).observe({ type: 'long-animation-frame', buffered: true }); } catch (err) { out.loaf = 'unsupported'; }
      const pending = []; let q = null, last = 0;
      this.perf = {
        begin: () => { const t = performance.now(); if (last) out.dt.push(+(t - last).toFixed(2)); last = t; if (ext && !q) { q = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); } },
        end: () => {
          if (ext && q) { gl.endQuery(ext.TIME_ELAPSED_EXT); pending.push(q); q = null; }
          for (let i = pending.length - 1; i >= 0; i--) { const x = pending[i]; if (gl.getQueryParameter(x, gl.QUERY_RESULT_AVAILABLE) && !gl.getParameter(ext.GPU_DISJOINT_EXT)) { out.gpu.push(+(gl.getQueryParameter(x, gl.QUERY_RESULT) / 1e6).toFixed(3)); gl.deleteQuery(x); pending.splice(i, 1); } }
          out.calls.push(r.info.render.calls); out.dpr = this.dpr; const b = r.getDrawingBufferSize(new THREE.Vector2()); out.buf = `${b.x}x${b.y}`;
        },
      };
    }
    r.setClearColor(0xe6e0d6, 1);
    this.maxDpr = Math.min(2, window.devicePixelRatio || 1);
    this.dpr = this.maxDpr; r.setPixelRatio(this.dpr);
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = true; document.documentElement.dataset.glLost = '1'; });
    this.scene = new THREE.Scene();
    this.cam = new THREE.OrthographicCamera(0, 1, 0, -1, -10, 10);
    this.eraTex = new THREE.DataTexture(eraData, 512, 5, THREE.RGBAFormat, THREE.UnsignedByteType);
    Object.assign(this.eraTex, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, flipY: false, needsUpdate: true });
    this.maxTex = r.capabilities.maxTextureSize; this.aniso = r.capabilities.getMaxAnisotropy();

    // bake one tileable sheet of paper
    const rt = new THREE.WebGLRenderTarget(1024, 1024, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true });
    const bake = full(paperBakeFrag, {}, 0); const bs = new THREE.Scene(); bs.add(bake);
    r.setRenderTarget(rt); r.render(bs, this.cam); r.setRenderTarget(null);
    bake.geometry.dispose(); bake.material.dispose();
    this.paperRT = rt;
    this.lightRT = new THREE.WebGLRenderTarget(4, 4, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, type: THREE.HalfFloatType });

    const U = this.u = {
      uRes: { value: new THREE.Vector2(1, 1) }, uBuf: { value: new THREE.Vector2(1, 1) }, uBand: { value: new THREE.Vector2(300, 600) },
      uCamX: { value: 0 }, uTotal: { value: line.total }, uPlayX: { value: 0 }, uLight: { value: 0 }, uTime: { value: 0 }, uDy: { value: 0 },
      uFront: { value: 0 }, uPH: { value: 1 }, uScreenX: { value: 0 }, uV: { value: 0 }, uCamR: { value: 1e5 }, uModern: { value: 0 }, uFillK: { value: 0 }, uMatOn: { value: 0 }, uDpr: { value: 1 }, uMatLaid: { value: null }, uMatPlate: { value: null }, uMatWove: { value: null }, uMatCover: { value: null }, uMatRoll: { value: null }, uPerfs: { value: null }, uBarS: { value: 1e5 }, uSplitW: { value: 700 }, uPlates: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uPlateA: { value: new Float32Array(8).fill(1) }, uPlateE: { value: new Float32Array(8).fill(2) }, uNPlates: { value: 0 }, uRows: { value: new THREE.Vector2(40, 0) }, uEra: { value: this.eraTex }, uLightMap: { value: this.lightRT.texture }, uPaper: { value: rt.texture },
    };
    const pick = (...ks) => Object.fromEntries(ks.map((k) => [k, U[k]]));
    const paperU = pick('uPaper', 'uLightMap', 'uRes', 'uBuf', 'uBand', 'uCamX', 'uPlayX', 'uLight', 'uTime', 'uDy', 'uPH', 'uEra', 'uTotal', 'uPlates', 'uPlateA', 'uPlateE', 'uNPlates', 'uMatOn', 'uDpr', 'uMatLaid', 'uMatPlate', 'uMatWove', 'uMatCover', 'uMatRoll');
    this.scene.add(full(paperFrag, { ...paperU, uSheet: { value: 0 } }, 0));
    this.scene.add(full(paperFrag, { ...paperU, uSheet: { value: 1 } }, 2, { transparent: true }));

    // the 1909 cover
    const E5 = ERAS[5];
    this.titleTex = new THREE.CanvasTexture(document.createElement('canvas'));
    this.densData = new Uint8Array(140 * 110);
    this.densTex = new THREE.DataTexture(this.densData, 140, 110, THREE.RedFormat, THREE.UnsignedByteType);
    Object.assign(this.densTex, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, flipY: false, needsUpdate: true });
    this.coverU = { uRes: U.uRes, uRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uRound: { value: new THREE.Vector3(0, 0, 1) }, uTitle: { value: this.titleTex }, uDens: { value: this.densTex }, uPaper: U.uPaper,
      uGreen: { value: v3(E5.accent) }, uGreen2: { value: v3(E5.accent2) }, uPaperC: { value: v3(E5.paper) }, uRise: { value: 0 }, uTitleA: { value: 0 }, uBreath: { value: 0 }, uTime: U.uTime, uBarS: U.uBarS, uBand: U.uBand, uLeftS: { value: -1e5 }, uExit: { value: 0 }, uClipR: { value: 1e5 }, uNight: { value: 0 }, uTitleOff: { value: 0 }, uTBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uSBox: { value: new THREE.Vector4(-9, -9, -8, -8) } };
    this.scene.add(full(coverFrag, this.coverU, 1, { transparent: true }));
    // world VI, after the bar: the same torn sheet in the night's ground, with its own title block
    const E6 = ERAS[6], SKY = [0.081, 0.11, 0.16], SKY2 = [0.11, 0.14, 0.2], STAR = [0.93, 0.9, 0.82];
    this.titleTex6 = new THREE.CanvasTexture(document.createElement('canvas'));
    this.coverU6 = { ...this.coverU, uTitle: { value: this.titleTex6 }, uGreen: { value: v3(SKY2) }, uGreen2: { value: v3(SKY) }, uPaperC: { value: v3(STAR) }, uRise: { value: 0 }, uTitleA: { value: 0 }, uRound: { value: new THREE.Vector3(-1e4, -1e4, 1) }, uLeftS: { value: 1e5 }, uExit: { value: 0 }, uClipR: { value: 1e5 }, uNight: { value: 1 }, uTitleOff: { value: 0 }, uTBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uRect: { value: new THREE.Vector4(0, 0, 1, 1) } };
    this.scene.add(full(coverFrag, this.coverU6, 1, { transparent: true }));

    this.inkGroup = new THREE.Group(); this.scene.add(this.inkGroup);
    this.tiles = [];

    // the punched slots
    this.slotMat = new THREE.ShaderMaterial({ vertexShader: slotVert, fragmentShader: slotFrag, glslVersion: THREE.GLSL3, side: THREE.DoubleSide, transparent: true, depthTest: false, depthWrite: false,
      uniforms: { uPlayX: U.uPlayX, uDy: U.uDy, uBand: U.uBand, uMatOn: U.uMatOn, uPerfs: U.uPerfs, uSlot: { value: v3(E5.slot) }, uAfterC: { value: v3(AFTER) }, uRoll: { value: v3(E5.roll) } } });
    this.slots = null;

    this.barU = { uRes: U.uRes, uX: { value: -1e5 }, uBot: { value: 1e5 }, uTop: { value: 78 }, uC: { value: v3(AFTER) } };
    this.scene.add(full(barFrag, this.barU, 5, { transparent: true }));
    this.scene.add(full(trackerFrag, pick('uRes', 'uBand', 'uScreenX', 'uV', 'uTime', 'uLight', 'uRows'), 6, { transparent: true }));
    this.scene.add(full(playheadFrag, pick('uRes', 'uBand', 'uScreenX', 'uLight', 'uV', 'uPH'), 7, { transparent: true }));
    // chads: up to 160 punched-out pieces of roll in flight
    this.chadMat = new THREE.ShaderMaterial({ vertexShader: chadVert, fragmentShader: chadFrag, glslVersion: THREE.GLSL3, side: THREE.DoubleSide, transparent: true, depthTest: false, depthWrite: false, uniforms: { uRoll: { value: v3(E5.roll) } } });
    const [cg, ca] = this.quads(Array.from({ length: 160 }), { aChad: [4, () => [0, 0, 0, 0]], aA: [1, () => [0]] });
    ca.aChad.setUsage(THREE.DynamicDrawUsage); ca.aA.setUsage(THREE.DynamicDrawUsage); this.chadAttr = ca;
    this.chads = new THREE.Mesh(cg, this.chadMat); this.chads.frustumCulled = false; this.chads.renderOrder = 4.5; this.scene.add(this.chads);

    this.lightScene = new THREE.Scene();
    // additive in every channel at full weight (AdditiveBlending scales colour by the source alpha, which now carries the
    // filled heads' disc mask): the colour adds as before (its alpha was 1), the alpha sums the masks over a cleared 0
    this.glowMat = new THREE.ShaderMaterial({ vertexShader: glowVert, fragmentShader: glowFrag, glslVersion: THREE.GLSL3, side: THREE.DoubleSide, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false, uniforms: { uPlayX: U.uPlayX, uSplitW: U.uSplitW, uFillK: U.uFillK } });
    this.glows = null; this.noteList = [];
    this.frameTimes = []; this.lastScale = 0;
  }

  // real paper from period scans, loaded after the page is idle; the procedural paper stands in until then
  async loadMaterials(base) {
    const L = new THREE.TextureLoader(), U = this.u;
    const get = (f, repeat = true) => new Promise((res) => L.load(base + f, (t) => { Object.assign(t, { wrapS: repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping, wrapT: repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping, colorSpace: THREE.NoColorSpace, generateMipmaps: repeat, minFilter: repeat ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter }); res(t); }, undefined, () => res(null)));
    const [laid, plate, wove, cover, roll, perfs] = await Promise.all(['laid.jpg', 'plate.jpg', 'wove.jpg', 'cover.jpg', 'roll.jpg'].map((f) => get(f)).concat([get('perfs.png', false)]));
    if (!laid || !plate || !cover || !roll || !perfs) return false;
    Object.assign(U.uMatLaid, { value: laid }); U.uMatPlate.value = plate; U.uMatWove.value = wove; U.uMatCover.value = cover; U.uMatRoll.value = roll; U.uPerfs.value = perfs;
    U.uMatOn.value = 1;
    return true;
  }

  // engrave a piece onto the GPU: its SVG rasterized into tiles, each a quad
  async addPiece(rec, yOff) {
    rec.yOff = yOff;
    const tiles = await rasterize(rec, Math.min(2, this.dpr * 1.25), Math.min(4096, this.maxTex), periodise(rec.P.svg, rec.P.era));
    rec.rtiles = tiles;   // kept for the sky's far view of the line
    const U = this.u;
    // world I splits each system into its staves (the part-books); other worlds keep one slice
    const split = rec.P.era === 1 && rec.staves && rec.staves.length > 1;
    const slices = [];
    if (split) {
      const st = rec.staves, mid = (rec.staffTop + rec.staffBot) / 2;
      for (let i = 0; i < st.length; i++) {
        const y0 = i === 0 ? 0 : (st[i - 1][1] + st[i][0]) / 2, y1 = i === st.length - 1 ? rec.h : (st[i][1] + st[i + 1][0]) / 2;
        slices.push({ y0, y1, off: (st[i][0] + st[i][1]) / 2 - mid });
      }
      rec.sliceOff = slices.map((x) => x.off);
    } else slices.push({ y0: 0, y1: rec.h, off: 0 });
    for (const t of tiles) {
      const tex = new THREE.CanvasTexture(t.canvas);
      Object.assign(tex, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: Math.min(4, this.aniso) });
      let texP = tex;
      if (t.canvasP) { texP = new THREE.CanvasTexture(t.canvasP); Object.assign(texP, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: Math.min(4, this.aniso) }); }
      for (const sl of slices) {
        const mat = new THREE.ShaderMaterial({ vertexShader: inkVert, fragmentShader: inkFrag, glslVersion: THREE.GLSL3, transparent: true, depthTest: false, depthWrite: false,
          uniforms: { uPA: { value: 1 }, uMap: { value: tex }, uMapP: { value: texP }, uModern: U.uModern, uCamR: U.uCamR, uFillK: U.uFillK, uAheadOnly: { value: rec.P.era === 2 ? 1 : 0 }, uTexel: { value: new THREE.Vector2(1 / t.canvas.width, 1 / t.canvas.height) }, uAfter: { value: rec.P.kind === 'generated' ? 1 : 0 }, uRollAt: { value: rec.P.era >= 5 ? 1 : 0 },
            uSplit: { value: split ? 1 : 0 }, uOff: { value: sl.off }, uSplitW: U.uSplitW, uPX0: { value: rec.x0 }, uPX1: { value: rec.x1 },
            uEra: U.uEra, uTotal: U.uTotal, uPlayX: U.uPlayX, uFront: U.uFront, uTime: U.uTime, uLightMap: U.uLightMap, uBuf: U.uBuf } });
        const sh = sl.y1 - sl.y0;
        const g = new THREE.PlaneGeometry(t.w, sh, split ? Math.max(8, Math.round(t.w / 24)) : 1, 1);
        const uvA = g.attributes.uv; const v0 = 1 - sl.y1 / t.h, v1 = 1 - sl.y0 / t.h;
        for (let k = 0; k < uvA.count; k++) uvA.setY(k, v0 + uvA.getY(k) * (v1 - v0));
        const m = new THREE.Mesh(g, mat);
        m.position.set(t.x + t.w / 2, -(yOff + sl.y0 + sh / 2), 0); m.renderOrder = 3; m.frustumCulled = false;
        this.inkGroup.add(m);
        this.tiles.push({ m, x0: t.x, x1: t.x + t.w, tex, rec });
      }
    }
    this.rebuildGlows(); this.rebuildSlots();
  }

  quads(list, attrs) { // a plain indexed quad per item (aCorner spans -0.5..0.5); attrs: name -> [size, fn(item) -> array]
    const N = list.length, g = new THREE.BufferGeometry(), C = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
    const corner = new Float32Array(N * 8), idx = new Uint32Array(N * 6), pos = new Float32Array(N * 12), bufs = {};
    for (const [k, [sz]] of Object.entries(attrs)) bufs[k] = new Float32Array(N * 4 * sz);
    list.forEach((it, i) => {
      for (let v = 0; v < 4; v++) { corner[(i * 4 + v) * 2] = C[v][0]; corner[(i * 4 + v) * 2 + 1] = C[v][1]; }
      for (const [k, [sz, fn]] of Object.entries(attrs)) { const val = fn(it); for (let v = 0; v < 4; v++) bufs[k].set(val, (i * 4 + v) * sz); }
      idx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6);
    });
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('aCorner', new THREE.BufferAttribute(corner, 2));
    const out = {};
    for (const [k, [sz]] of Object.entries(attrs)) { out[k] = new THREE.BufferAttribute(bufs[k], sz); g.setAttribute(k, out[k]); }
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    return [g, out];
  }

  // take a piece's engraving off the GPU (the model's sample control swaps one sample for another)
  removePiece(rec) {
    for (const t of this.tiles.filter((t) => t.rec === rec)) { this.inkGroup.remove(t.m); t.m.geometry.dispose(); const u = t.m.material.uniforms; u.uMap.value?.dispose(); if (u.uMapP.value !== u.uMap.value) u.uMapP.value?.dispose(); t.m.material.dispose(); }
    this.tiles = this.tiles.filter((t) => t.rec !== rec); rec.rtiles = null; rec.rtilesV = null;
  }
  rebuildGlows() {
    const notes = this.line.pieces.flatMap((p) => (p.yOff == null ? [] : p.notes.map((n) => ({ n, p, y: p.yOff + n.y }))));
    if (this.glows) { this.lightScene.remove(this.glows); this.glows.geometry.dispose(); }
    const [g, a] = this.quads(notes, { aCenter: [2, ({ n, y }) => [n.x, y]], aSize: [2, ({ n }) => [Math.max(8, n.w * 1.15), Math.max(6, n.h * 1.15)]], aGlow: [1, () => [0]], aRing: [1, ({ n }) => [n.open || 0]], aOff: [1, ({ p, n }) => [p.sliceOff ? p.sliceOff[Math.min(p.sliceOff.length - 1, Math.max(0, n.staff - 1))] || 0 : 0]], aRange: [2, ({ p }) => [p.x0, p.x1]] });
    a.aGlow.setUsage(THREE.DynamicDrawUsage); this.glowAttr = a.aGlow;
    this.glows = new THREE.Mesh(g, this.glowMat); this.glows.frustumCulled = false; this.lightScene.add(this.glows);
    this.noteList = notes.map((x) => x.n);
  }

  // the roll: each note of the ragtime world and after is a slot at its pitch, from its onset to its end
  rebuildSlots() {
    const list = [];
    for (const p of this.line.pieces) {
      if (p.yOff == null || p.P.era < 5 || !p.notes.length) continue;
      const top = p.yOff + p.staffTop - 6, bot = p.yOff + p.staffBot + 6, span = Math.max(1, p.hi - p.lo);
      const h = Math.max(6, Math.min(11, ((bot - top) / (span + 1)) * 1.1));
      p.rows = span + 1;
      for (const n of p.notes) { n.rowY = bot - ((n.midi - p.lo) / span) * (bot - top); n.rowH = h; list.push({ x0: n.x - n.w * 0.45, x1: n.x2, y: n.rowY, h, after: p.P.kind === 'generated' ? 1 : 0 }); }
    }
    if (this.slots) { this.scene.remove(this.slots); this.slots.geometry.dispose(); }
    if (!list.length) return;
    const [g] = this.quads(list, { aRect: [4, (s) => [s.x0, s.y, s.x1, s.h]], aAfter: [1, (s) => [s.after]] });
    this.slots = new THREE.Mesh(g, this.slotMat); this.slots.frustumCulled = false; this.slots.renderOrder = 4;
    this.scene.add(this.slots);
  }

  // the cover's title block (drawn once per piece with the era's faces) and the roundel's density
  setNightArt(titleCanvas) { const old = this.titleTex6; this.titleTex6 = new THREE.CanvasTexture(titleCanvas); Object.assign(this.titleTex6, { flipY: false, minFilter: THREE.LinearFilter, generateMipmaps: false }); this.coverU6.uTitle.value = this.titleTex6; old.dispose(); }
  setCoverArt(titleCanvas, dens) {
    if (titleCanvas) { const old = this.titleTex; this.titleTex = new THREE.CanvasTexture(titleCanvas); this.titleTex.flipY = false; this.titleTex.minFilter = THREE.LinearFilter; this.titleTex.generateMipmaps = false; this.coverU.uTitle.value = this.titleTex; old.dispose(); }
    if (dens) { this.densData.set(dens); this.densTex.needsUpdate = true; }
  }

  resize(w, h) { this.w = w; this.h = h; this.renderer.setSize(w, h, false); this.u.uRes.value.set(w, h); this.u.uFillK.value = w < PHONE_W ? FILL_K : 0; }

  frame({ camX, dy = 0, playX, time, light, front, band, cover, barX, tracker = 0, rows = 40, chads = [], modern = 0, ph = 1, weights = null }) {
    this.u.uModern.value = modern; this.u.uCamR.value = camX + this.w; this.u.uDpr.value = this.dpr;
    if (this.lost) return;
    const U = this.u, r = this.renderer;
    U.uCamX.value = camX; U.uPH.value = ph; U.uPlayX.value = playX; U.uScreenX.value = playX - camX; U.uTime.value = time; U.uLight.value = light;
    U.uFront.value = front; U.uDy.value = dy; U.uBand.value.set(band[0] + dy, band[1] + dy);
    if (cover) {
      const c = this.coverU; c.uRise.value = cover.rise; c.uTitleA.value = cover.titleA; c.uBreath.value = cover.breath;
      c.uRect.value.set(...cover.rect); c.uLeftS.value = cover.left == null ? -1e5 : cover.left - camX; c.uExit.value = cover.exit || 0;
      c.uClipR.value = barX == null ? 1e5 : barX - camX - 8;
      const n6 = this.coverU6; n6.uRect.value.copy(c.uRect.value); n6.uRise.value = cover.night || 0; n6.uTitleA.value = cover.nightTitle || 0;
      n6.uLeftS.value = barX == null ? (cover.night > 0.5 ? -1e5 : 1e5) : barX - camX + 15;   /* in the pull-back (no bar on screen) the night is everywhere */ n6.uTitleOff.value = cover.nightOff || 0; if (cover.tbox) n6.uTBox.value.set(...cover.tbox); n6.uSBox.value.set(...(cover.sbox || [-9, -9, -8, -8])); c.uRound.value.set(cover.round[0], cover.round[1], cover.round[2]);
    }
    this.barU.uX.value = barX == null ? -1e5 : barX - camX; this.barU.uBot.value = this.h - 66;
    if (this._barTopW !== this.w) { this._barTopW = this.w; const b = document.querySelector('.bar'); this.barU.uTop.value = (b ? b.offsetHeight : 78) + 6; }   // the double rule starts below the top bar (design QA M9: red lines through the header)
    U.uSplitW.value = this.w * 0.55;
    { // the systems of worlds II to IV, nearest the view first: a plate (II), a ruled page (III), tint stones (IV)
      const mid = camX + this.w * 0.5, near = this.line.pieces.filter((p) => p.P.era >= 2 && p.P.era <= 4 && p.yOff != null && p.x1 > camX - 600 && p.x0 < camX + this.w + 600).sort((a, b) => Math.abs((a.x0 + a.x1) / 2 - mid) - Math.abs((b.x0 + b.x1) / 2 - mid));
      let k = 0; for (const p of near) { if (k >= 8) break; U.uPlateA.value[k] = weights ? weights[p.i] ?? 1 : 1; U.uPlateE.value[k] = p.P.era; { const mx = 14 * p.k, pad = platePad(p.P.era);   // registered to the staves: equal margins all round (gl/frame.js)
        U.uPlates.value[k++].set(p.x0 + mx - pad, p.x1 - mx + pad, plateTop(p.P.era, p.yOff + p.staffTop), p.yOff + p.staffBot + pad + 6); } } /* III and IV: the card top rule runs under the running title, never through it */ U.uNPlates.value = k; }
    U.uBarS.value = barX == null ? 1e5 : barX - camX; U.uV.value = tracker; U.uRows.value.set(rows, 0);
    { const A = this.chadAttr.aChad.array, B = this.chadAttr.aA.array;
      for (let i = 0; i < 160; i++) { const c = chads[i]; for (let v = 0; v < 4; v++) { const o = (i * 4 + v); if (c) { A.set([c.x, c.y, c.s, c.r], o * 4); B[o] = c.a; } else B[o] = 0; } }
      this.chadAttr.aChad.needsUpdate = true; this.chadAttr.aA.needsUpdate = true; }
    this.cam.left = camX; this.cam.right = camX + this.w; this.cam.top = dy; this.cam.bottom = -this.h + dy; this.cam.updateProjectionMatrix();
    for (const t of this.tiles) { const pa = weights ? weights[t.rec.i] ?? 1 : 1; t.m.material.uniforms.uPA.value = pa; t.m.visible = pa > 0.003 && t.x1 > camX - 50 && t.x0 < camX + this.w + 50; }   // one plate at a time
    if (this.glowAttr) { const a = this.glowAttr.array, L = this.noteList; for (let i = 0; i < L.length; i++) { const v = L[i].glow; a[i * 4] = a[i * 4 + 1] = a[i * 4 + 2] = a[i * 4 + 3] = v; } this.glowAttr.needsUpdate = true; }
    const buf = r.getDrawingBufferSize(this._v2 || (this._v2 = new THREE.Vector2()));
    U.uBuf.value.copy(buf);
    const lw = Math.max(4, Math.round(buf.x / 2)), lh = Math.max(4, Math.round(buf.y / 2));
    if (this.lightRT.width !== lw || this.lightRT.height !== lh) this.lightRT.setSize(lw, lh);
    const P = this.perf; if (P) P.begin();
    r.setRenderTarget(this.lightRT); r.setClearColor(0x000000, 0); r.clear(); if (this.glows) r.render(this.lightScene, this.cam);   // clear alpha 0: the alpha sums the filled heads' discs
    r.setRenderTarget(null); r.setClearColor(0xe6e0d6, 1);
    r.render(this.scene, this.cam);
    if (P) P.end();
    this.scaleQuality();
  }

  scaleQuality() {
    const now = performance.now();
    if (this.lastT) this.frameTimes.push(now - this.lastT);
    this.lastT = now;
    if (this.frameTimes.length < 90) return;
    const ft = this.frameTimes.slice().sort((a, b) => a - b)[Math.floor(this.frameTimes.length * 0.8)];
    this.frameTimes.length = 0;
    let d = this.dpr;
    // at 0.75 the browser upscales the canvas, and that resampling is the paper's 4 px lattice the gates called blocky
    // a slow device may still step down to 0.75 for frame rate; an automated capture (or ?hq) keeps 1x, so a gate
    // judges the page at its own resolution rather than the scaler's emergency setting (director, 2026-11-24)
    const floor = navigator.webdriver || /[?&]hq\b/.test(location.search) ? Math.min(1, devicePixelRatio || 1) : 0.75;
    if (ft > 21 && d > floor) d = Math.max(floor, d - 0.25);
    else if (ft < 15 && d < this.maxDpr && now - this.lastScale > 4000) d = Math.min(this.maxDpr, d + 0.25);
    if (d !== this.dpr) { this.dpr = d; this.lastScale = now; this.renderer.setPixelRatio(d); this.renderer.setSize(this.w, this.h, false); }
    document.documentElement.dataset.dpr = String(this.dpr);
  }
}
