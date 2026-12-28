# Builds fc8.html: Herberg FC Day 8, from the Day 1 stadium-island scene (fc1_v1_standalone.html)
# + the Day 2 and Day 3 assets (fc2_day2.js, fc3_day3.js) + fc4_day4.js + fc5_day5.js + fcx_world.js (the plane) + fc6_day6.js + fc7_day7.js + fc7_timeline.js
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
s = s[:a] + rd('fc2_day2.js') + '\n' + rd('fc3_day3.js') + '\n' + rd('fc4_day4.js') + '\n' + rd('fc5_day5.js') + '\n' + rd('fcx_world.js') + '\n' + rd('fc6_day6.js') + '\n' + rd('fc7_day7.js') + '\n' + rd('fc8_day8.js') + '\n' + rd('fc8_timeline.js') + '\n' + s[b:]
s = re.sub(r'<script>window\.FC_TR=\[[^\]]*\];</script>\n', '', s)
rep('<div class="box day"><div class="lbl">DAY</div><div class="num">1</div></div>', '<div class="box day"><div class="lbl">DAY</div><div class="num">8</div></div>')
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
#price2{top:870px;width:700px;margin-left:-350px;background:#1f8a4c;color:#fff;border:6px solid #1d232b;border-radius:26px;font-family:Lilita;font-size:72px;text-align:center;padding:10px 0;box-shadow:0 8px 0 rgba(0,0,0,.28)}
#price.no{background:#e8334f;text-decoration:line-through}
#zero{top:700px;width:640px;margin-left:-320px;background:#fff;color:#e8334f;border:10px solid #e8334f;border-radius:30px;font-family:Lilita;font-size:120px;text-align:center;padding:6px 0}
#pens{top:1300px;width:640px;margin-left:-320px;background:#fff;border:6px solid #1d232b;border-radius:26px;box-shadow:0 8px 0 rgba(0,0,0,.28);overflow:hidden;color:#1d232b}
#pens .h{background:#1d232b;color:#ffcc2e;font-family:Nunito;font-weight:900;font-size:34px;letter-spacing:3px;text-align:center;padding:6px 0}
#pens .row{display:flex;align-items:center;justify-content:space-between;padding:8px 28px;font-family:Lilita;font-size:54px}#pens .tm{color:#c8102e}#pens .tm.g{color:#1f8a4c}
#weak{top:600px;width:920px;margin-left:-460px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);color:#1d232b;padding:18px 30px 24px;box-sizing:border-box}
#weak .hd{display:flex;justify-content:center;gap:24px;font-family:Lilita;font-size:60px}#weak .hd .g{color:#1f8a4c}#weak .hd .k{color:#c8102e}
#weak .st{margin-top:14px}#weak .lb{font-family:Nunito;font-weight:900;font-size:34px}#weak .bars{display:flex;flex-direction:column;gap:6px;margin-top:6px}
#weak .b{height:26px;border-radius:14px;border:4px solid #1d232b;transform-origin:0 50%}#weak .b.g{background:#1f8a4c}#weak .b.k{background:#c8102e}
#inv{top:620px;width:940px;margin-left:-470px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);overflow:hidden;color:#1d232b;text-align:center}
#inv .h{background:#1f8a4c;color:#fff;font-family:Lilita;font-size:62px;padding:10px 0}#inv .row{display:flex;justify-content:center;gap:16px;padding:22px 12px 10px}
#inv .row div{background:#1f8a4c;color:#fff;border:5px solid #1d232b;border-radius:20px;font-family:Nunito;font-weight:900;font-size:34px;padding:10px 16px;display:flex;flex-direction:column}#inv .row div b{font-family:Lilita;font-weight:400;font-size:52px}
#inv .row div.v{background:#0f5c8c}#inv .row div.s{background:#e8334f}#inv .f{font-family:Lilita;font-size:48px;padding:6px 0 20px}
#goalp{top:600px;width:920px;margin-left:-460px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);color:#1d232b;padding:22px 34px 28px;box-sizing:border-box;text-align:center}
#goalp .h{font-family:Nunito;font-weight:900;font-size:32px;letter-spacing:2px;color:#777}
#goalp .g{font-family:Lilita;font-size:80px;line-height:90px}
#goalp .bar{height:58px;border:5px solid #1d232b;border-radius:30px;margin-top:14px;overflow:hidden;background:#eee;position:relative}
#goalp .fill{position:absolute;left:0;top:0;bottom:0;width:0;background:linear-gradient(90deg,#1f8a4c,#5dbb63)}
#goalp .n{font-family:Nunito;font-weight:900;font-size:40px;margin-top:10px}
#goalp .w{display:flex;justify-content:center;gap:14px;margin-top:16px}
#goalp .w div{background:#1f8a4c;color:#fff;border:4px solid #1d232b;border-radius:16px;font-family:Nunito;font-weight:900;font-size:31px;padding:6px 14px}
#goalp .w div.s{background:#e8334f}#goalp .w div.v{background:#0f5c8c}
#cmt2{top:930px}
#burg{top:640px;width:900px;margin-left:-450px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);overflow:hidden;color:#1d232b}
#burg .h{background:#d63a3a;color:#fff;font-family:Nunito;font-weight:900;font-size:40px;letter-spacing:2px;text-align:center;padding:10px 0}
#burg .r{display:flex;align-items:center;gap:22px;padding:12px 36px;font-family:Lilita;font-size:66px;line-height:84px;border-top:4px solid #eee;opacity:0}
#burg .r .e{font-family:'Noto Color Emoji';font-size:60px;width:84px;text-align:center}#burg .r .x{flex:1}#burg .r .c{color:#d63a3a}
#pow{top:600px;width:920px;margin-left:-460px;background:#fff;border:6px solid #1d232b;border-radius:30px;box-shadow:0 10px 0 rgba(0,0,0,.28);color:#1d232b;padding:18px 30px 26px;box-sizing:border-box}
#pow .hd{font-family:Lilita;font-size:64px;text-align:center}#pow .row{display:flex;align-items:center;gap:18px;margin-top:14px}
#pow .nm{width:200px;font-family:Nunito;font-weight:900;font-size:34px}#pow .tr{flex:1;height:44px;border:5px solid #1d232b;border-radius:24px;background:#eee;overflow:hidden;position:relative}
#pow .f{position:absolute;left:0;top:0;bottom:0}#pow .f.g{background:linear-gradient(90deg,#1f8a4c,#5dbb63)}#pow .f.k{background:#c8102e}
#pow .v{width:110px;text-align:right;font-family:Lilita;font-size:60px}#pow .v.g{color:#1f8a4c}#pow .v.k{color:#c8102e}
.flash{'''
rep('.flash{', CSS)
PANELS = '''<div class="panel cm" id="cmt"><div class="av" id="cmav" style="background:#3a2a10">💰</div><div><div class="nm" id="cmnm">name</div><div class="q" id="cmq">text</div></div></div>
  <div class="panel" id="stamp">TRAINING CENTER 🏋️<small>Decision #6 · top comment</small></div>
  <div class="panel" id="rule"><div class="h">LAST VIDEO</div>
    <div class="r"><div class="e">❤️</div><div class="x">15 LIKES</div><div class="c">+15</div></div>
    <div class="r"><div class="e">🔖</div><div class="x">7 SAVES</div><div class="c">+14</div></div>
    <div class="r"><div class="e">↪️</div><div class="x">15 SHARES</div><div class="c">+75</div></div>
    <div class="r tot"><div class="e">🪙</div><div class="x">TOTAL</div><div class="c">+104</div></div></div>
  <div class="panel cm" id="cmt2"><div class="av" id="cmav2" style="background:#5f646b">🌮</div><div><div class="nm" id="cmnm2">name</div><div class="q" id="cmq2">text</div></div></div>
  <div class="panel" id="price">🏋️ 🪙 150</div>
  <div class="panel" id="burg"><div class="h">MIXO'S BURGERS · THIS WEEK</div>
    <div class="r"><div class="e">🍔</div><div class="x">SOLD</div><div class="c">42</div></div>
    <div class="r"><div class="e">😋</div><div class="x">EATEN BY THE TEAM</div><div class="c">30</div></div></div>
  <div class="panel" id="pow"><div class="hd">TEAM POWER 💪</div>
    <div class="row"><div class="nm">HERBERG</div><div class="tr"><div class="f g" id="powg"></div></div><div class="v g" id="powv">30</div></div>
    <div class="row"><div class="nm">KOLA</div><div class="tr"><div class="f k" style="width:85%"></div></div><div class="v k">85</div></div></div>
  <div class="panel" id="chip"><span class="l">CLUB FUND</span><span id="chipv">🪙 0</span><span class="d" id="chipd"></span></div>
  <div class="panel" id="score"><div class="t h">HERBERG</div><div class="sc" id="scv">0 - 0</div><div class="t k">KOLA</div></div>
  <div class="panel" id="goalp"><div class="h">NEXT GOAL</div><div class="g">FIX THE ROOF 🏚️</div><div class="bar"><div class="fill" id="gfill"></div></div><div class="n" id="gnum">🪙 100 / 300</div>
    <div class="w"><div>❤️ LIKE = 1</div><div class="v">🔖 SAVE = 2</div><div class="s">↪️ SHARE = 5</div></div></div>
  <div class="panel" id="pens"><div class="h">PENALTIES</div><div class="row"><span class="tm">KOLA</span><span id="pk">⚪</span></div><div class="row"><span class="tm g">HERBERG</span><span id="ph">⚪</span></div></div>
  <div class="panel" id="weak"><div class="hd"><span class="g">HERBERG</span><span>vs</span><span class="k">KOLA</span></div>
    <div class="st"><div class="lb">🧑‍🤝‍🧑 TEAM</div><div class="bars"><div class="b g" style="width:30%"></div><div class="b k" style="width:85%"></div></div></div>
    <div class="st"><div class="lb">🌱 PITCH</div><div class="bars"><div class="b g" style="width:20%"></div><div class="b k" style="width:90%"></div></div></div>
    <div class="st"><div class="lb">🏟️ STADIUM</div><div class="bars"><div class="b g" style="width:15%"></div><div class="b k" style="width:80%"></div></div></div></div>
  <div class="panel" id="inv"><div class="h">INVEST IN HERBERG FC</div><div class="row"><div>❤️ LIKE<b>= 1 🪙</b></div><div class="v">🔖 SAVE<b>= 2 🪙</b></div><div class="s">↪️ SHARE<b>= 5 🪙</b></div></div><div class="f">Kola Motors... we're coming 💪</div></div>
  <div class="flash" id="flash"></div>'''
rep('<div class="flash" id="flash"></div>', PANELS)
rep('<div class="panel" id="fund"><div class="l">CLUB FUND</div><div class="v" id="fundv">🪙 1,000</div></div>', '<div class="panel" id="fund"><div class="l">CLUB FUND · REAL COINS</div><div class="v" id="fundv">🪙 1,024</div></div>')
a = s.index('<div class="panel" id="choices">'); b = s.index('<div class="panel" id="topc">')
s = s[:a] + '''<div class="panel" id="choices">
    <div class="ch"><div class="ic">⚔️</div>KOLA<br>REMATCH</div>
    <div class="ch"><div class="ic">🌱</div>NEW<br>PITCH</div>
    <div class="ch"><div class="ic">⭐</div>STAR<br>PLAYER</div>
  </div>
  ''' + s[b:]
rep('<div class="q">your idea here...</div>', '<div class="q">what\'s next for Herberg FC?</div>')
rep('<div class="panel" id="dec">DECISION #1</div>', '<div class="panel" id="dec">DECISION #7</div>')
open(os.path.join(ROOT, 'fc8.html'), 'w', encoding='utf8').write(s)
print('wrote fc8.html')
