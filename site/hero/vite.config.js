import { defineConfig } from 'vite';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';

const root = path.dirname(new URL(import.meta.url).pathname);

// dist/build-manifest.json (release lane, 2026-11-26: every site part comes from a git_clean build with a recorded
// commit, as the studio's public-build.json). git is the commit of site/hero's own repository, never a parent folder's
// (an archive extracted under .work/ sits inside this repository's worktree); git_clean is true when none of the build's
// inputs differ from that commit. An archive build (tools/build-public.sh) is clean by construction: the script
// extracts `git archive <sha>` into an empty folder and leaves .archive-sha there; anything else reads "unknown", false.
const INPUTS = ['index.html', 'es', 'vite.config.js', 'package.json', 'package-lock.json', 'src', 'public', 'tools/inline-css.mjs', 'tools/i18n-html.mjs'];
const git = (...a) => execFileSync('git', a, { cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
function provenance() {
  let own = false;
  try { own = path.resolve(git('rev-parse', '--show-toplevel'), 'site', 'hero') === path.resolve(root) && git('ls-files', '--', 'vite.config.js') === 'vite.config.js'; } catch { own = false; }
  if (own) {
    try {
      const dirty = git('status', '--porcelain', '--untracked-files=all', '--', ...INPUTS);
      return { git: git('rev-parse', 'HEAD'), git_clean: dirty === '', source: 'working tree' };
    } catch { return { git: 'unknown', git_clean: false, source: 'unknown' }; }
  }
  // not its own repository: only an archive the public build script extracted (its marker) has a commit
  const marker = path.join(root, '.archive-sha');
  const sha = fs.existsSync(marker) ? fs.readFileSync(marker, 'utf8').trim() : '';
  return /^[0-9a-f]{40}$/.test(sha) ? { git: sha, git_clean: true, source: 'git archive' } : { git: 'unknown', git_clean: false, source: 'unknown' };
}
// public/'s git-ignored inputs (the line's data, audio, fonts, materials) are not in the commit: their hash pins them
function inputsHash() {
  const h = crypto.createHash('sha256'), dir = path.join(root, 'public');
  const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1)).forEach((e) => {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p); else if (e.isFile()) { h.update(path.relative(dir, p) + '\0'); h.update(fs.readFileSync(p)); h.update('\0'); }
  });
  if (fs.existsSync(dir)) walk(dir);
  return h.digest('hex');
}
const manifest = () => ({
  name: 'build-manifest',
  apply: 'build',
  writeBundle(opts) {
    const out = { ...provenance(), built_at: new Date().toISOString(), node: process.version, public_inputs_sha256: inputsHash(), clean_scope: INPUTS };
    fs.writeFileSync(path.join(opts.dir, 'build-manifest.json'), JSON.stringify(out, null, 1) + '\n');
  },
});

// Relative base: the built page works from any folder (the studio mounts it at the site root).
export default defineConfig({
  base: './',
  plugins: [manifest()],
  // two pages, one script: English at the root, Spanish one folder down (tools/i18n-html.mjs writes both from src/page.html)
  build: { outDir: 'dist', target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 800, modulePreload: { polyfill: false },
    rollupOptions: { input: { main: path.join(root, 'index.html'), es: path.join(root, 'es/index.html') } } },
  server: { host: '127.0.0.1', port: 8941 },
});
