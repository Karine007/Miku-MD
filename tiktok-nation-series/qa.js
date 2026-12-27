// usage: PAGE=x.html node qa.js [step=0.25] [t0] [t1]  -> lists framing problems for every character, grouped into time ranges
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const server = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' }[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
(async () => {
  const port = Number(process.env.PORT || 8770); await new Promise(r => server.listen(port, r));
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: Number(process.env.VW || 1080), height: Number(process.env.VH || 1920) } });
  page.on('pageerror', e => console.error('PAGEERR', e.stack));
  await page.goto(`http://localhost:${port}/${process.env.PAGE}`);
  await page.waitForFunction('window.READY === true', null, { timeout: 120000 });
  await page.evaluate('window.__NORENDER=true');if(process.env.QADBG)await page.evaluate('window.QADBG=1');
  const step = Number(process.argv[2] || .25), dur = await page.evaluate('window.DUR');
  const t0 = Number(process.argv[3] || 0), t1 = Number(process.argv[4] || dur);
  const runs = {};
  for (let t = t0; t < t1; t += step) {
    const r = await page.evaluate(t => { window.setTime(t); return window.QA(); }, t);
    for (const line of r) { const k = line.replace(/\(\d+px\)/, ''); (runs[k] = runs[k] || []).push(+t.toFixed(2)); }
  }
  let n = 0;
  for (const [k, ts] of Object.entries(runs)) { const rs = []; let a = ts[0], b = ts[0]; for (const t of ts.slice(1)) { if (t - b > step * 1.5) { rs.push([a, b]); a = t; } b = t; } rs.push([a, b]);
    console.log(rs.map(([a, b]) => `${a}-${b}s`).join(', '), '|', k); n++; }
  console.log(n ? `${n} problem types` : 'QA CLEAN: every character fully visible');
  await browser.close(); server.close();
})();
