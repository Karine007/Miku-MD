# Builds fcx.html: Herberg FC special 'The Discovery', from the Day 1 stadium-island scene (fc1_v1_standalone.html)
# + the Day 2 and Day 3 assets (fc2_day2.js, fc3_day3.js) + fc4_day4.js + fcx_world.js + fcx_timeline.js
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
rd = lambda f: open(os.path.join(HERE, f), encoding='utf8').read()
s = rd('fc1_v1_standalone.html')
def rep(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b, 1)
rep('DIRT.forEach(([x,z,r])=>disc(r,M.dirt,x,z,.21));', 'const DIRTM=DIRT.map(([x,z,r])=>disc(r,M.dirt,x,z,.21));')
rep('HOLES.forEach(([x,z,r])=>disc(r,M.hole,x,z,.23));', 'const HOLEM=HOLES.map(([x,z,r])=>disc(r,M.hole,x,z,.23));')
rep("{const s=sign2('NO NET :(','#ffffff','#d63a3a',8,1.8);s.position.set(-PL/2-1,1.4,-9);s.rotation.y=Math.PI/2;scene.add(s);scene.add(box(.3,1.6,.3,M.wood,-PL/2-1.1,.8,-11.6));scene.add(box(.3,1.6,.3,M.wood,-PL/2-1.1,.8,-6.4));}",
    "const NONET=[];{const s=sign2('NO NET :(','#ffffff','#d63a3a',8,1.8);s.position.set(-PL/2-1,1.4,-9);s.rotation.y=Math.PI/2;NONET.push(s,box(.3,1.6,.3,M.wood,-PL/2-1.1,.8,-11.6),box(.3,1.6,.3,M.wood,-PL/2-1.1,.8,-6.4));NONET.forEach(o=>scene.add(o));}")
a = s.index('// ---------- timeline'); b = s.index('</script>', a)
s = s[:a] + rd('fc2_day2.js') + '\n' + rd('fc3_day3.js') + '\n' + rd('fc4_day4.js') + '\n' + rd('fcx_world.js') + '\n' + rd('fcx_timeline.js') + '\n' + s[b:]
s = re.sub(r'<script>window\.FC_TR=\[[^\]]*\];</script>\n', '', s)
rep('<div class="box day"><div class="lbl">DAY</div><div class="num">1</div></div>', '<div class="box day"><div class="lbl">SPECIAL</div><div class="num" style="font-size:40px">✈️</div></div>')
CSS = '''.cm{width:880px;margin-left:-440px;background:#fff;border:6px solid #1d232b;border-radius:26px;box-shadow:0 8px 0 rgba(0,0,0,.28);color:#1d232b;display:flex;gap:20px;padding:22px 26px;box-sizing:border-box;align-items:flex-start}
.cm .av{width:84px;height:84px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;font-size:48px;font-family:'Noto Color Emoji'}
.cm .nm{font-family:Nunito;font-weight:900;font-size:26px;color:#777}
.cm .q{font-family:Nunito;font-weight:900;font-size:42px;line-height:50px;margin-top:4px}
#cmt{top:620px}#cmt2{top:930px}
#stamp{top:770px;width:860px;margin-left:-430px;text-align:center;font-family:Lilita;font-size:120px;line-height:150px;color:#e8334f;border:12px solid #e8334f;border-radius:30px;background:rgba(255,255,255,.92)}
#stamp small{display:block;font-family:Nunito;font-weight:900;font-size:40px;line-height:50px;color:#1d232b;padding-bottom:16px}
#fund{top:640px;width:760px;margin-left:-380px}#fund .v{font-size:104px}
#rule{top:620px;width:920px;margin-left:-460px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);color:#1d232b;overflow:hidden}
#rule .h{background:#1f8a4c;color:#fff;font-family:Nunito;font-weight:900;font-size:42px;letter-spacing:2px;text-align:center;padding:12px 0}
#rule .r{display:flex;align-items:center;gap:24px;padding:14px 40px;font-family:Lilita;font-size:72px;line-height:90px;border-top:4px solid #eee;opacity:0}
#rule .r .e{font-family:'Noto Color Emoji';font-size:66px;width:90px;text-align:center}#rule .r .x{flex:1}#rule .r .c{color:#1f8a4c}
#score{top:1330px;width:920px;margin-left:-460px;border:6px solid #1d232b;border-radius:24px;box-shadow:0 8px 0 rgba(0,0,0,.3);display:flex;overflow:hidden;background:#1d232b}
#score .t{flex:1;display:flex;align-items:center;justify-content:center;font-family:Nunito;font-weight:900;font-size:40px;color:#fff}
#score .t.h{background:#1f8a4c}#score .t.k{background:#c8102e}
#score .sc{width:240px;text-align:center;font-family:Lilita;font-size:84px;line-height:108px;color:#fff}
#rule .r.tot{background:#fff6d6}#rule .r.tot .c{color:#e8a31a}
#price{top:640px;width:700px;margin-left:-350px;background:#1d232b;color:#fff;border:6px solid #1d232b;border-radius:26px;font-family:Lilita;font-size:72px;text-align:center;padding:10px 0;box-shadow:0 8px 0 rgba(0,0,0,.28)}
#chip{top:1330px;width:820px;margin-left:-410px;background:#fff;border:6px solid #1d232b;border-radius:26px;box-shadow:0 8px 0 rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;gap:22px;padding:10px 0;color:#1d232b}
#chip .l{font-family:Nunito;font-weight:900;font-size:30px;letter-spacing:2px;color:#777}#chip #chipv{font-family:Lilita;font-size:76px;color:#1f8a4c}#chip .d{font-family:Lilita;font-size:60px;color:#e8334f}
#scale{top:600px;width:820px;margin-left:-410px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);color:#1d232b;text-align:center;padding:16px 0 20px}
#scale .h{font-family:Nunito;font-weight:900;font-size:30px;letter-spacing:3px;color:#777}#scale .row{display:flex;align-items:flex-end;justify-content:center;gap:60px;margin-top:10px}
#scale .col{display:flex;flex-direction:column;align-items:center;gap:8px}#scale .dot{border:5px solid #1d232b;border-radius:50%}#scale .us{width:26px;height:26px;background:#5ea544}#scale .them{width:250px;height:250px;background:radial-gradient(circle at 50% 45%,#9cc7e6,#5f8fb8)}
#scale .n{font-family:Lilita;font-size:52px}#scale .x{font-family:Lilita;font-size:70px;color:#e8334f;margin-top:6px}
#vs{top:600px;width:960px;margin-left:-480px;display:flex;gap:20px}#vs .c{flex:1;background:#fff;border:6px solid #1d232b;border-radius:28px;box-shadow:0 10px 0 rgba(0,0,0,.28);overflow:hidden;color:#1d232b}
#vs .h{font-family:Lilita;font-size:60px;text-align:center;padding:8px 0;color:#fff}#vs .them .h{background:#2f7fc0}#vs .us .h{background:#a0663a}
#vs .i{font-family:Nunito;font-weight:900;font-size:34px;padding:12px 18px;border-top:4px solid #eee}
#fix{top:620px;width:920px;margin-left:-460px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);overflow:hidden;color:#1d232b;text-align:center}
#fix .h{background:#1d232b;color:#ffcc2e;font-family:Nunito;font-weight:900;font-size:38px;letter-spacing:4px;padding:10px 0}
#fix .m{display:flex;align-items:center;justify-content:center;gap:26px;padding:22px 10px}#fix .g{background:#1f8a4c;color:#fff;font-family:Lilita;font-size:62px;padding:6px 22px;border-radius:18px}
#fix .v{font-family:Lilita;font-size:70px;color:#e8334f}#fix .q{background:#2f7fc0;color:#fff;font-family:Lilita;font-size:62px;padding:6px 30px;border-radius:18px}
#fix .d{font-family:Lilita;font-size:60px;padding:0 0 18px}
#chip{top:1450px!important;width:820px;margin-left:-410px;display:flex;gap:34px}#chip .l{font-family:Lilita;font-size:60px;color:#1d232b}
#goalp{top:600px;width:920px;margin-left:-460px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);color:#1d232b;padding:22px 34px 28px;box-sizing:border-box;text-align:center}
#goalp .h{font-family:Nunito;font-weight:900;font-size:32px;letter-spacing:2px;color:#777}
#goalp .g{font-family:Lilita;font-size:80px;line-height:90px}
#goalp .bar{height:58px;border:5px solid #1d232b;border-radius:30px;margin-top:14px;overflow:hidden;background:#eee;position:relative}
#goalp .fill{position:absolute;left:0;top:0;bottom:0;width:0;background:linear-gradient(90deg,#1f8a4c,#5dbb63)}
#goalp .n{font-family:Nunito;font-weight:900;font-size:40px;margin-top:10px}
#goalp .w{display:flex;justify-content:center;gap:14px;margin-top:16px}
#goalp .w div{background:#1f8a4c;color:#fff;border:4px solid #1d232b;border-radius:16px;font-family:Nunito;font-weight:900;font-size:31px;padding:6px 14px}
#goalp .w div.s{background:#e8334f}#goalp .w div.v{background:#0f5c8c}
.flash{'''
rep('.flash{', CSS)
PANELS = '''<div class="panel" id="scale"><div class="h">SIZE CHECK</div><div class="row"><div class="col"><div class="dot us"></div><div class="n">US</div></div><div class="col"><div class="dot them"></div><div class="n">THEM</div></div></div><div class="x">50× BIGGER 🤯</div></div>
  <div class="panel" id="vs"><div class="c them"><div class="h">THEM 🏙️</div><div class="i">🏢 1,000s of towers</div><div class="i">🚗 flying cars</div><div class="i">🚝 sky trains</div><div class="i">🏟️ 100,000 seats</div></div>
    <div class="c us"><div class="h">US 🏚️</div><div class="i">🏚️ 1 shed</div><div class="i">💧 1 leaking roof</div><div class="i">🐷 1 pig</div><div class="i">💺 9 fans</div></div></div>
  <div class="panel" id="fix"><div class="h">FRIENDLY MATCH</div><div class="m"><span class="g">HERBERG FC</span><span class="v">VS</span><span class="q">???</span></div><div class="d">📅 ONE DAY...</div></div>
  <div class="panel" id="chip"><span class="l">❤️ = 1</span><span class="l">🔖 = 2</span><span class="l">↪️ = 5 🪙</span></div>
  <div class="flash" id="flash"></div>'''
rep('<div class="flash" id="flash"></div>', PANELS)
rep('<div class="panel" id="fund"><div class="l">CLUB FUND</div><div class="v" id="fundv">🪙 1,000</div></div>', '<div class="panel" id="fund"><div class="l">CLUB FUND · REAL COINS</div><div class="v" id="fundv">🪙 1,024</div></div>')
rep('<div class="q">your idea here...</div>', '<div class="q">name the giant island!</div>')
open(os.path.join(ROOT, 'fcx.html'), 'w', encoding='utf8').write(s)
print('wrote fcx.html')
