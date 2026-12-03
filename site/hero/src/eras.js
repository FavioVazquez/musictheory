// The six era worlds of the art-direction bible (design lane, design/ART-DIRECTION.md and tokens.css at 8c440bd).
// Values are the bible's OKLCH tokens, converted here to sRGB for the shaders. `tech` picks the one printing
// technique a world may use (bible section 5, rule 4).
export function oklch(L, C, h) {
  const a = C * Math.cos((h * Math.PI) / 180), b = C * Math.sin((h * Math.PI) / 180);
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  const lin = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s];
  return lin.map((v) => { const x = Math.max(0, Math.min(1, v)); return x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055; });
}
export const css = (rgb) => `rgb(${rgb.map((v) => Math.round(v * 255)).join(' ')})`;

// tech: 1 letterpress on laid paper, 2 intaglio with plate tone, 3 clean engraving on wove, 4 lithograph, 5 halftone
// cover and the roll, 6 the model's own
export const ERAS = {
  1: { name: 'Part-books', span: [1590, 1650], paper: oklch(0.91, 0.03, 82), paper2: oklch(0.84, 0.03, 80), ink: oklch(0.19, 0.015, 60), accent: oklch(0.48, 0.15, 25), grain: 0.05, tech: 1, room: { sec: 4.4, wet: 0.4, tone: 0.45 } },
  2: { name: 'The copper plate', span: [1650, 1750], paper: oklch(0.93, 0.02, 85), paper2: oklch(0.86, 0.025, 75), ink: oklch(0.22, 0.02, 50), accent: oklch(0.22, 0.02, 50), grain: 0.04, tech: 2, room: { sec: 3.0, wet: 0.34, tone: 0.55 } },
  3: { name: 'The neoclassical plate', span: [1750, 1820], paper: oklch(0.96, 0.008, 90), paper2: oklch(0.92, 0.01, 90), ink: oklch(0.17, 0.01, 260), accent: oklch(0.17, 0.01, 260), grain: 0.02, tech: 3, room: { sec: 1.7, wet: 0.24, tone: 0.75 } },
  4: { name: 'The lithographed cover', span: [1820, 1880], paper: oklch(0.9, 0.035, 80), paper2: oklch(0.84, 0.05, 75), ink: oklch(0.2, 0.02, 50), accent: oklch(0.45, 0.07, 245), grain: 0.06, tech: 4, room: { sec: 2.0, wet: 0.26, tone: 0.7 } },
  5: { name: 'The ragtime cover and the roll', span: [1880, 1909], paper: oklch(0.91, 0.015, 72), paper2: oklch(0.86, 0.04, 85), ink: oklch(0.2, 0.02, 160), accent: oklch(0.36, 0.085, 157), accent2: oklch(0.3, 0.07, 158), roll: oklch(0.86, 0.04, 85), slot: oklch(0.3, 0.02, 70), grain: 0.04, tech: 5, room: { sec: 0.9, wet: 0.16, tone: 0.85 } },
  6: { name: 'After 1909', span: [1910, 1910], paper: oklch(0.91, 0.015, 72), paper2: oklch(0.86, 0.04, 85), ink: oklch(0.56, 0.19, 33), accent: oklch(0.56, 0.19, 33), roll: oklch(0.86, 0.04, 85), slot: oklch(0.56, 0.19, 33), grain: 0.04, tech: 6, room: { sec: 1.4, wet: 0.22, tone: 0.8 } },
};
export const AFTER = oklch(0.56, 0.19, 33);
export const eraOf = (P) => ERAS[P.era] || ERAS[1];
// kept for the audio rooms
export const eraAt = (yearOrEra) => (yearOrEra > 6 ? ERAS[yearOrEra < 1650 ? 1 : yearOrEra < 1750 ? 2 : yearOrEra < 1820 ? 3 : yearOrEra < 1880 ? 4 : yearOrEra <= 1909 ? 5 : 6] : ERAS[yearOrEra]);

// filled heads' darker rim at phone width, both tiers (owner, 2026-11-27, "the filled rims darker is better I think"):
// the ring's share for filled heads below PHONE_W (main.js's mobile(): W < 760)
export const FILL_K = 0.3, PHONE_W = 760;
