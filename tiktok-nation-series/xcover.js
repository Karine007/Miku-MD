// usage: node xcover.js <page.html> <t> <out.png> <title1> <title2> <sub> <pill>
// renders a clean frame of the 3D scene (no captions/UI) and stamps the explainer cover text on it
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
  const [page_, t, out, t1, t2, sub, pill] = process.argv.slice(2);
  await new Promise(r => server.listen(8899, r));
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto(`http://localhost:8899/${page_}`);
  await page.waitForFunction('window.READY === true', null, { timeout: 120000 });
  if (process.env.PITCH) await page.evaluate(v => { window.__PITCH = v; }, Number(process.env.PITCH));
  await page.evaluate(t => window.setTime(t), Number(t));
  await page.evaluate(([t1, t2, sub, pill]) => {
    document.getElementById('ui').style.display = 'none';
    const d = document.createElement('div');
    d.innerHTML = `<style>
      #cv{position:absolute;inset:0;font-family:Nunito,sans-serif;text-align:center;color:#fff}
      #cv .tag{display:inline-block;margin-top:250px;background:#ffcf2e;color:#16181c;font-weight:900;font-size:92px;letter-spacing:4px;padding:10px 52px;border-radius:30px;border:8px solid #16181c;transform:rotate(-3deg);box-shadow:0 10px 0 rgba(0,0,0,.35)}
      #cv .t{font-weight:900;font-size:108px;line-height:112px;margin-top:40px;-webkit-text-stroke:8px #16181c;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.4)}
      #cv .y{color:#ffcf2e}
      #cv .s{position:absolute;left:0;right:0;top:860px;font-weight:900;font-size:96px;line-height:104px;-webkit-text-stroke:8px #16181c;paint-order:stroke fill;text-shadow:0 8px 0 rgba(0,0,0,.4)}
      #cv .p{position:absolute;left:50%;transform:translateX(-50%);top:1500px;background:#fff;color:#16181c;font-weight:900;font-size:64px;padding:14px 48px;border-radius:60px;border:8px solid #16181c;white-space:nowrap}
    </style><div id="cv"><div class="tag">EXPLAINED</div><div class="t">${t1}<br><span class="y">${t2}</span></div><div class="s">${sub}</div><div class="p">${pill}</div></div>`;
    document.body.appendChild(d);
  }, [t1, t2, sub, pill]);
  await page.waitForTimeout(300);
  await page.screenshot({ path: out });
  await browser.close(); server.close();
})();
