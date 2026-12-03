const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({ executablePath: '~/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome', userDataDir: (process.env.TMPDIR + '/mock-listen/prof'), args: ['--no-sandbox', '--allow-file-access-from-files', '--disable-crash-reporter'] });
  for (const w of [1280, 1440, 1920, 2560]) {
    const p = await b.newPage(); await p.setViewport({ width: w, height: 800 });
    await p.goto('file://' + process.argv[2], { waitUntil: 'networkidle0' }); await p.evaluateHandle('document.fonts.ready');
    console.log(w, JSON.stringify(await p.evaluate(() => [...document.querySelectorAll('.lean, .cap')].map(e => { const r = e.getBoundingClientRect(); const rg = document.createRange(); rg.selectNodeContents(e); const t = rg.getBoundingClientRect(); return [e.className, Math.round(r.left), Math.round(r.right), Math.round(t.right), Math.round(t.height), Math.round(r.height)]; }))));
    await p.close();
  }
  await b.close();
})();
