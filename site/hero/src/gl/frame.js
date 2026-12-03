// The frame each world draws round a system: renderer.js turns it into the plate rectangle the paper shader draws
// from, and main.js places the caption above the frame's highest drawn line (owner, 2026-11-25: a caption sat on the
// top rule). One source, so the type cannot drift onto the line when either side changes.
//   II   a copper plate: tone inside, a 5 px bevel, the plate mark pressed just outside the edge (to about 6 px)
//   III  a ruled page: one hairline 18 px outside the rectangle (about 1 px wide)
//   IV   tint stones: the Prussian key-line 16 px outside, 2.2 px wide, wandering 1.2 px and out of register by up to
//        1.3 px; the buff stone (a fill, not a line) reaches 30 px
export const platePad = (era) => (era === 2 ? 22 : era === 3 ? 30 : 26);
// the rectangle's top edge, for a system whose top staff line is at staffTop
export const plateTop = (era, staffTop) => staffTop - (era === 3 ? 30 : 34) - platePad(era) * 0.4;
// the highest pixel the frame draws above the rectangle
const LINE_ABOVE = { 2: 6, 3: 19, 4: 16 + 2.2 + 1.2 + 1.3 };
export const frameTop = (era, staffTop) => plateTop(era, staffTop) - (LINE_ABOVE[era] || 0);
