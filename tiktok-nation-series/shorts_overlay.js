// usage: node shorts_overlay.js <hook.png> <end.png> "<hook line 1>" "<hook line 2>" "<next title>"
// Renders two transparent 1080x1920 overlays in the explainer style:
//   hook.png - big question shown from frame 0 to ~2.4 s (stops viewers swiping away)
//   end.png  - "NEXT" teaser shown over the last ~2.2 s (gives viewers a reason to come back)
const { chromium } = require('playwright');
const path = require('path');
const [hookOut, endOut, h1, h2, next] = process.argv.slice(2);
const font = 'data:font/woff2;base64,' + require('fs').readFileSync(path.join(__dirname, 'node_modules/@fontsource/nunito/files/nunito-latin-900-normal.woff2')).toString('base64');
const css = `@font-face{font-family:N;font-weight:900;src:url(${font}) format('woff2')}
 html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:N,sans-serif;text-align:center;color:#fff}
 .t{font-weight:900;-webkit-text-stroke:10px #16181c;paint-order:stroke fill;text-shadow:0 10px 0 rgba(0,0,0,.45)}
 .hook{position:absolute;left:40px;right:40px;top:230px}
 .h1{font-size:112px;line-height:124px;color:#ffcf2e;white-space:nowrap}.h2{font-size:84px;line-height:96px;margin-top:14px}
 .end{position:absolute;left:70px;right:70px;top:250px;background:rgba(22,24,28,.88);border:8px solid #ffcf2e;border-radius:44px;padding:30px 34px 36px}
 .nx{display:inline-block;background:#ffcf2e;color:#16181c;font-size:56px;padding:4px 34px;border-radius:24px;letter-spacing:3px}
 .nt{font-size:70px;line-height:80px;margin-top:20px}.fw{font-size:44px;margin-top:18px;color:#ffcf2e}`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(`<style>${css}</style><div class="hook"><div class="t h1">${h1}</div><div class="t h2">${h2}</div></div>`);
  await p.evaluate(() => document.fonts.ready); await p.evaluate(() => { const e = document.querySelector('.h1'); let f = 112; while (e.scrollWidth > e.clientWidth && f > 60) { f -= 4; e.style.fontSize = f + 'px'; } }); await p.waitForTimeout(300); await p.screenshot({ path: hookOut, omitBackground: true });
  await p.setContent(`<style>${css}</style><div class="end"><div class="nx">NEXT ▶</div><div class="t nt">${next}</div><div class="fw">follow so you don't miss it</div></div>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300); await p.screenshot({ path: endOut, omitBackground: true });
  await b.close();
})();
