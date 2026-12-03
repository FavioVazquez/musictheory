const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({ executablePath: '~/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome', userDataDir: (process.env.TMPDIR + '/mock-listen/prof'), args: ['--no-sandbox', '--allow-file-access-from-files', '--disable-crash-reporter'] });
  const p = await b.newPage();
  await p.setViewport({ width: 390, height: 844, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  await p.goto('file://' + process.argv[2], { waitUntil: 'networkidle0' });
  await p.evaluateHandle('document.fonts.ready');
  await p.screenshot({ path: process.argv[3], fullPage: true });
  await b.close();
})();
