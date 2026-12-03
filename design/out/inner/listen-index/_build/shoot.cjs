const puppeteer = require('puppeteer-core');
const D = '<repo>/design/out/inner/';
(async () => {
  const b = await puppeteer.launch({ executablePath: '~/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome', userDataDir: (process.env.TMPDIR + '/mock-listen/prof'), args: ['--no-sandbox', '--allow-file-access-from-files', '--disable-crash-reporter', '--force-color-profile=srgb'] });
  const pages = process.argv.slice(2).length ? process.argv.slice(2) : ['listen-index', 'listen-chapter'];
  for (const name of pages) {
    const url = 'file://' + D + name + '/index.html';
    for (const [vw, vh, mob, file, full, dpr] of [[1440, 900, false, 'shot-1440.png', false, 2], [390, 844, true, 'shot-390.png', false, 2], [1440, 900, false, 'full-1440.png', true, 1]]) {
      const p = await b.newPage();
      p.on('pageerror', (e) => console.log('pageerror', e.message));
      p.on('requestfailed', (r) => console.log('failed', r.url()));
      await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: 'light' }]);
      await p.setViewport({ width: vw, height: vh, deviceScaleFactor: dpr, isMobile: mob, hasTouch: mob });
      await p.goto(url, { waitUntil: 'networkidle0' });
      await p.evaluateHandle('document.fonts.ready');
      await new Promise((r) => setTimeout(r, 300));
      const ov = await p.evaluate(() => { const w = document.documentElement.clientWidth; return [document.documentElement.scrollWidth, w, document.documentElement.scrollHeight]; });
      console.log(name, file, 'scrollW/clientW/H', ov.join('/'));
      await p.screenshot({ path: D + name + '/' + file, fullPage: full });
      await p.close();
    }
  }
  await b.close();
})();
