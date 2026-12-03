const puppeteer = require('puppeteer-core');
(async()=>{
const b = await puppeteer.launch({executablePath:'~/ms-playwright-browsers/chromium-1234/chrome-linux64/chrome', userDataDir:(process.env.TMPDIR + '/mock-listen/prof'), args:['--no-sandbox','--allow-file-access-from-files','--disable-crash-reporter','--no-zygote']});
const p = await b.newPage(); await p.goto('file://'+process.argv[2]); await p.evaluateHandle('document.fonts.ready');
console.log(await p.evaluate(()=>[...document.querySelectorAll('span')].map(s=>s.id+' '+s.getBoundingClientRect().width.toFixed(0)+' '+document.fonts.check('100px '+getComputedStyle(s).fontFamily)).join('\n')));
await b.close();})();
