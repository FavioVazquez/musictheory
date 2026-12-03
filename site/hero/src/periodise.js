// The period layer of an engraving, derived from the same Verovio SVG as the modern one, so the two line up note
// for note (design lane's recipes, design/eras/world-1-r2.mjs and world-2-r2.mjs). Ahead of the playhead the strip
// is the era's own notation; in the band of light it reads as modern engraving.
export function periodise(svg, era) {
  if (era === 1) {
    // part-books: lozenge noteheads, staff lines set from type pieces whose joins show as faint gaps
    return svg
      .replace(/(<g id="E0A4-[^"]+">\s*<path transform="scale\(1,-1\)" d=")[^"]+"/, '$1M0 0L157 150L314 0L157 -150Z"')
      .replace(/(<g id="E0A3-[^"]+">\s*<path transform="scale\(1,-1\)" d=")[^"]+"/, '$1M0 0L165 156L330 0L165 -156ZM70 0L165 96L260 0L165 -96Z" fill-rule="evenodd"')
      .replace(/(<g id="E0A2-[^"]+">\s*<path transform="scale\(1,-1\)" d=")[^"]+"/, '$1M0 0L200 170L400 0L200 -170ZM80 0L200 108L320 0L200 -108Z" fill-rule="evenodd"')
      .replace(/(<svg[^>]*>)/, '$1<style>g.staff > path { stroke-dasharray: 31 1.2; }</style>');
  }
  if (era === 2) {
    // the copper plate before inking: bare burin cuts, outlines with no fill
    return svg.replace(/(<svg[^>]*>)/, '$1<style>use, polygon, rect, ellipse { fill: none; stroke: #000; stroke-width: 26px; } g.staff > path { opacity: 1; }</style>');
  }
  return null;
}
