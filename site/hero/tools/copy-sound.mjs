// Re-copies the studio's page-wide sound module (MTSound) into src/vendor/mt-sound.js, unchanged, from a commit of the
// studio's repository (git show <ref>:studio/src/studio/web/sound.js: a commit, never the studio's working tree, which
// may hold uncommitted work), with its source sha.
//   node tools/copy-sound.mjs <repo root> [<ref>, default HEAD]
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
const root = process.argv[2]; const ref = process.argv[3] || 'HEAD'; const rel = 'studio/src/studio/web/sound.js';
const sha = execFileSync('git', ['-C', root, 'rev-parse', '--short', ref]).toString().trim();
const body = execFileSync('git', ['-C', root, 'show', `${sha}:${rel}`]).toString();
const out = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'src/vendor/mt-sound.js');
fs.writeFileSync(out, `/* Copied unchanged from the studio lane's ${rel} at ${sha} (MTSound, the site's one sound bus and control; design spec 3.4 section 11). Do not edit here: re-copy with tools/copy-sound.mjs. */\n` + body);
console.log('mt-sound.js from', sha);
