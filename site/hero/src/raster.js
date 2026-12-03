// Rasterize an engraved system (Verovio SVG) into canvas tiles: black ink on transparent, `r` device pixels per
// line pixel, tiles at most `maxW` device pixels wide. Shared by the WebGL and 2D tiers.
const imgCache = new Map();
function svgImage(svg, w, h) {
  const key = `${svg.length}:${svg.slice(-80)}:${w}x${h}`;
  if (imgCache.has(key)) return imgCache.get(key);
  const sized = svg.replace('<svg ', `<svg width="${w}" height="${h}" preserveAspectRatio="none" style="color:#000" `);
  const url = URL.createObjectURL(new Blob([sized], { type: 'image/svg+xml' }));
  const pr = new Promise((res, rej) => { const im = new Image(); im.decoding = 'async'; im.onload = () => res(im); im.onerror = rej; im.src = url; })
    .finally(() => setTimeout(() => URL.revokeObjectURL(url), 1000));
  imgCache.set(key, pr);
  return pr;
}

export async function rasterize(rec, r, maxW = 4096, periodSvg = null) {
  const W = Math.ceil(rec.w * r), H = Math.ceil(rec.h * r);
  // the model's staff lines print grey, so its vermilion notes stand clear of them
  const svg = rec.P.kind === 'generated' ? rec.P.svg.replace(/(<svg[^>]*>)/, '$1<style>g.staff > path, g.barLine path { stroke: #8c8378; }</style>') : rec.P.svg;
  const im = await svgImage(svg, W, H);
  const imP = periodSvg ? await svgImage(periodSvg, W, H) : null;
  const tiles = [];
  for (let sx = 0; sx < W; sx += maxW) {
    const tw = Math.min(maxW, W - sx);
    const c = document.createElement('canvas'); c.width = tw; c.height = H;
    const g = c.getContext('2d');
    g.drawImage(im, sx, 0, tw, H, 0, 0, tw, H);
    let cP = null;
    if (imP) { cP = document.createElement('canvas'); cP.width = tw; cP.height = H; cP.getContext('2d').drawImage(imP, sx, 0, tw, H, 0, 0, tw, H); }
    tiles.push({ canvas: c, canvasP: cP, x: rec.x0 + sx / r, w: tw / r, h: H / r });
    await new Promise((res) => (window.requestIdleCallback ? requestIdleCallback(res, { timeout: 60 }) : setTimeout(res, 0)));
  }
  return tiles;
}
