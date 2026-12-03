(() => {
  const boxes = [];
  document.querySelectorAll('p.lean').forEach((e, i) => boxes.push(['note:' + e.querySelector('b').textContent.slice(0, 18), e.getBoundingClientRect()]));
  for (const [n, s] of [['drawer', '.drawer'], ['legend', '.lowleft .key'], ['ring', '.decade.dock'], ['title', '.atlas-head'], ['search', '.search-row']]) { const e = document.querySelector(s); if (e && e.offsetParent !== null) boxes.push([n, e.getBoundingClientRect()]); }
  const gap = (a, b) => { const dx = Math.max(0, Math.max(a.left, b.left) - Math.min(a.right, b.right)); const dy = Math.max(0, Math.max(a.top, b.top) - Math.min(a.bottom, b.bottom)); return Math.hypot(dx, dy); };
  const out = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) { if (!boxes[i][0].startsWith('note') && !boxes[j][0].startsWith('note')) continue; const g = gap(boxes[i][1], boxes[j][1]); if (g < 40) out.push(boxes[i][0] + ' | ' + boxes[j][0] + ' : ' + g.toFixed(1)); }
  return 'notes=' + document.querySelectorAll('p.lean').length + '\n' + (out.join('\n') || 'all gaps >= 40');
})()
