// GLSL for the line (art-direction bible, design lane 8c440bd). World units are CSS pixels of the line; y grows
// downwards. The era texture (512 x 5, along the line) holds per-world values:
//   row 0: paper rgb, grain | row 1: paper-2 rgb, technique/6 | row 2: ink rgb, bleed | row 3: roll rgb | row 4: slot rgb
// Techniques (one per world): 1 letterpress on laid paper, 2 intaglio with plate tone, 3 clean engraving on wove,
// 4 lithograph, 5 halftone cover and the roll, 6 the model's own (the roll in vermilion).
export const NOISE = /* glsl */`
float hash12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float vnoiseP(vec2 p, float per){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.-2.*f);
  float a = hash12(mod(i, per)), b = hash12(mod(i + vec2(1,0), per)), c = hash12(mod(i + vec2(0,1), per)), d = hash12(mod(i + vec2(1,1), per));
  return mix(mix(a,b,u.x), mix(c,d,u.x), u.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.-2.*f);
  return mix(mix(hash12(i),hash12(i+vec2(1,0)),u.x), mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),u.x), u.y); }
float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++){ s += a * vnoise(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
`;
const ERA = /* glsl */`
uniform sampler2D uEra; uniform float uTotal;
vec4 era(float row, float x){ return texture(uEra, vec2(clamp(x / max(1., uTotal), 0., 1.), (row + .5) / 5.)); }
float techW(float tech, float i){ return clamp(1. - abs(tech - i), 0., 1.); }
`;

// A tileable sheet, baked once: R = surface height (fine, isotropic), G = short fibres, B = foxing spots, A = grain
export const paperBakeFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vUv;
${NOISE}
float fbmP(vec2 p, float per){ float s = 0., a = .5; for (int i = 0; i < 5; i++){ s += a * vnoiseP(p, per); p *= 2.; per *= 2.; a *= .5; } return s; }
void main(){
  // fine relief at periods off the pixel grid (256 cells over 1024 px made a 4 px lattice the raking light picked out)
  float h = fbmP(vUv * 32., 32.) * .7 + (vnoiseP(vUv * 181., 181.) * .6 + vnoiseP(vUv * 97., 97.) * .4) * .3;
  // short fibres, each with its own direction (three shared directions read as parallel diagonal streaks)
  float fib = 0.;
  vec2 gq = vUv * 56., gi = floor(gq);
  for (int oy = -1; oy <= 1; oy++) for (int ox = -1; ox <= 1; ox++) {
    vec2 cell = gi + vec2(float(ox), float(oy)), key = mod(cell, 56.);
    if (hash12(key + 17.) > .55) continue;
    float ang = hash12(key + 5.) * 6.2832, len = .35 + .45 * hash12(key + 9.);
    vec2 d = vec2(cos(ang), sin(ang)), c0 = cell + vec2(hash12(key + 1.), hash12(key + 2.));
    vec2 pq = gq - c0; float t = clamp(dot(pq, d), -len, len);
    float dist = length(pq - d * t) * 1024. / 56.;     // in texels
    fib += (1. - smoothstep(.35, 1.1, dist)) * (.35 + .4 * hash12(key + 3.));
  }
  vec2 c = vUv * 128.; vec2 ci = floor(c); vec2 cf = fract(c) - .5;
  float r = hash12(ci + 7.);
  vec2 off = vec2(hash12(ci + 1.), hash12(ci + 2.)) - .5;
  float sz = .06 + .18 * hash12(ci + 3.);
  float spot = r > .965 ? 1. - smoothstep(sz * .35, sz, length(cf - off * .5)) : 0.;
  float grain = vnoiseP(vUv * 700., 700.);
  fragColor = vec4(h, clamp(fib, 0., 1.), spot, grain);
}`;

export const fullVert = /* glsl */`
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;

// the paper. With uSheet = 1 it draws only the strip's band, as a sheet laid over the 1909 cover.
export const paperFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vUv;
uniform sampler2D uPaper, uLightMap;
uniform vec2 uRes, uBuf, uBand;
uniform float uCamX, uPlayX, uLight, uTime, uSheet, uDy, uPH;
uniform vec4 uPlates[8]; uniform float uPlateA[8]; uniform float uPlateE[8]; uniform int uNPlates;
uniform sampler2D uMatLaid, uMatPlate, uMatWove, uMatCover, uMatRoll; uniform float uMatOn, uDpr;
${NOISE}
${ERA}
void main(){
  vec2 s = vec2(vUv.x, 1. - vUv.y) * uRes;
  vec2 w = vec2(uCamX + s.x, s.y - uDy);
  vec4 e0 = era(0., w.x), e1 = era(1., w.x), e2 = era(2., w.x), e3 = era(3., w.x);
  float tech = e1.a * 6.;
  float wLaid = techW(tech, 1.), wPlate = techW(tech, 2.), wWove = techW(tech, 3.), wLitho = techW(tech, 4.), wRoll = clamp(tech - 4., 0., 1.);
  float inBand = smoothstep(uBand.x - 26., uBand.x - 22., s.y) * (1. - smoothstep(uBand.y + 22., uBand.y + 26., s.y));
  if (uSheet > .5 && (inBand < .01 || wRoll < .01)) discard;
  vec2 tuv = w / 1024.;
  vec4 P = texture(uPaper, tuv);
  float hx = texture(uPaper, tuv + vec2(1./1024., 0.)).r - texture(uPaper, tuv - vec2(1./1024., 0.)).r;
  float hy = texture(uPaper, tuv + vec2(0., 1./1024.)).r - texture(uPaper, tuv - vec2(0., 1./1024.)).r;
  vec3 col = e0.rgb;
  // real paper, from scans of period objects (design lane's material packs): its luminance detail, relief and grain,
  // tinted by the world's own paper colour
  float wCover = clamp(tech - 4., 0., 1.);
  float wSum = wLaid + wPlate + wWove + wCover;
  vec3 mat = vec3(.5, .5, .5); vec2 mg = vec2(0.);
  if (uMatOn > .5 && wSum > .01) {
    // relief from the height map's slope over 3 texels at a softer mip, and the detail at a half-step bias: a 1-texel
    // difference amplified the laid pack's 4 px resampling lattice into visible blocks (tools/periodicity.py)
    vec2 muv = w * uDpr / 1024.; vec2 e = vec2(3. * uDpr / 1024., 0.);
    #define MAT(T, wt) if (wt > .001) { vec3 m = texture(T, muv, .6).rgb; mat += (m - .5) * wt; mg += wt * vec2(texture(T, muv + e.xy, 1.6).g - texture(T, muv - e.xy, 1.6).g, texture(T, muv + e.yx, 1.6).g - texture(T, muv - e.yx, 1.6).g) / 3.; }
    MAT(uMatLaid, wLaid) MAT(uMatPlate, wPlate) MAT(uMatWove, wWove) MAT(uMatCover, wCover)
    mat = .5 + (mat - .5) / max(1., wSum);
    hx = mix(hx, mg.x * .7, min(1., wSum)); hy = mix(hy, mg.y * .7, min(1., wSum));
    col *= mix(1., .5 + mat.r, .36 * min(1., wSum));
  }
  // I. laid paper: fine laid lines and straight chain lines every 64 px
  float laidL = .5 + .5 * sin(w.y * 6.2831 / 3.6);
  float cx = mod(w.x, 64.) - 32.;
  float chain = exp(-cx * cx / 3.);
  col *= 1. - wLaid * (laidL * .018 + chain * .03) * (1. - .75 * uMatOn);
  // II. the copper plate: each system sits on its own plate, pressed into the paper. Inside, the plate tone left by
  // the wiping, heavier toward the edges; at the edge a bevel that catches the light; outside, the plate mark.
  float bandMid = (uBand.x + uBand.y) * .5;
  vec3 colPre = col;   // the systems' plates, rules and stones fade out at the left edge (a leaving card is never cut)
  for (int i = 0; i < 8; i++) {
    if (i >= uNPlates) break;
    vec4 R = uPlates[i];
    vec2 c = vec2((R.x + R.y) * .5, (R.z + R.w) * .5 + uDy), hs = vec2((R.y - R.x) * .5, (R.w - R.z) * .5);
    vec2 q = vec2(w.x, s.y) - c;
    vec2 dd = abs(q) - hs;
    float sd = length(max(dd, 0.)) + min(max(dd.x, dd.y), 0.);   // < 0 inside the plate
    if (sd > 64.) continue;
    vec3 colP = col;   // this plate's whole effect fades with its piece (one plate at a time)
    // each plate in its own piece's world, not the smoothed era under it (design QA HM8: at 1778 the copper plate's
    // shadow showed with the ruled frame)
    float pe = uPlateE[i], wPlate = step(abs(pe - 2.), .5), wWove = step(abs(pe - 3.), .5), wLitho = step(abs(pe - 4.), .5);
    float inside = 1. - smoothstep(-1., 1., sd);
    float wipe = smoothstep(-140., -6., sd);
    col = mix(col, e1.rgb, inside * (.08 + .2 * wipe) * wPlate);   // plate tone: a paper ground with some body, not a grey card
    // the bevel: a 5 px slope; the side facing up and left is lit, the other shaded
    float bev = (1. - smoothstep(0., 5., -sd)) * inside;
    vec2 nrm = normalize(sign(q) * max(dd + 5., 0.) + 1e-4);
    float lit = dot(nrm, normalize(vec2(-.6, -.8)));
    col *= 1. + wPlate * bev * .07 * lit;   // a pressed edge, not a glass slab
    // the plate mark: the paper is pressed down just outside the edge
    col *= 1. - wPlate * (1. - smoothstep(0., 3.5, abs(sd - 2.))) * .26;   // a real edge, pressed
    // III. wove paper, wide margin, one hairline rule around the system and nothing else
    if (wWove > .01) { float sq = max(dd.x, dd.y); col = mix(col, e2.rgb, wWove * (1. - smoothstep(.25, .9, abs(sq - 18.))) * .55); }
    // IV. lithography: two tint stones (buff, Prussian) under the key stone, drawn in crayon, a little out of
    // register until the playhead reaches the system (2 px to 0)
    if (wLitho > .01) {
      float reg = 2.2 * (1. - smoothstep(R.x - 420., R.x - 60., uPlayX));
      // the stone's edge wanders slowly and fades unevenly; inside, crayon grain thresholded by tone
      float edgeN = (fbm(w * .011) - .5) * 16.;
      float nz = .55 * vnoise(w * 1.4) + .45 * fbm(w * .21);
      vec2 qb = q - vec2(reg, -.6 * reg), qp = q + vec2(reg, -.6 * reg);
      vec2 db = abs(qb) - hs - 30.; float sdb = max(db.x, db.y);
      vec2 dp = abs(qp) - hs - 16.; float sdp = max(dp.x, dp.y);
      float fadeB = smoothstep(-26., 0., -(sdb + edgeN));
      float buff = fadeB * smoothstep(-.1, .2, .9 * (.55 + .45 * fadeB) - nz);
      // the Prussian stone: one crayon rule framing the system, a key-line cover's border
      float frame = 1. - smoothstep(.6, 2.2, abs(sdp + edgeN * .15));
      float prus = frame * smoothstep(-.1, .15, .7 - nz);
      col = mix(col, e1.rgb * .98, buff * wLitho * .7);
      col = mix(col, vec3(.194, .349, .477), prus * wLitho * .75);
    }
    col = mix(colP, col, uPlateA[i]);
  }
  col = mix(colPre, col, smoothstep(0., 170., s.x) * (1. - smoothstep(uRes.x - 170., uRes.x, s.x)));   // a card never runs into either edge
  // V and VI. the roll: left of the playhead, inside the strip, the sheet has become a punched paper roll
  float roll = wRoll * inBand * (1. - smoothstep(uPlayX - 1., uPlayX + 1., w.x));
  vec3 rollC = e3.rgb * (.97 + .05 * vnoise(vec2(w.x * .02, w.y * 1.6)));
  // at the tracker bar the light is behind the roll: the paper glows with its own fibre formation (a backlit scan)
  float back = exp(-max(0., uPlayX - w.x) / 90.) * step(w.x, uPlayX + 1.);
  float tr = uMatOn > .5 ? .5 + texture(uMatRoll, w * uDpr / 512.).r : 1.;
  rollC = mix(rollC, rollC * vec3(.86, .7, .46) * (.86 + .22 * tr), back * .9);   // backlit: the paper glows a dim amber (about a tenth of a hole), its fibres showing
  col = mix(col, rollC, roll);
  float grainK = e0.a;
  col *= 1. - P.g * .05 * (1. - wWove * .7);
  col = mix(col, col * vec3(.84, .72, .56), P.b * .45 * (1. - wWove) * (1. - roll));
  col *= 1. - grainK + grainK * 1.7 * mix(P.a, mat.b, uMatOn * min(1., wSum)) * .6;
  // the playhead is light, not colour: the paper lifts under it, and its light rakes the relief nearby
  vec3 n = normalize(vec3(-hx * 10., -hy * 10., 1.));
  vec3 L = vec3(uPlayX - w.x, bandMid - s.y, 120.);
  float dist = length(L.xy);
  float rake = clamp(dot(n, normalize(L)), 0., 1.);
  float near = exp(-dist * dist / (2. * 320. * 320.));
  float vBand = smoothstep(uBand.x - 70., uBand.x - 10., s.y) * (1. - smoothstep(uBand.y + 10., uBand.y + 70., s.y));
  float lift = exp(-pow((w.x - uPlayX) / 9., 2.)) * vBand;
  col *= .97 + .04 * mix(.6, rake, .35 + .65 * near);
  col += .06 * lift * (1. + .5 * uLight) * uPH;
  float hl = texture(uLightMap, gl_FragCoord.xy / uBuf).g;
  col += .07 * clamp(hl, 0., 1.);
  vec2 v = (s / uRes - .5) * vec2(1., 1.25);
  col *= 1. - .14 * smoothstep(.3, .95, length(v));
  float a = 1.;
  if (uSheet > .5) {
    a = inBand * wRoll;
    float edge = min(abs(s.y - (uBand.x - 24.)), abs(s.y - (uBand.y + 24.)));
    col *= 1. - .25 * (1. - smoothstep(0., 1.2, edge));
  }
  fragColor = vec4(col, a);
}`;

// the part-books (world I): each voice's staff is its own strip; away from the playhead the strips drift apart, as
// singers read their own books, and they meet into a score under the playhead
export const SPLIT = /* glsl */`
uniform float uSplitW;
float spread(float x, float playX){ return 0.; }   // the part-book drift is retired: every lay critic read it as distortion
float taper(float x, float a, float b){ return smoothstep(a, a + 260., x) * (1. - smoothstep(b - 260., b, x)); }
`;
export const inkVert = /* glsl */`
varying vec2 vUv; varying vec2 vW;
uniform float uPlayX, uSplit, uOff, uPX0, uPX1;
${SPLIT}
void main(){
  vUv = uv; vec4 w = modelMatrix * vec4(position, 1.);
  w.y -= uSplit * uOff * spread(w.x, uPlayX) * taper(w.x, uPX0, uPX1);
  vW = vec2(w.x, -w.y); gl_Position = projectionMatrix * viewMatrix * w; }`;

export const inkFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vUv; varying vec2 vW;
uniform sampler2D uMap, uMapP, uLightMap;
uniform float uModern, uAheadOnly, uCamR, uPA, uFillK;
uniform vec2 uTexel, uBuf;
uniform float uPlayX, uFront, uTime, uAfter, uRollAt;
${NOISE}
${ERA}
void main(){
  vec4 e1 = era(1., vW.x), e2 = era(2., vW.x);
  float tech = e1.a * 6.;
  float wLaid = techW(tech, 1.), wPlate = techW(tech, 2.), wRoll = clamp(tech - 4., 0., 1.);
  vec3 inkC = e2.rgb; float bleedK = e2.a;
  // one reading at a time, never both overlapping (director, 2026-11-24: the blended band read as colliding
  // noteheads): the era's own notation, or modern engraving on the toggle; world II's plate is inked as it sounds
  // (the same glyphs filled, so its edge at the playhead cannot double a notehead)
  // the bible's amended rule (design lane, 0d47f25): outside the light only the era's notation, inside only the
  // modern engraving, swapped at a soft edge of 6 px, never both laid over each other
  float inLight = 1. - smoothstep(53., 59., abs(vW.x - uPlayX));
  float wMod = max(max(uModern, inLight), uAheadOnly);   // world II: the same filled glyphs throughout (no hollow heads)
  #define INK(uv, b) mix(texture(uMapP, uv, b).a, texture(uMap, uv, b).a, wMod)
  float a = INK(vUv, 0.);
  float soft = INK(vUv, 1.6);
  float wide = INK(vUv, 3.2);
  float fib = fbm(vW * .55);
  float bleed = smoothstep(.06, .55, wide * (.55 + .9 * fib)) * .2 * bleedK;
  float edgeK = a * (1. - smoothstep(.55, 1., soft));
  float body = mix(.8, 1., smoothstep(.25, .95, soft)) * (.92 + .1 * vnoise(vW * 1.3));
  body = mix(body, body * (1. + .35 * edgeK), wLaid);
  float ink = clamp(max(a * body, bleed), 0., 1.);
  float wob = (fbm(vec2(vW.y * .018, uTime * .15)) - .5) * 120.;
  float inked = 1. - smoothstep(uFront - 160. + wob, uFront + wob, vW.x);
  // world II: ahead of the light the plate is cut but not inked, shown as blind embossing (the filled shape raised in
  // paper tone by the raking light; bible amended at ab14069); behind it, inked
  inked = min(inked, 1. - uAheadOnly * smoothstep(uPlayX + 56., uPlayX + 62., vW.x));   // inked at and behind the light
  float eL = INK(vUv - uTexel * 1.2, 0.) - INK(vUv + uTexel * 1.2, 0.);
  vec3 c = inkC;
  c = mix(c, c + .14, wPlate * max(0., eL) * .9);
  vec3 rgbM = texture(uMap, vUv).rgb;
  c = mix(c, mix(vec3(.72, .19, .1), vec3(.5, .46, .42), smoothstep(.2, .45, rgbM.r)), uAfter);
  vec4 lm = texture(uLightMap, gl_FragCoord.xy / uBuf);   // r core, g halo, b the open heads' ring mask
  c = mix(c, c * .45, clamp(lm.r, 0., 1.));
  ink = max(ink, a * lm.r);
  // the roll: what has passed the playhead was punched through
  float gone = uRollAt * wRoll * (1. - smoothstep(uPlayX - 14., uPlayX - 1., vW.x));
  vec4 inkCol = vec4(c, ink);
  vec4 blind = vec4(eL > 0. ? vec3(1.) : vec3(.25, .18, .1), clamp(abs(eL) * .42, 0., .26));
  // world II's cut ahead of the light: the whole filled shape as a raised face, its upper-left rim lit and lower-right
  // rim shaded by the raking light (a head never reads hollow)
  float rim = clamp(abs(eL) * 1.25, 0., .62);   // more relief: the cut reads as a raised shape, not empty paper
  // raised paper, no ink (owner, 2026-11-24: grey heads read as rendering errors): the face is the paper's own colour
  // lifted a little, the upper-left rim catches the light and the lower-right rim falls into shadow. The shadow is
  // darkened a quarter of the way to a deep brown and falls stronger (owner, 2026-11-26, "Paper, darker edges", over
  // 4904c9f's bare copper; design gate of 6c0e1f0, HD4: bde22ec's paper was 1.07-2.2:1): 3.5-3.7:1 median ahead
  float aM = texture(uMap, vUv).a;
  vec3 paperC = era(0., vW.x).rgb;
  vec3 faceC = min(vec3(1.), paperC * 1.045 + .012);
  // open heads (the light map's blue, from the glow quads): the shaded rim goes .6 of the way to deep brown and falls
  // 2.45x, not .25 and 1.35x (owner, 2026-11-26, "open notes darker"); every other head keeps ringK 0, so is unchanged
  // filled heads at phone width (owner, 2026-11-27, "the filled rims darker is better I think"): their shaded rim goes
  // uFillK (.3 below 760 px, else 0) of the way to the open heads', inside each filled head's own disc (the light map's
  // alpha) only, so stems, beams and staff lines keep 8028bfc's weight (design's gate of a71a4d7; the director's GL-only fix)
  float ringK = max(clamp(lm.b, 0., 1.), uFillK * clamp(lm.a, 0., 1.));
  vec3 shC = mix(paperC * vec3(.56, .52, .46), vec3(.17, .12, .08), .25 + .35 * ringK);
  float rimA = eL > 0. ? rim : min(1., rim * (1.35 + 1.1 * ringK));
  vec4 cut = vec4(mix(faceC * .985, eL > 0. ? vec3(1., .995, .97) : shC, smoothstep(0., .32, rim)), max(aM * .7, rimA));
  blind = mix(blind, cut, uAheadOnly);
  blind.a *= 1. - smoothstep(.85, .98, gl_FragCoord.x / uBuf.x);   // the cut fades in over the last 15% of the width, as the left edge (it was 220 px: most of a phone's screen, HD4)
  vec4 o = mix(blind, inkCol, inked);
  o.a *= 1. - gone;
  o.a *= smoothstep(.015, .15, gl_FragCoord.x / uBuf.x);
  o.a *= uPA;   // the score leaving at the left fades out rather than being cut
  if (o.a < .004) discard;
  fragColor = o;
}`;

export const glowVert = /* glsl */`
attribute vec2 aCorner; attribute vec2 aCenter; attribute vec2 aSize; attribute float aGlow; attribute float aOff; attribute vec2 aRange; attribute float aRing;
uniform float uPlayX;
varying vec2 vP; varying float vG; varying float vR;
${SPLIT}
void main(){
  vG = aGlow; vR = aRing;
  float grow = 1. + 3.4 * aGlow;
  vec2 p = aCenter + aCorner * aSize * grow * 1.6;
  p.y += aOff * spread(aCenter.x, uPlayX) * taper(aCenter.x, aRange.x, aRange.y);
  vP = aCorner * grow * 1.6;
  gl_Position = projectionMatrix * viewMatrix * vec4(p.x, -p.y, 0., 1.);
}`;
export const glowFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vP; varying float vG; varying float vR;
uniform float uFillK;
void main(){
  if (vG < .003 && vR < .5 && uFillK <= 0.) discard;
  float d = length(vP);
  float disc = 1. - smoothstep(.6, .72, d / (1. + 3.4 * vG));
  float ringM = vR * disc;   // an open head's own disc (blue): the cut darkens its rim there
  // a filled head's own disc (alpha, below PHONE_W only): its darker rim stays on the head (design's gate of a71a4d7,
  // 2026-11-28: uFillK over the whole cut darkened world II's stems, beams and staff lines at 390 in this tier)
  float fillM = uFillK > 0. ? (1. - vR) * disc : 0.;
  float core = (1. - smoothstep(.62, .8, d)) * smoothstep(.1, .9, vG);
  float halo = exp(-d * d * .45) * vG;
  fragColor = vec4(core, halo, ringM, fillM);
}`;

// the roll's punched slots: one quad per note, punched as its note passes the playhead (height 0.6 to 1 over 14 px
// of travel), growing while the note sounds; the edge is a torn lip that catches the playhead's light
export const slotVert = /* glsl */`
attribute vec2 aCorner; attribute vec4 aRect; attribute float aAfter;
uniform float uPlayX;
varying vec2 vL; varying vec2 vSize; varying float vAge; varying float vAfter; varying vec2 vW;
void main(){
  float x0 = aRect.x, x1 = min(aRect.z, uPlayX);
  vAge = clamp((uPlayX - x0) / 14., 0., 1.);
  float h = aRect.w * (.6 + .4 * vAge);
  float w = max(0., x1 - x0);
  vec2 c = vec2(x0 + w * .5, aRect.y);
  vec2 sz = vec2(w + 14., h + 14.);
  vec2 p = c + aCorner * sz;
  vL = aCorner * sz; vSize = vec2(w, h); vAfter = aAfter; vW = p;
  gl_Position = projectionMatrix * viewMatrix * vec4(p.x, -p.y, 0., 1.);
}`;
// a hole is negative space cut through the roll to the dark platen: an inner shadow under the upper edge, a paper
// lip on the lower edge, no highlight. Long notes are chains of small round perforations, as on real rolls.
export const slotFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vL; varying vec2 vSize; varying float vAge; varying float vAfter; varying vec2 vW;
uniform float uDy, uPlayX, uMatOn; uniform vec2 uBand; uniform vec3 uSlot, uAfterC, uRoll; uniform sampler2D uPerfs;
${NOISE}
float sdBox(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
void main(){
  float sy = vW.y + uDy;
  if (vSize.x < .5 || vAge <= 0. || sy < uBand.x - 22. || sy > uBand.y + 22.) discard;
  float h = vSize.y;
  float torn = (vnoise(vW * 1.1) - .5) * .35;
  float d;
  if (vSize.x > h * 2.6) {
    float cell = h * 1.25;
    float px = mod(vL.x + vSize.x * .5, cell) - cell * .5;
    d = length(vec2(px, vL.y)) - h * .44 + torn;
    // a crisp punch: hard edge at 0.85 of the radius (where half the light is gone in the measured profile),
    // with a ragged fibre rim of a pixel or two
    d = length(vec2(px, vL.y)) - h * .5 * .85 + (vnoise(vW * 2.3) - .5) * .7;
    if (abs(vL.x) > vSize.x * .5 + 1.) d = 9.;
  } else d = sdBox(vL, vec2(vSize.x, h) * .5, min(h * .5, 1.8)) + torn;
  float glowH = exp(-max(0., uPlayX - vW.x) / 170.) * (1. - vAfter) * vAge;
  if (d > 1.4) {   // outside the hole: only the halo of the lamp's light, near the bar
    float halo = glowH * (1. - smoothstep(1.4, 9., d)) * .85;
    if (halo < .01) discard;
    fragColor = vec4(vec3(1., .93, .78), halo); return;
  }
  vec3 platen = mix(uSlot * .42, uAfterC * .55, vAfter);
  // the lamp is behind the roll: every hole lets its light through, brightest at the bar, never a printed dot
  float glowT = max(.42 * (1. - vAfter), exp(-max(0., uPlayX - vW.x) / 380.));
  platen = mix(platen, vec3(1., .95, .82), glowT * .95);   // the lamp's own colour through the hole
  float y = vL.y / max(1., h * .5);               // -1 at the top edge, +1 at the bottom
  vec3 c = platen * mix(.55, 1., smoothstep(-1., .2, y));
  float lip = (1. - smoothstep(.0, 1.2, abs(d - .5))) * smoothstep(.1, .8, y);
  c = mix(c, uRoll * .93, lip);
  float a = (d < 0. ? 1. : lip) * vAge;
  if (a < .004) discard;
  fragColor = vec4(c, a);
}`;

// chads: the paper punched out of each hole falls out of frame with gravity and a slight spin
export const chadVert = /* glsl */`
attribute vec2 aCorner; attribute vec4 aChad; attribute float aA;
varying vec2 vL; varying float vA;
void main(){
  float r = aChad.w; mat2 R = mat2(cos(r), -sin(r), sin(r), cos(r));
  vec2 p = aChad.xy + R * (aCorner * vec2(aChad.z, aChad.z * .8));
  vL = aCorner; vA = aA;
  gl_Position = projectionMatrix * viewMatrix * vec4(p.x, -p.y, 0., 1.);
}`;
export const chadFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vL; varying float vA;
uniform vec3 uRoll;
void main(){
  if (vA < .01) discard;
  float e = length(vL * vec2(1., 1.1));
  vec3 c = uRoll * mix(1.1, .7, smoothstep(-.4, .5, dot(vL, normalize(vec2(.6, .8)))));
  if (e > .5) discard;
  fragColor = vec4(c, vA * (1. - smoothstep(.44, .5, e)));
}`;

// the tracker bar: a player piano's real playhead, a brass bar with a port at every pitch, light raking along it
export const trackerFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vUv;
uniform vec2 uRes, uBand; uniform float uScreenX, uV, uTime, uLight; uniform vec2 uRows;  // rows: count, 0
${NOISE}
void main(){
  if (uV < .01) discard;
  vec2 s = vec2(vUv.x, 1. - vUv.y) * uRes;
  float top = uBand.x - 30., bot = uBand.y + 30.;
  float dx = s.x - uScreenX;
  float hw = 8.;
  float inY = step(top, s.y) * step(s.y, bot);
  // its shadow on the roll, to the right (the light comes from the left)
  float sh = inY * (1. - smoothstep(0., 14., dx - hw)) * step(hw, dx) * .28;
  if (abs(dx) > hw && sh < .003) discard;
  if (abs(dx) > hw) { fragColor = vec4(vec3(.1, .07, .03), sh * uV); return; }
  float n = dx / hw;                                  // -1..1 across the cylinder
  float body = sqrt(max(0., 1. - n * n));
  vec3 brass = mix(vec3(.36, .25, .09), vec3(.78, .6, .3), body);
  float rakeY = fract((s.y - top) / (bot - top) * .5 - uTime * .06);
  float spec = pow(max(0., 1. - abs(n + .38) * 3.2), 3.) * (.55 + .45 * smoothstep(.0, .5, abs(rakeY - .5)));
  brass += vec3(1., .9, .7) * spec * (.6 + .4 * uLight);
  brass *= .92 + .1 * vnoise(vec2(s.y * .6, n * 3.));
  // the ports: one per pitch row, dark, as the roll's holes pass over them
  float rows = max(2., uRows.x);
  float rh = (uBand.y - uBand.x + 12.) / rows;
  float ry = mod(s.y - (uBand.x - 6.), rh) - rh * .5;
  float port = (1. - smoothstep(1.4, 2.2, abs(ry))) * (1. - smoothstep(2.2, 3.2, abs(dx))) * step(uBand.x - 6., s.y) * step(s.y, uBand.y + 6.);
  brass = mix(brass, vec3(.06, .04, .02), port);
  // rounded caps
  float cap = smoothstep(top - 1., top + 3., s.y) * (1. - smoothstep(bot - 3., bot + 1., s.y));
  fragColor = vec4(brass, cap * uV);
}`;

// the 1909 cover: one printer's green, a paper-white title knocked out of it, and a halftone roundel drawn from the
// piece's notes at 45 degrees (cell 7.5 px, dot size from the square root of tone)
export const coverFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vUv;
uniform vec2 uRes; uniform vec4 uRect; uniform vec3 uRound;
uniform sampler2D uTitle, uDens, uPaper;
uniform vec3 uGreen, uGreen2, uPaperC;
uniform float uRise, uTitleA, uBreath, uTime, uBarS, uLeftS, uExit, uClipR, uNight, uTitleOff; uniform vec4 uTBox, uSBox;
uniform vec2 uBand;
${NOISE}
void main(){
  vec2 s = vec2(vUv.x, 1. - vUv.y) * uRes;
  float lift = (1. - uRise) * 48. - uExit * uExit * uRes.y * 1.08;
  vec4 R = uRect; R.y += lift;
  vec2 q = (s - R.xy) / R.zw;
  // the cover begins where its world begins, with a torn edge, and the double bar cuts it
  float le = uLeftS + (fbm(vec2(2., s.y * .05)) - .5) * 9.;
  // across the ribbon the green and the night meet without the paper gap or torn fibres, so the timeline's labels
  // stay on one ground (design lane: the seam's pale band erased "1750")
  float rz = step(uRes.y - 84., s.y);
  float leC = le - 26. * rz * uNight, clipC = uClipR + 26. * rz * (1. - uNight);
  if (q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1. || uRise < .002 || uExit > .995 || s.x < leC || s.x > clipC) discard;
  // the window: torn out of the green where the strip crosses
  float wt = uBand.x - 26. + (fbm(vec2(s.x * .06, 1.)) - .5) * 7. + lift, wb = uBand.y + 26. + (fbm(vec2(s.x * .06, 7.)) - .5) * 7. + lift;
  if (s.y > wt && s.y < wb && uExit < .01) discard;
  float edge = min(min(abs(s.y - wt), abs(s.y - wb)), mix(s.x - le, 99., rz * uNight));
  float fib = smoothstep(.45, .75, vnoise(vec2(s.x * .9, s.y * .3)));
  vec2 rs = mat2(.7071, -.7071, .7071, .7071) * s / 3.2;
  vec2 cell = fract(rs) - .5;
  float inkTone = .9 + .06 * (vnoise(s * .01) - .5);
  float dotR = sqrt(inkTone) * .62;
  float screen = 1. - smoothstep(dotR - .08, dotR + .08, length(cell));
  vec3 col = mix(uPaperC, mix(uGreen2, uGreen, vnoise(s * .004)), max(screen, .82));
  float tm = texture(uTitle, q - vec2(uTitleOff / R.z, 0.), 2.).r * uTitleA;
  if (uNight > .5) {
    // world VI: the night the model works in, the ground the sky will open from; faint stars, no print screen
    col = mix(uGreen2, uGreen, .5 + .5 * vnoise(s * .003)) * (.92 + .1 * vnoise(s * .02));
    vec2 cs = floor(s / 26.), cf = fract(s / 26.) - .5;
    float h = hash12(cs + 3.1);
    vec2 off = vec2(hash12(cs + 7.), hash12(cs + 11.)) - .5;
    float sr = .06 + .1 * hash12(cs + 5.);
    float star = h > .9 ? 1. - smoothstep(sr * .4, sr, length(cf - off * .6)) : 0.;
    // no stars on the title block (masked whether or not it is shown yet, with a margin) or under the top bar
    float tmM = texture(uTitle, q - vec2(uTitleOff / R.z, 0.), 4.5).r;
    star *= (1. - smoothstep(.0, .02, tmM)) * smoothstep(84., 104., s.y);
    // and none in the title block's box (its copy too), with a margin
    vec2 tb = step(uTBox.xy, s) * step(s, uTBox.zw); star *= 1. - tb.x * tb.y;
    // nor in the sound control's box, nor in the timeline's band at the foot (as the 2D tier: stars stop 110 px up;
    // design gate of d00e45a: dots touched '1791', '1849' and 'Turn the sound on')
    vec2 sb = step(uSBox.xy, s) * step(s, uSBox.zw); star *= (1. - sb.x * sb.y) * (1. - smoothstep(uRes.y - 124., uRes.y - 110., s.y));
    col = mix(col, uPaperC, star * (.35 + .65 * hash12(cs + 9.)));
  }
  float t = texture(uTitle, q - vec2(uTitleOff / R.z, 0.)).r * uTitleA;
  vec2 rc = s - vec2(uRound.x, uRound.y + lift);
  float rr = length(rc);
  float inR = 1. - smoothstep(uRound.z - .8, uRound.z + .8, rr);
  float ring = 1. - smoothstep(.6, 2.2, abs(rr - uRound.z - 7.));
  vec2 du = rc / (uRound.z * 2.) + .5;
  float tone = texture(uDens, du).r;
  vec2 hs = mat2(.7071, -.7071, .7071, .7071) * rc / 7.5;
  vec2 hc = fract(hs) - .5;
  float rad = .5 * sqrt(tone) * 1.08 * (1. + uBreath * .3 * (hash12(floor(hs)) - .5));
  float dotm = 1. - smoothstep(rad - .06, rad + .06, length(hc * vec2(1., 1.04)));
  vec3 roundC = mix(uPaperC, uGreen, dotm * step(.03, tone));
  col = mix(col, roundC, inR);
  col = mix(col, uPaperC, max(t, ring * uTitleA));
  vec4 P = texture(uPaper, s / 1024.);
  col *= .97 + .05 * P.a;
  float sweep = dot(s, normalize(vec2(1., .32))) - (mod(uTime * 70., uRes.x * 2.4) - uRes.x * .5);
  col += vec3(1., .95, .84) * .045 * exp(-sweep * sweep / (2. * 170. * 170.));
  // the torn edge: paper fibres show white at the tear, then a soft shadow of the green's thickness
  col = mix(col, uPaperC * 1.02, (1. - smoothstep(.6, 2.6 + fib * 1.5, edge)));
  col *= 1. - .18 * (1. - smoothstep(2., 7., edge)) * smoothstep(.6, 2., edge);
  fragColor = vec4(col, uRise);
}`;

// the 1909 double bar: one thin and one thick rule in the model's vermilion, the full height of the screen
export const barFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vUv;
uniform vec2 uRes; uniform float uX, uBot, uTop; uniform vec3 uC;
void main(){
  float x = vUv.x * uRes.x - uX;
  float yy = (1. - vUv.y) * uRes.y;
  if (yy > uBot || yy < uTop) discard;   // between the top bar and the timeline
  float a = max(step(-1., x) * step(x, 1.), step(6., x) * step(x, 13.));
  if (a < .5) discard;
  fragColor = vec4(uC, 1.);
}`;

// the playhead's core: a 2 px line of the era's lightest paper, only across the strip
export const playheadFrag = /* glsl */`
precision highp float;
out highp vec4 fragColor;
varying vec2 vUv;
uniform vec2 uRes, uBand; uniform float uScreenX, uLight, uV, uPH;
void main(){
  vec2 s = vec2(vUv.x, 1. - vUv.y) * uRes;
  float dx = abs(s.x - uScreenX);
  if (uPH < .003) discard;
  float core = 1. - smoothstep(.7, 1.3, dx);
  float v = smoothstep(uBand.x - 40., uBand.x, s.y) * (1. - smoothstep(uBand.y, uBand.y + 40., s.y));
  float a = core * v * (.85 + .15 * uLight) * (1. - uV) * uPH;
  if (a < .003) discard;
  fragColor = vec4(vec3(1., .995, .975), a);
}`;
