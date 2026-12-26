// ===== DAY 14: comments gathered from the recent Herberg FC posts that hadn't been built in the city yet:
// neck hurts' 78 skyscrapers over 1000 m (to make the giant islands jealous), Jericho on security, kingdom_of_egypt0's
// TRANSFER ISLAND, goku master's city buses over every bridge, Online_Stranger's taco truck, JUST MIXO's burger stand next
// to Jack's (the burger war), a giant arrow to D's house (he asked again), and the flying-cars vs giant-robot vote still open =====
// (make_day14.py prepends the Day 5 → Day 13 builds, all standing, and injects the Day 11 + Day 12 "life" blocks)
const ISL14=[];
function mk14(u,v,r,name,top){const g=new THREE.Group();g.add(cyl(r,r+4,6,sandM,0,-1,0,40));g.add(cyl(r-4,r-1.5,2.4,top||grassM,0,2.3,0,38));
 const bld=new THREE.Group();bld.position.y=T10;g.add(bld);const sp=label10(name);sp.position.set(0,58,0);g.add(sp);
 const p=LW(u,v);g.position.set(p.x,SEA,p.y);g.rotation.y=FACE;g.visible=false;scene.add(g);
 const ref=new THREE.Object3D();ref.position.copy(g.position);ref.rotation.copy(g.rotation);ref.updateMatrixWorld(true);
 const o={g,bld,sp,ref,r,u,v};ISL14.push(o);return o;}
const IL5=(i,x,y,z)=>ISL14[i].ref.localToWorld(v3(x,y+SEA+T10,z));
const em14=(c,i=1.2)=>std(c,{emissive:c,emissiveIntensity:i});

// ---------- island 0: 🏙️ NECK HURTS — 78 skyscrapers over 1000 m (1 unit ≈ 6.7 m: the Ocean Tower's 900 m is ~134 units)
const TOW=(()=>{const o=mk14(0,-800,104,'neck hurts',std('#8ccf66'));const b=o.bld;const T=[];
 const GL=['#6fb7e6','#9cc7e6','#5f8fb8','#cfe3f2','#7fd1c7','#b8c7ff','#e9f0f5','#4f7fb0'].map(c=>std(c,{roughness:.18,metalness:.4}));
 let n=0;for(let ring=0;ring<5&&n<78;ring++){const R=ring===0?0:ring*19,cnt=ring===0?1:Math.round(2*Math.PI*R/17);for(let k=0;k<cnt&&n<78;k++,n++){const a=k/cnt*Math.PI*2+ring*.4;
   const x=Math.cos(a)*R,z=Math.sin(a)*R;const cen=1-ring/5;const h=150+cen*90+((n*37)%23);const w=7+((n*13)%5)+(ring===0?5:0);const g=new THREE.Group();g.position.set(x,0,z);
   const m=GL[n%8];g.add(box(w,h*.62,w,m,0,h*.31,0));g.add(box(w*.78,h*.28,w*.78,m,0,h*.62+h*.14,0));g.add(box(w*.55,h*.1,w*.55,m,0,h*.9+h*.05,0));
   for(let y=10;y<h*.62;y+=12)g.add(box(w+.1,.5,w+.1,MT.white,0,y,0));
   const sp=new THREE.Mesh(new THREE.ConeGeometry(w*.22,h*.18,6),std('#e9f0f5',{metalness:.6,roughness:.25}));sp.position.y=h+h*.09;g.add(sp);
   g.add(new THREE.Mesh(new THREE.SphereGeometry(.9,8,6),em14('#ff3b3b',2)).translateY(h+h*.18));g.userData.h=h;b.add(g);T.push(g);}}
 o.towers=T;
 const sg=sign('78 TOWERS · OVER 1000 m','#1d232b','#ffcc2e',40,4.4);sg.position.set(0,14,o.r-34);b.add(sg);
 // 🦺 Jericho's security gate at the entrance
 const gate=new THREE.Group();gate.add(box(5,4.4,4,std('#f4ead2'),-8,2.2,0));gate.add(box(5.4,.5,4.4,std('#1d232b'),-8,4.6,0));gate.add(box(4,1.6,.1,MT.glass,-8,2.6,2.02));
 const gs=sign('SECURITY','#f2e030','#1d232b',5,1.1);gs.position.set(-8,5.4,2.25);gate.add(gs);
 const bar=new THREE.Group();bar.add(box(14,.5,.5,std('#e8334f'),7,0,0));for(let k=0;k<4;k++)bar.add(box(1.6,.52,.52,MT.white,1.8+k*3.4,0,0));bar.position.set(-5.4,3,1.2);gate.add(bar);o.bar=bar;
 gate.add(box(.8,3.2,.8,MT.dark,-5.4,1.6,1.2));gate.position.set(0,0,o.r-15);b.add(gate);
 const jeri=pawn('#1d232b',1.5);jeri.add(box(.75,.6,.75,std('#f2e030'),0,1.0,0));jeri.position.set(-3,0,o.r-12);b.add(jeri);o.who=jeri;
 return o;})();

// ---------- island 1: 🔁 KINGDOM OF EGYPT — TRANSFER ISLAND: new players come in, sold players go out
const TRF=(()=>{const o=mk14(-290,-690,36,'socialist Kingdom of Egypt',std('#9fd07a'));const b=o.bld;
 const t=new THREE.Group();t.add(box(26,9,13,std('#ffffff'),0,4.5,0));t.add(box(27,1,14,std('#2f5fb5'),0,9.5,0));
 const s=sign('TRANSFER ISLAND','#2f5fb5','#ffffff',18,2.6);s.position.set(0,7.2,6.56);t.add(s);
 for(const [x,txt,c] of [[-7,'IN ➜','#2fa36b'],[7,'⬅ OUT','#e8334f']]){t.add(box(6,4.4,.12,std('#1d232b'),x,2.2,6.52));const d=sign(txt,c,'#ffffff',5,1.2);d.position.set(x,5.1,6.62);t.add(d);}
 const bd=new THREE.Group();bd.add(box(9,4,.3,std('#1d232b'),0,2,0));const bt=sign('ARRIVALS · DEPARTURES','#1d232b','#ffcc2e',8.6,1);bt.position.set(0,3.2,.2);bd.add(bt);
 for(let k=0;k<3;k++){const r=sign(['#9 SIGNED ✔','#4 SOLD ✈','#11 SIGNED ✔'][k],'#1d232b',k===1?'#ff6b6b':'#7dff9a',8,.7);r.position.set(0,2.2-k*.8,.2);bd.add(r);}
 bd.position.set(0,0,10);t.add(bd);t.position.set(0,0,-8);b.add(t);
 const dock=box(5,.6,16,MT.wood,14,.3,18);b.add(dock);
 const fer=new THREE.Group();fer.add(box(5,2,12,std('#ffffff'),0,1,0));fer.add(box(4.4,2,6,std('#2f5fb5'),0,3,-1));fer.add(box(4.5,.8,4,MT.glass,0,3.4,-1));fer.position.set(22,-1,40);b.add(fer);o.fer=fer;
 const ins=[],outs=[];for(let k=0;k<5;k++){const p=pawn('#2fa36b',1.1);b.add(p);ins.push(p);const q=pawn('#e8334f',1.1);q.add(box(.6,.5,.25,std('#8a5a33'),.25,.45,.45));b.add(q);outs.push(q);}o.ins=ins;o.outs=outs;
 const who=pawn('#c9a227',1.4);who.add(box(.9,.5,.9,gold10,0,2.1,0));who.position.set(-14,0,8);b.add(who);o.who=who;
 for(const [x,z] of [[-20,-6],[20,-6],[-18,16]]){const pp=palm10(.9);pp.position.set(x,0,z);b.add(pp);}return o;})();
ISL14.forEach(o=>o.g.traverse(q=>{if(q.isMesh){q.castShadow=true;q.receiveShadow=true;}}));

// ---------- 🌮 ONLINE STRANGER: a taco truck on his island (next to his mall)
const TACOT=(()=>{const o=MALL;const g=new THREE.Group();g.add(box(9,4.6,4.4,std('#ff8a2a'),0,3,0));g.add(box(3,3.2,4.2,std('#ff8a2a'),5.6,2.3,0));g.add(box(2.2,1.4,4.25,MT.glass,6,3,0));
 g.add(box(5.6,2.2,.12,std('#1d232b'),-.8,3.6,2.25));const s=sign("STRANGER'S TACOS",'#2fa36b','#ffffff',8,1.2);s.position.set(-.5,5.9,2.25);g.add(s);
 for(const [x,z] of [[-3,-2.3],[-3,2.3],[4.6,-2.3],[4.6,2.3]]){const w=cyl(1,1,.7,MT.dark,x,1,z,12);w.rotation.x=Math.PI/2;g.add(w);}
 const tc=new THREE.Group();const sh=new THREE.Mesh(new THREE.CylinderGeometry(2.4,2.4,1.8,18,1,false,0,Math.PI),std('#f2c230'));sh.rotation.x=Math.PI/2;sh.rotation.z=Math.PI;tc.add(sh);
 for(let k=0;k<7;k++)tc.add(new THREE.Mesh(new THREE.SphereGeometry(.55,8,6),std(['#3fa34a','#e8334f','#8a5a33'][k%3])).translateX(-1.8+k*.6).translateY(.2+Math.sin(k)*.2));tc.position.set(-1,7.6,0);g.add(tc);g.userData.tc=tc;
 const cu=[];for(let k=0;k<4;k++){const p=pawn(['#30c2a8','#9b59d6','#f2d33a','#3e8fe6'][k],1);p.position.set(-4+k*2.4,0,5.4);g.add(p);cu.push(p);}g.userData.cu=cu;
 g.position.set(0,0,19);g.traverse(q=>{if(q.isMesh)q.castShadow=true;});g.visible=false;o.bld.add(g);return g;})();

// ---------- 🍔 JUST MIXO: a burger stand right next to Jack's Burgers — the burger war
const MIXO=(()=>{const o=JACK;const g=new THREE.Group();g.add(box(7,3.4,4,std('#ffffff'),0,1.7,0));g.add(box(7.4,.5,4.4,std('#2f7de1'),0,3.6,0));
 const s=sign("MIXO'S BURGERS",'#2f7de1','#ffffff',6.6,1.1);s.position.set(0,2.6,2.05);g.add(s);g.add(cyl(.1,.1,4,MT.dark,0,5.6,0,6));
 const um=new THREE.Mesh(new THREE.ConeGeometry(4,1.4,10),std('#2f7de1'));um.position.y=7.8;g.add(um);
 const mx=pawn('#ffffff',1.2);mx.add(cyl(.32,.32,.4,std('#ffffff'),0,2.05,0,10));mx.position.set(0,0,-2.6);g.add(mx);g.userData.mx=mx;
 const war=sign('🍔 BURGER WAR 🍔','#e8334f','#ffffff',10,1.6);war.position.set(-9,8.5,2);g.add(war);g.userData.war=war;
 g.position.set(14,0,5);g.rotation.y=-.3;g.traverse(q=>{if(q.isMesh)q.castShadow=true;});g.visible=false;o.bld.add(g);return g;})();

// ---------- 🚌 GOKU MASTER: Herberg's city buses, driving over every bridge
function bus14(){const g=new THREE.Group();const m=std('#f2c230',{roughness:.5});g.add(box(2.4,2.3,8,m,0,1.6,0));g.add(box(2.45,.9,7.4,MT.glass,0,2.1,0));g.add(box(2.46,.35,8.05,std('#1d232b'),0,.75,0));
 for(const z of [-2.6,2.6])for(const x of [-1.25,1.25]){const w=cyl(.5,.5,.3,MT.dark,x,.5,z,10);w.rotation.z=Math.PI/2;g.add(w);}
 for(const x of [-1.24,1.24]){const s=sign('HERBERG BUS','#f2c230','#1d232b',4,.6);s.position.set(x,1.25,0);s.rotation.y=x>0?Math.PI/2:-Math.PI/2;g.add(s);}
 g.traverse(q=>{if(q.isMesh)q.castShadow=true;});g.visible=false;scene.add(g);return g;}
const BUSES=[...Array(6)].map(()=>bus14());
const goku=pawn('#2f5fb5',.9);goku.add(cyl(.34,.34,.25,std('#f2c230'),0,1.95,0,10));goku.position.set(0,1.2,3.0);BUSES[0].add(goku);

// ---------- 🏠 D asked AGAIN: a giant arrow pointing at DRE'S HOUSE
const ARROW=(()=>{const g=new THREE.Group();const m=em14('#e8334f',.5);g.add(box(2.4,10,2.4,m,0,8,0));const hd=new THREE.Mesh(new THREE.ConeGeometry(4,5,4),m);hd.rotation.x=Math.PI;hd.position.y=1.5;g.add(hd);
 const s=sign('D, YOUR HOUSE IS HERE','#ffffff','#e8334f',14,2);s.position.set(0,15,.3);g.add(s);
 g.position.set(0,20,-6);g.scale.setScalar(1.6);g.visible=false;DRE.bld.add(g);return g;})();

// ---------- timeline: design time = the voice take's time (line starts from the transcript)
const TD=[0,6.94,11.58,15.1,20.2,26.04,31.25,37.11,42.77,48.8];
const DUR=TD[TD.length-1];
const TR=window.DAY14_TR||TD, RDUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD), toR=td=>pw(td,TD,TR);
TOW.t=5.0;TRF.t=15.4;ISL14.forEach(o=>{o.tb=o.t+.6;});TOW.tb=99;
const T_TOW=7.0,T_GATE=12.3,T_BUS=22.6,T_TACO=28.6,T_MIXO=32.3,T_WAR=35.2,T_ARROW=40.6;
scene.updateMatrixWorld(true);scene.attach(SPIRE);const SPQ=SPIRE.quaternion.clone();
const OCT=v3(ocean.position.x,ocean.userData.topY-14.5,ocean.position.z);
const busAt=(i,t)=>{const g=BRG[(i*7+3)%BRG.length];if(!g)return null;const segs=g.children.filter(q=>q.type==='Group');const n=segs.length;if(!n)return null;
 const ph=((t*.07+i*.29)%1);const s=segs[Math.min(n-1,Math.floor(ph*n))];const lp=s.position.clone();lp.x=(i%2?1.4:-1.4);lp.y+=.45;const w=g.localToWorld(lp);const fw=g.localToWorld(v3(0,0,1)).sub(g.position);return {w,fw,dir:i%2?1:-1};};
const SH=[
 {t0:0,t1:3.4, p:[L(330,-720,360),L(-330,-720,360)], l:[L(150,-330,0),L(-150,-330,0)], f:50},
 {t0:3.4,t1:6.94, ocean:true, f:50},
 {t0:6.94,t1:11.58, p:[L(-70,-650,26),L(-50,-662,40)], l:[L(0,-800,170),L(0,-800,230)], f:58},
 {t0:11.58,t1:15.1, gate:true, f:50},
 {t0:15.1,t1:20.2, p:[IL5(1,-34,36,112),IL5(1,-16,28,92)], l:[IL5(1,0,4,0),IL5(1,0,4,0)], f:50},
 {t0:20.2,t1:26.04, bus:true, f:50},
 {t0:26.04,t1:31.25, p:[IL3(2,-14,12,52),IL3(2,-6,9,44)], l:[IL3(2,0,3,19),IL3(2,0,3,19)], f:50},
 {t0:31.25,t1:37.11, p:[IL4(1,36,14,46),IL4(1,28,11,38)], l:[IL4(1,6,3,0),IL4(1,6,3,0)], f:50},
 {t0:37.11,t1:42.77, p:[IL3(3,-52,40,104),IL3(3,-40,36,90)], l:[IL3(3,0,26,-6),IL3(3,0,26,-6)], f:50},
 {t0:42.77,t1:DUR, p:[L(0,-880,430),L(0,-940,520)], l:[L(0,-420,0),L(0,-420,0)], f:50},
];
const caps=[['c1',.2,3.4,TXT.d0],['c1',3.4,6.94,TXT.d0b],['c1',6.94,11.58,TXT.d1],['c2',9.6,11.58,TXT.d1b],['c1',11.58,15.1,TXT.d2],['c1',15.1,20.2,TXT.d3],['c2',17.6,20.2,TXT.d3b],
 ['c1',20.2,26.04,TXT.d4],['c1',26.04,31.25,TXT.d5],['c1',31.25,35.1,TXT.d6],['c1',35.1,37.11,TXT.d6b],['c1',37.11,39.6,TXT.d7],['c1',39.6,42.77,TXT.d7b],['c1',42.77,DUR,TXT.d8],['c2',46.5,DUR,TXT.d8b]];
const TAGS=[
 ['🏙️ 78 TOWERS · 1000 m+','neck hurts',()=>IL5(0,0,268,0),8.4,11.58],
 ['🦺 SECURITY','Jericho',()=>wp12(TOW.who).add(v3(0,4.6,0)),12.6,15.1],
 ['🔁 TRANSFER ISLAND','socialist Kingdom of Egypt',()=>wp12(TRF.who).add(v3(0,4.6,0)),16.0,20.2],
 ['🚌 BUS DRIVER','goku master',()=>wp12(BUSES[0]).add(v3(0,5,0)),22.8,26.04],
 ["🌮 STRANGER'S TACOS",'Online_Stranger',()=>TACOT.localToWorld(v3(0,10.6,0)),28.9,31.25],
 ["🍔 MIXO'S BURGERS",'JUST MIXO',()=>MIXO.localToWorld(v3(0,9.6,0)),32.6,35.1],
 ['🏠 STILL HERE','D🙊 · dre._.dean',()=>ARROW.localToWorld(v3(0,20,0)),41.0,42.77],
];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
window.CAPTION_TIMES=[...new Set(caps.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),ISL14.map(o=>o.t),[T_TOW,T_GATE,T_BUS,T_TACO,T_MIXO,T_WAR,T_ARROW,43.6,46.6,47.4]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);
window.BOOMS=[T_TOW,T_WAR].map(toR);
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){
 if(t<a||t>b){el.style.opacity=0;return 0;}
 const k=clamp((t-a)/inDur), ko=clamp((b-t)/outDur);const s= k<1 ? (k<.6? .55+.6*(k/.6) : 1.15-.15*((k-.6)/.4)) : 1;
 el.style.opacity=Math.min(k*2,ko,1); el.style.transform=(el.dataset.base||'')+` scale(${s})`; return 1;}
const proj=(v)=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const popG=(o,t,t0,s=1)=>{const kk=clamp((t-t0)/.5);o.visible=kk>0;if(kk>0)o.scale.setScalar(s*Math.max(.001,backOut(kk)));return kk;};

window.setTime=function(tr){const t=toD(tr);
 const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];
 const k=ease(clamp((t-sh.t0)/(sh.t1-sh.t0)));
 // everything from Days 5 → 12, alive and fully built
 {const TL=t+100;
  (function(t){const sh={};
//@@LIFE@@
  })(TL);}
 ISL10.forEach(o=>{o.sp.visible=false;});ISL11.forEach(o=>{o.sp.visible=false;});ISL12.forEach(o=>{o.sp.visible=false;});SPCLOUD.forEach(c=>c.visible=false);
 const wide=t<3.4||t>=42.77;
 // ---- Day 13, all standing
 {const u=-320+((t*5)%640);const p=LW(u,-640),q=LW(u+1,-640);TITAN.visible=true;TITAN.position.set(p.x,SEA+1.2+Math.sin(t*1.1)*.15,p.y);TITAN.lookAt(TITAN.position.clone().add(v3(q.x-p.x,0,q.y-p.y)));TITAN.rotateY(-Math.PI/2);}
 ISL13.forEach((o,i)=>{o.g.visible=true;o.g.scale.setScalar(1);o.g.position.y=SEA;o.bld.visible=true;o.bld.scale.setScalar(1);o.sp.material.opacity=1;o.sp.visible=wide;o.who.rotation.y=Math.sin(t*1.2+i)*.6;});
 OLY.flame.visible=true;OLY.flame.scale.set(1+Math.sin(t*12)*.08,1+Math.sin(t*15)*.15,1+Math.sin(t*12)*.08);
 OLY.ath.forEach((p,i)=>{const a=t*.55+i*.32;const r=21+(i%3)*1.4;p.position.set(Math.cos(a)*r*1.35,.35+Math.abs(Math.sin(t*9+i))*.25,Math.sin(a)*r);p.rotation.y=-a;});
 RJET.visible=false;STREAK.forEach(m=>m.visible=false);AIRI.jets.forEach(j=>j.visible=true);
 SPIRE.position.copy(OCT);SPIRE.quaternion.copy(SPQ);SPIRE.scale.set(1,1,1);SPIRE.visible=true;
 BRG.forEach(g=>{g.visible=true;g.scale.set(1,1,1);});
 BCARS.forEach((c,i)=>{const g=BRG[(i*5)%BRG.length];c.visible=!!g;if(!c.visible)return;const segs=g.children.filter(q=>q.type==='Group');const n=segs.length;
   const ph=((t*.12+i*.37)%1);const sgi=segs[Math.min(n-1,Math.floor(ph*n))];const lp=sgi.position.clone();lp.x=(i%2?1.2:-1.2);lp.y+=.4;const wpos=g.localToWorld(lp);c.position.copy(wpos);
   const fw=g.localToWorld(v3(0,0,1)).sub(g.position);c.lookAt(wpos.clone().addScaledVector(fw,i%2?1:-1));});
 EGI.g.scale.setScalar(1.3);EGX.visible=true;EGX.scale.setScalar(1);EGX.userData.m.forEach((m,i)=>{m.rotation.y=Math.PI/2+Math.sin(t*1.3+i)*.5;});
 SCP.visible=true;{const U=SCP.userData;U.lamps.forEach((l,i)=>l.material.emissiveIntensity=Math.sin(t*8+i*Math.PI)>0?2.4:.2);}
 JACK.burger.rotation.y=t*.8;JACK.burger.position.y=8.2+Math.sin(t*2)*.3;JACK.cu.forEach((p,i)=>{p.position.y=Math.abs(Math.sin(t*4+i))*.2;});
 {const a=t*.35;KRY.jeep.position.set(Math.cos(a)*9,0,Math.sin(a)*6+2);KRY.jeep.rotation.y=-a-Math.PI/2;}
 {const bp=NIK.ball;const bx=Math.sin(t*1.3)*10,bz=Math.sin(t*2.1)*5;bp.position.set(bx,.4+Math.abs(Math.sin(t*5))*.6,bz);NIK.pl.forEach((p,i)=>{p.position.set(bx+Math.cos(i*1.05+t)*4*(1+i%2),0,bz+Math.sin(i*1.05+t)*3);});}
 HOT.tour.forEach((p,i)=>{const a=t*.3*(i%2?1:-1)+i*1.1;p.position.set(Math.cos(a)*14,Math.abs(Math.sin(t*4+i))*.12,6+Math.sin(a)*3);p.rotation.y=-a;});
 KBE.visible=true;KBE.scale.setScalar(1);
 // ---- Day 14: new islands
 ISL14.forEach((o,i)=>{const kk=clamp((t-o.t)/.6);o.g.visible=kk>0;if(kk>0){o.g.scale.setScalar(Math.max(.001,backOut(kk)));o.g.position.y=SEA-9+9*ease(kk);}
   o.sp.material.opacity=1;o.sp.visible=wide&&kk>=1;});
 TRF.bld.visible=t>=TRF.tb;if(TRF.bld.visible)TRF.bld.scale.setScalar(Math.max(.001,backOut(clamp((t-TRF.tb)/.55))));
 TOW.bld.visible=t>=T_TOW-.2;TOW.bld.scale.setScalar(1);
 TOW.towers.forEach((g,i)=>{const kk=clamp((t-T_TOW-(i%26)*.09-Math.floor(i/26)*.25)/.9);g.visible=kk>0;g.scale.set(1,Math.max(.001,ease(kk)),1);});
 {const op=clamp((t-T_GATE)/.6);TOW.bar.rotation.z=op*1.3*(t<T_GATE+2.2?1:Math.max(0,1-(t-T_GATE-2.2)/.6));TOW.who.rotation.y=Math.sin(t*1.4)*.7;}
 TRF.ins.forEach((p,i)=>{const ph=((t*.16+i/5)%1);p.position.set(14-ph*16,Math.abs(Math.sin(t*6+i))*.12,24-ph*22);p.rotation.y=Math.atan2(16,22);});
 TRF.outs.forEach((p,i)=>{const ph=((t*.16+i/5+.5)%1);p.position.set(-2+ph*16+2.4,Math.abs(Math.sin(t*6+i))*.12,2+ph*22);p.rotation.y=Math.atan2(-16,-22);});
 TRF.fer.position.set(22,-1+Math.sin(t*1.4)*.2,40-Math.sin(t*.3)*6);TRF.who.rotation.y=Math.sin(t*1.1)*.6;
 // buses on the bridges (goku master drives bus #0)
 BUSES.forEach((g,i)=>{const on=t>=T_BUS-.4;g.visible=on;if(!on)return;const B=busAt(i,t+i*3);if(!B){g.visible=false;return;}g.position.copy(B.w);g.lookAt(B.w.clone().addScaledVector(B.fw,B.dir));g.scale.setScalar(Math.max(.001,backOut(clamp((t-T_BUS+.4-i*.08)/.5))));});
 goku.rotation.y=Math.PI;
 // taco truck, Mixo's stand, the giant arrow
 popG(TACOT,t,T_TACO);if(TACOT.visible){TACOT.userData.tc.rotation.y=t*1.2;TACOT.userData.cu.forEach((p,i)=>{p.position.y=Math.abs(Math.sin(t*4+i))*.2;});}
 popG(MIXO,t,T_MIXO);if(MIXO.visible){MIXO.userData.mx.position.y=Math.abs(Math.sin(t*5))*.2;MIXO.userData.war.visible=t>=T_WAR;if(t>=T_WAR)MIXO.userData.war.scale.setScalar(Math.max(.001,backOut(clamp((t-T_WAR)/.4))));
  JACK.who.rotation.y=t>=T_WAR?Math.PI/2+Math.sin(t*6)*.3:JACK.who.rotation.y;}
 popG(ARROW,t,T_ARROW,1.6);if(ARROW.visible)ARROW.position.y=20+Math.abs(Math.sin(t*3.2))*3;
 // --- camera
 STARS.material.opacity=0;
 if(sh.gate){camera.position.copy(IL5(0,-16+4*k,9,TOW.r+2));camera.lookAt(IL5(0,-4,3,TOW.r-14));}
 else if(sh.ocean){const o=ocean.position;camera.position.set(o.x+70-20*k,SEA+70,o.z+90-10*k);camera.lookAt(o.x,SEA+80,o.z);}
 else if(sh.bus){const B=busAt(0,t);if(B){const side=v3(-B.fw.z,0,B.fw.x).normalize();camera.position.copy(B.w).addScaledVector(B.fw,-B.dir*20).addScaledVector(side,12).add(v3(0,9,0));camera.lookAt(B.w.clone().add(v3(0,2,0)));}}
 else {camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));}
 scene.background.copy(SKY0);
 camera.fov=sh.f||46;camera.near=.5;camera.updateProjectionMatrix();
 STARS.position.copy(camera.position);
 renderer.render(scene,camera);

 // ---------- UI ----------
 const used={c1:false,c2:false};
 for(const [id,a,b,txt] of caps){ if(t>=a&&t<=b){const el=$(id); if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;} popAt(el,t,a,b); used[id]=true; } }
 for(const id in used) if(!used[id]) $(id).style.opacity=0;
 $('popn').textContent=(1465).toLocaleString('en-US');
 $('t_vA').textContent=TXT.vA; $('t_vB').textContent=TXT.vB; popAt($('votes'),t,43.6,48.0); $('barA').style.width='0%'; $('barB').style.width='0%'; $('nA').textContent='?'; $('nB').textContent='?';
 [...$('goals').children].forEach(el=>popAt(el,t,99,0));
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const pp=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,pp[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,pp[1])+'px';popAt(el,t,a,b);if(pp[2]>1)el.style.opacity=0;});
 [...$('laws').children].forEach((c,i)=>popAt(c,t,46.6+i*.8,DUR));
 let fl=0; for(const c of window.CUTS){ if(c>0&&tr>=c&&tr<c+.12) fl=.5*(1-(tr-c)/.12);} $('flash').style.opacity=fl;
};
window.DUR=RDUR; window.__T2={camera,renderer,scene,L,LW};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
