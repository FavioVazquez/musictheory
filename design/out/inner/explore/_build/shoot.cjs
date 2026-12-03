const puppeteer = require('puppeteer-core');
const [,, url, out, w='1440', h='900', dpr='1', full='0'] = process.argv;
(async () => {
const b = await puppeteer.launch({ executablePath: '~/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome', headless: true, userDataDir: (process.env.TMPDIR + '/mock-explore/udd'), args: ['--no-sandbox', '--no-zygote', '--disable-crash-reporter', '--allow-file-access-from-files', '--font-render-hinting=none'] });
const p = await b.newPage();
await p.setViewport({ width: +w, height: +h, deviceScaleFactor: +dpr, isMobile: +w < 600, hasTouch: +w < 600 });
p.on('console', m => console.log('console:', m.text()));
p.on('requestfailed', r => console.log('FAILED', r.url()));
await p.goto(url, { waitUntil: 'networkidle0' });
await p.evaluate(() => document.fonts.ready);
await new Promise(r => setTimeout(r, 400));
if (process.env.EVAL) console.log(await p.evaluate(process.env.EVAL));
await p.screenshot({ path: out, fullPage: full === '1' });
await b.close();
})();
