const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({ executablePath: '~/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome', userDataDir: (process.env.TMPDIR + '/mock-listen/prof'), args: ['--no-sandbox', '--allow-file-access-from-files', '--disable-crash-reporter'] });
  const p = await b.newPage(); await p.setViewport({ width: 1440, height: 900 });
  await p.goto('file://' + process.argv[2], { waitUntil: 'networkidle0' }); await p.evaluateHandle('document.fonts.ready');
  console.log(await p.evaluate(() => [...document.querySelectorAll('.cap')].map(c => [...c.children].map(e => e.className + ':' + Math.round(e.getBoundingClientRect().top) + '+' + Math.round(e.scrollHeight)).join('  ')).join('\n')));
  await b.close();
})();
