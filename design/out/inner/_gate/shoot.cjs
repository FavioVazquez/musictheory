const puppeteer = require('puppeteer-core'); const fs = require('fs');
const D = process.argv[2], css = fs.readFileSync(D + '/critique/gate-mask.css', 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--allow-file-access-from-files'] });
  for (const [n, f] of [['listen-index', 'listen-index/index.html'], ['listen-chapter', 'listen-chapter/index.html'], ['explore', 'explore/index.html'], ['experiment', 'experiment/index.html']]) {
    const p = await b.newPage(); await p.setViewport({ width: 1440, height: 900 });
    await p.goto('file://' + D + '/out/inner/' + f, { waitUntil: 'networkidle0' }); await p.evaluate(() => document.fonts.ready);
    await p.addStyleTag({ content: css }); await new Promise(r => setTimeout(r, 600));
    await p.screenshot({ path: `${D}/out/inner/_gate/${n}.png` }); await p.close();
  }
  await b.close();
})();
