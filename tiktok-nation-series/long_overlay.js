// usage: node long_overlay.js out.png "<big line>" "<second line>"  -> transparent 1920x1080 hook overlay for long-form videos
const { chromium } = require('playwright'); const path = require('path');
const font = 'data:font/woff2;base64,' + require('fs').readFileSync(path.join(__dirname, 'node_modules/@fontsource/nunito/files/nunito-latin-900-normal.woff2')).toString('base64');
const [out, h1, h2] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<style>@font-face{font-family:N;font-weight:900;src:url(${font}) format('woff2')}html,body{margin:0;background:transparent;font-family:N;text-align:center;color:#fff}
  .w{position:absolute;left:60px;right:60px;top:90px}.t{font-weight:900;-webkit-text-stroke:12px #16181c;paint-order:stroke fill;text-shadow:0 10px 0 rgba(0,0,0,.45)}
  .a{font-size:118px;line-height:130px;color:#ffcf2e;white-space:nowrap}.b{font-size:76px;line-height:90px;margin-top:10px}</style>
  <div class="w"><div class="t a">${h1}</div><div class="t b">${h2}</div></div>`);
  await p.evaluate(() => document.fonts.ready); await p.evaluate(() => { const e = document.querySelector('.a'); let f = 118; while (e.scrollWidth > e.clientWidth && f > 60) { f -= 4; e.style.fontSize = f + 'px'; } });
  await p.screenshot({ path: out, omitBackground: true }); await b.close();
})();
