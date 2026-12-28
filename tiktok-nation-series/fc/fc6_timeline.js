// ---------- timeline: design time = the voice take's time (line starts from the transcript)
const TD=[0,7.54,13.28,23.38,29.76,34.96,42.98,48.0,50.58,54.0,58.24,65.0];
const TR=window.FC_TR||TD,DUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD),toR=td=>pw(td,TD,TR);
const lerp=(a,b,k)=>a+(b-a)*k;
const SEATW=i=>SEATS[i].getWorldPosition(v3(0,0,0));
const C=(x,y,z)=>v3(CI.x+x,CI.y+y,CI.z+z);
const T_BACK=11.64,T_MINI=20.64,T_MAX=23.52,T_JERI=25.54,T_NOOB=27.56,T_TACO=33.76,T_WIN=35.52,T_KO=48.0,G1=49.9,G2=52.45,G3=55.9;
const SH=[
 {t0:0,t1:2.9,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:2.9,t1:7.54,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:7.54,t1:13.28,p:[v3(PL/2+24,10,-20),v3(PL/2+20,9,-16)],l:[v3(PL/2+4,4,0),v3(PL/2+4,4,0)]},
 {t0:13.28,t1:18.5,p:[v3(30,8,60),v3(40,14,80)],l:[v3(140,40,160),v3(140,46,160)]},
 {t0:18.5,t1:20.3,p:[v3(0,30,-40),v3(4,24,-36)],l:[v3(9,0,-15),v3(9,0,-15)]},
 {t0:20.3,t1:23.38,p:[v3(3,6,-31),v3(4.5,5,-28)],l:[v3(10,2,-15),v3(10,2,-15)]},
 {t0:23.38,t1:25.4,p:[v3(-1,9,-31),v3(-3,9.5,-30)],l:[v3(-4,4.2,-13),v3(-4,4.4,-13)]},
 {t0:25.4,t1:27.5,p:[v3(-20,7,14),v3(-22,7.5,15)],l:[v3(-29,4,PW/2+5),v3(-29,4,PW/2+5)]},
 {t0:27.5,t1:29.76,p:[v3(7,9,-31),v3(5,9.5,-30)],l:[v3(4,4.6,-13),v3(4,4.8,-13)]},
 {t0:29.76,t1:34.96,p:[v3(25,8,9),v3(27,7.5,11)],l:[v3(38,3.5,25),v3(38,3.5,25)]},
 {t0:34.96,t1:37.5,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:37.5,t1:40.2,rel:[v3(-30,9,-20),v3(40,-8,0)],plane:[v3(10,24,-30),v3(0,60,-420)]},
 {t0:40.2,t1:42.98,rel:[v3(12.5,3.2,5.5),v3(6.8,1.4,0)],plane:[v3(0,62,-480),v3(0,64,-700)],tag:1},
 {t0:42.98,t1:44.6,p:[C(140,95,170),C(70,50,100)],l:[C(0,0,0),C(0,2,0)],plane:[C(60,70,160),C(-20,60,20)]},
 {t0:44.6,t1:48.0,p:[C(-PL/2+6,5.5,22),C(-PL/2+4,5,19)],l:[C(-PL/2,4,4),C(-PL/2,4,4)]},
 {t0:48.0,t1:50.58,match:1},{t0:50.58,t1:54.0,match:1},{t0:54.0,t1:58.24,match:1},
 {t0:58.24,t1:65.0,p:[C(0,40,70),C(0,56,100)],l:[C(0,0,-10),C(0,0,-12)]},
];
const CAPS=[['c1',.2,2.9,'Day 6:<br><b>Herberg FC</b> ⚽'],['c1',2.9,7.54,'From <b>your</b><br>last video'],['c1',7.54,13.28,'A net <b>behind</b><br>the goal 🥅'],['c1',13.28,20.3,'<b>78 skyscrapers?!</b> 🏙️'],
 ['c1',20.3,23.38,"It's <b>1 meter</b><br>tall 😅"],['c1',23.38,29.76,'New <b>roles</b> ✍️'],['c1',29.76,33.7,'Still sad about<br>the <b>tacos</b> 🌮'],['c1',33.7,34.96,'A <b>taco burger!</b> 🍔'],
 ['c1',34.96,37.5,'You <b>voted</b> 🗳️'],['c1',37.5,40.2,'Our first<br><b>AWAY</b> match ✈️'],['c1',40.2,42.98,'Pilot:<br><b>Alex!</b> 😄'],['c1',42.98,44.6,'Welcome to<br><b>Cookie Island</b> 🍪'],
 ['c1',44.6,48.0,'Even the<br><b>goals</b> 🍪'],['c1',48.0,50.58,'<b>KICKOFF!</b> ⚽'],['c1',50.58,52.4,'<b>Corner</b>...'],['c1',52.4,54.0,'<b>ITSMAX!</b><br>1 - 1'],['c1',54.0,55.9,'Last<br><b>minute...</b>'],
 ['c1',55.9,58.24,'<b>WE WIN!</b><br>2 - 1 🏆'],['c1',58.24,61.8,'<b>48 coins</b><br>in the bank'],['c1',61.8,65.0,'Who do we<br><b>play next?</b>']];
const TAGS=[
 ['🥅 BALL-STOP NET','asked by southampton_guy',()=>BACKNET[1].localToWorld(v3(0,13,0)),12.0,13.28],
 ['🏙️ HERBERG TOWER','1 m tall · for neck hurts',()=>MINI.localToWorld(v3(0,3.4,0)),20.9,23.38],
 ['<span class="no">#15</span>CENTER BACK','ItsMax',()=>maxx.getWorldPosition(v3(0,7.6,0)),23.7,25.4],
 ['🦺 SECURITY','Jericho',()=>jeri.getWorldPosition(v3(0,7.6,0)),25.7,27.5],
 ['🎥 CAMERAMAN','Noob',()=>noob.getWorldPosition(v3(0,8.2,0)),27.8,29.76],
 ['✈️ PILOT','Alex Gertc',()=>pilot.getWorldPosition(v3(0,2.6,0)),40.4,42.98],
];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
const HEARTS=[...Array(10)].map(()=>{const d=document.createElement('div');d.className='heart';d.textContent='🪙';$('hearts').appendChild(d);return d;});
const CMTS=[[7.54,10.9,'🥅','#2f5fb5','southampton_guy','need a net at the back like so the ball does not need to go in the goal'],[13.28,17.9,'🏙️','#3a2a10','neck hurts','add 78 skyscrapers over 1000 meter so we can make the rivals jealous'],
 [29.76,32.6,'🌮','#5f646b','Online_Stranger','taco:('],[34.96,37.4,'🍪','#8a5a33','kenny','cookie island'],[38.4,40.1,'✈️','#0f5c8c','Alex Gertc','kan ek die span flight flig ?']];
window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),CMTS.map(c=>c[0]),[2.94,3.58,4.26,5.62,6.2,T_BACK,T_MINI,T_TACO,T_WIN,58.6,61.84,62.3,62.8,62.9,63.6]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);window.BOOMS=[T_BACK,T_WIN,G1,G2,G3].map(toR);
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inDur),ko=clamp((b-t)/outDur);const s=k<1?(k<.6?.55+.6*(k/.6):1.15-.15*((k-.6)/.4)):1;
 el.style.opacity=Math.min(k*2,ko,1);el.style.transform=(el.dataset.base||'')+` scale(${s})`;return 1;}
const proj=v=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const walk=(p,t,sp=8,amp=.5)=>{const {legs,arms}=p.userData;legs[0].rotation.z=Math.sin(t*sp)*amp;legs[1].rotation.z=-Math.sin(t*sp)*amp;arms[0].rotation.z=-Math.sin(t*sp)*amp;arms[1].rotation.z=Math.sin(t*sp)*amp;};
const still=p=>{const {legs,arms}=p.userData;legs.forEach(l=>{l.rotation.z=0;l.rotation.x=0;});arms.forEach(a=>{a.rotation.z=0;a.rotation.x=0;});};
const cheer=(p,t,i=0)=>{const up=Math.sin(t*7+i)>-.3;p.userData.arms.forEach((a,j)=>a.rotation.x=up?(j?-2.8:2.8):(j?-1.6:1.6));p.position.y+=Math.abs(Math.sin(t*7+i))*.7;};
const sit=(p,x,z)=>{still(p);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(x,-.25,z);p.rotation.set(0,Math.PI/2,0);};
const popS=(o,t,t0,s=1)=>{const kk=clamp((t-t0)/.5);o.visible=kk>0;if(kk>0)o.scale.setScalar(s*Math.max(.001,backOut(kk)));return kk;};
function setPlane(p,q,bank=0){PLANE.position.copy(p);PLANE.lookAt(q);PLANE.rotateY(-Math.PI/2);PLANE.rotateX(bank);}
// ---------- the away match (coordinates relative to the Cookie Island pitch): [t, x, z, y, arc, jump]
const KF=[[0,0,0,0],[T_KO,0,0,0],[48.6,0,0,0],[49.4,-22,3,0],[49.9,-37.5,1,1.4,1],[50.4,-38.6,1.2,0],
 [50.58,36,-23,0,0,1],[50.95,36,-23,0],[51.9,30,1,5.6,3],[52.45,37.5,-1,3,0],[52.9,38.6,-1,0],
 [54.0,12,-14,0,0,1],[55.2,26,-6,0],[55.85,37.5,1.5,1.6,1],[56.3,38.6,1.5,0],[99,38.6,1.5,0]];
function ballAt(t){if(t<T_KO)return null;for(let i=0;i<KF.length-1;i++){const a=KF[i],b=KF[i+1];if(t>=a[0]&&t<b[0]){if(b[5])return v3(a[1],a[3],a[2]);const k=(t-a[0])/(b[0]-a[0]);
 return v3(a[1]+(b[1]-a[1])*k,a[3]+(b[3]-a[3])*k+4*(b[4]||0)*k*(1-k),a[2]+(b[2]-a[2])*k);}}return v3(38.6,0,1.5);}
const HOME=new Map([[raph,[-33,0]],[maxx,[-25,-7]],[aeth,[-25,7]],[doto,[-20,-15]],[devin,[-15,3]],[rda,[-15,-5]],[aqq,[-8,9]],[gab,[-6,-14]],[milan,[-2,3]],[frinz,[-3,-4]],[equi,[-3,16]]]);
const LINE6=[extras[0],extras[1],chef,aeth,devin,rda,aqq,frinz,equi,milan,raph,gab,doto];
const FANTEX={};function fanTex(n){if(!FANTEX[n])FANTEX[n]=textTex(n+(n==1?' FAN':' FANS'),'#ffffff',n?'#1f8a4c':'#d63a3a',1024,Math.round(1024*2.2/7),Math.round(1024*2.2/7*.55));return FANTEX[n];}
scene.add(sun.target);

window.setTime=function(tr){const t=toD(tr);const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];const raw=clamp((t-sh.t0)/(sh.t1-sh.t0)),k=ease(raw);
 const away=t>=42.98;
 // the sun's shadow box follows us to Cookie Island
 if(away){sun.position.set(CI.x+60,110,CI.z+50);sun.target.position.copy(CI);}else{sun.position.set(60,110,50);sun.target.position.set(0,0,0);}sun.target.updateMatrixWorld();
 // ---- home (Day 5 end)
 LAMPS[1].material.emissiveIntensity=(Math.sin(t*23)>.3&&Math.sin(t*7.1)>-.2)?1.4:0;
 GULLS.forEach((g,i)=>{const a=t*.35+i*1.3;g.position.set(Math.cos(a)*(50+i*8),34+i*3+Math.sin(t+i)*2,Math.sin(a)*(36+i*5));g.rotation.y=-a;});
 seagull.position.y=2.3+Math.abs(Math.sin(t*3))*.12;seagull.rotation.y=-Math.PI/2+Math.sin(t*.7)*.5;
 trophy.visible=false;SPARK.forEach(s=>s.visible=false);SPARK2.forEach(s=>s.visible=false);patch.visible=false;NS.visible=false;TACO.visible=false;PUFF.forEach(p=>p.visible=false);CARS.forEach(c=>c.visible=false);
 DRIPS.forEach((d,i)=>{const ph=((t*.9+i/4)%1);d.position.set(1.2,8-ph*7,6);d.visible=ph<.95;});bucket.visible=true;
 DIRTM.forEach(m=>{m.visible=true;m.scale.setScalar(1);});PUD.forEach((p,i)=>{p.visible=true;p.scale.setScalar(1+Math.sin(t*2+i)*.03);});
 HOLEM.forEach((m,i)=>{m.visible=i!==0&&i!==2;m.scale.setScalar(1);});FIXED.forEach(d=>{d.visible=true;d.scale.setScalar(1);});BENCH.visible=true;BENCH.scale.setScalar(1);
 NETL.visible=NETR.visible=true;NETL.scale.setScalar(1);NETR.scale.setScalar(1);goalL.rotation.x=0;NONET.forEach(o=>o.visible=false);
 BURG.visible=true;BURG.scale.setScalar(1);mixo.userData.arms[0].rotation.x=Math.sin(t*6)*.6;burger.rotation.y=t*1.5;
 mower.visible=!(t>=18.5&&t<23.38);mower.position.set(-20+((t*3.4)%44),0,-14);goku.visible=true;king.visible=false;busSign.visible=busSign2.visible=true;goku.userData.arms.forEach(a=>{a.rotation.z=-1.1;a.rotation.x=0;});
 kingStand.visible=true;kingStand.position.set(-22,0,PW/2+3);
 BILLS.forEach(b=>{const {x,z,d,r}=b.userData;const tt=t-3.0-d;b.visible=tt>0&&t<7.54;if(!b.visible)return;const y=Math.max(.25+(r%5)*.09,26-tt*9);b.material=M.gold;b.scale.setScalar(1);b.position.set(x*.5,y,PW/2+4+((z+20)%14));b.rotation.set(y>.5?tt*3+r:0,r,y>.5?tt*2:0);});
 BACKNET.forEach((g,i)=>popS(g,t,T_BACK+i*.15));
 popS(MINI,t,T_MINI);
 // squad at home
 const B0=ballAt(t);const match=t>=T_KO;
 if(!away){LINE6.forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.position.set(-31+i*5.1,0,-6);p.rotation.set(0,Math.PI/2,0);p.userData.head.rotation.set(0,Math.sin(t*1.1+i)*.25,0);});
  if(t>=18.5&&t<23.38){milan.position.set(11.4,0,-15.2);milan.rotation.set(0,Math.PI/2,0);milan.userData.head.rotation.set(0,0,-.5);}
  popS(maxx,t,T_MAX);if(maxx.visible){still(maxx);maxx.position.set(-4,0,-13);maxx.rotation.set(0,Math.PI/2,0);if(t>T_MAX+.4&&t<T_MAX+1.6)maxx.userData.arms.forEach((a,j)=>a.rotation.x=j?-2.6:2.6);}
  popS(noob,t,T_NOOB);if(noob.visible){noob.position.set(4,0,-13);noob.rotation.set(0,Math.PI/2,0);noob.userData.arms[1].rotation.x=-2.2;}
  ball.position.set(-3,.55,-16);}
 sit(keeper,15.5,PW/2+4.3);sit(extras[2],21,PW/2+4.3);
 striker.position.set(8,Math.abs(Math.sin(t*5))*.6,20);striker.rotation.y=Math.PI/2;striker.userData.tl.rotation.z=Math.sin(t*12)*.4;sash.visible=sash2.visible=true;
 shane.visible=true;shane.scale.setScalar(1);still(shane);shane.rotation.y=Math.PI/2;shane.position.set(-8,0,PW/2+2.6);
 idc.visible=true;idc.scale.setScalar(.7);still(idc);idc.rotation.y=Math.PI/2;idc.position.set(30,0,PW/2+2.4);
 kenny.visible=true;kenny.scale.setScalar(1);still(kenny);kenny.rotation.y=Math.PI/2;kenny.position.set(-31,0,PW/2+5);kenny.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);
 popS(jeri,t,T_JERI);if(jeri.visible){still(jeri);jeri.position.set(-26.5,0,PW/2+5);jeri.rotation.set(0,Math.PI/2,0);jeri.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);if(t>T_JERI+.4&&t<T_JERI+1.4){jeri.userData.arms[1].rotation.x=-2.6;}}
 // Online_Stranger at the burger stand: sad, then a taco burger
 ref.visible=t>=29.76&&t<34.96;if(ref.visible){ref.scale.setScalar(1);still(ref);ref.position.set(37.4,0,24.6);ref.rotation.set(0,.9,0);
  if(t<T_TACO){ref.userData.head.rotation.set(0,0,-.5);}else{ref.userData.head.rotation.set(0,0,.15);ref.userData.arms[0].rotation.x=-1.6;ref.userData.arms[1].rotation.x=t>T_TACO+.5?-2.8:0;}}
 tacoBurger.visible=t>=T_TACO-.3&&t<34.96;if(tacoBurger.visible){const kk=clamp((t-(T_TACO-.3))/.4);const from=BURG.localToWorld(v3(0,2.4,-.3)),to=ref.localToWorld(v3(1.6,3.2,-1.4));tacoBurger.position.copy(from.lerp(to,ease(kk)));tacoBurger.rotation.y=t*2;}
 KOLA.forEach(p=>p.visible=false);
 // stand at home
 OGS.forEach(({i,p})=>{p.visible=true;p.scale.setScalar(1);SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold;});ardaPlate.visible=punzPlate.visible=true;ardaPlate.scale.setScalar(1);punzPlate.scale.setScalar(1);
 [3,6].forEach(i=>SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold);
 [...NEWSEATS,DSEAT,FPSEAT].forEach(({p,f})=>{p.visible=f.visible=true;p.scale.setScalar(1);f.scale.setScalar(.38);});Object.values(FANS).forEach(f=>{f.visible=true;f.scale.setScalar(.38);});
 const allF=[...Object.entries(FANS).map(([i,f])=>[+i,f]),...NEWSEATS.map(s=>[s.i,s.f]),[11,DSEAT.f],[12,FPSEAT.f]];
 allF.forEach(([i,f],n)=>{const ch=Math.sin(t*5+n*1.7)>.2;f.userData.arms.forEach((a,j)=>{a.rotation.x=ch?(j?-2.7:2.7):0;});f.position.y=SEATS[i].position.y-.72+(ch?.08:0);});
 fanSign.material.map=fanTex(10);$('fans').textContent=10;
 // ---- the plane
 let pp=null;if(sh.plane){const [p0,p1]=sh.plane;pp=p0.clone().lerp(p1,raw);const q=p1.clone().add(p1.clone().sub(p0));setPlane(pp,q,Math.sin(t*.9)*.08);}
 PLANE.visible=!!pp;pilot.userData.head.rotation.y=Math.sin(t*1.2)*.4;pilot.userData.arms[0].rotation.x=sh.tag?-2.6+Math.sin(t*7)*.3:0;
 TRAIL.forEach((s,i)=>{s.visible=PLANE.visible&&!sh.tag;if(!s.visible)return;s.position.copy(PLANE.localToWorld(v3(-6-i*5,-1.6,i%2?5:-5)));s.scale.setScalar(1+i*.08);s.material.opacity=.55*(1-i/40);});
 // ---- Cookie Island: the away match
 const B=B0||v3(0,0,0);
 CK.forEach((p,i)=>{p.visible=away;if(!away)return;still(p);p.rotation.set(0,Math.PI,0);p.userData.head.rotation.set(0,0,0);const h=p.userData.home;let x=h[0],z=h[1];
  if(match){if(i){x+=(B.x-h[0])*.18;z+=(B.z-h[1])*.18;}else z=clamp(B.z*.3,-4,4);walk(p,t,7,.35);}p.position.copy(C(x,0,z));});
 if(away){[...HOME.keys()].forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.rotation.set(0,0,0);p.userData.head.rotation.set(0,0,0);const h=HOME.get(p);let x=h[0],z=h[1];
   if(match){if(p!==raph){x+=(B.x-h[0])*.16;z+=(B.z-h[1])*.16;}else z=clamp(B.z*.3,-4,4);walk(p,t,7,.35);}p.position.copy(C(x,0,z));});
  noob.visible=true;noob.scale.setScalar(1);noob.position.copy(C(clamp(B.x*.8,-30,30),0,PW/2+4));noob.rotation.set(0,Math.PI/2,0);noob.userData.arms[1].rotation.x=-2.2;
  if(match){const nine=CK[6];if(t>=48.6&&t<49.45){nine.position.copy(C(B.x+1.3,0,B.z-.2));walk(nine,t,11,.7);}
   if(t>=49.4&&t<50.58){const dk=ease(clamp((t-49.4)/.35));raph.position.copy(C(-33,.6*dk,-1-3*dk));raph.rotation.x=-1.25*dk;}
   if(t>=G1&&t<50.58)CK.forEach((p,i)=>{if(i)cheer(p,t,i);});
   if(t>=50.58&&t<51.3){equi.position.copy(C(35,0,-24.4));}
   if(t>=51.3&&t<52.6){maxx.position.copy(C(29.2,0,1.4));const jk=clamp((t-51.55)/.5);maxx.position.y=4*jk*(1-jk)*2.2;maxx.rotation.set(0,-.2,0);}
   if(t>=G2&&t<54.0){cheer(maxx,t,0);}
   if(t>=52.0&&t<52.7){const dk=ease(clamp((t-52.0)/.3));CK[0].position.copy(C(33,.5*dk,1+2.6*dk));CK[0].rotation.set(1.2*dk,Math.PI,0);}
   if(t>=54.0&&t<55.25){gab.position.copy(C(B.x-1.4,0,B.z+.3));walk(gab,t,11,.7);}
   if(t>=55.4&&t<56.0){const dk=ease(clamp((t-55.4)/.3));CK[0].position.copy(C(33,.5*dk,-1-2.6*dk));CK[0].rotation.set(-1.2*dk,Math.PI,0);}
   if(t>=G3){[...HOME.keys()].forEach((p,i)=>cheer(p,t,i*1.3));CK.forEach(p=>{still(p);p.position.y=0;p.userData.head.rotation.z=-.5;});}}
  CFANS.forEach((f,i)=>{const ch=(t>=G1&&t<50.58)||(t<T_KO&&Math.sin(t*5+i)>.3);f.userData.arms.forEach((a,j)=>a.rotation.x=ch?(j?-2.7:2.7):0);f.userData.head.rotation.z=t>=G3?-.4:0;});}
 if(B0)ball.position.copy(C(B.x,.55+B.y,B.z));else if(away)ball.position.copy(C(0,.55,0));
 // ---- camera
 if(sh.rel){const [o,lk]=sh.rel;camera.position.copy(PLANE.localToWorld(o.clone()));camera.lookAt(PLANE.localToWorld(lk.clone()));}
 else if(sh.match){const tx=clamp(B.x,-38,38),tz=clamp(B.z,-12,12);camera.position.copy(C(tx*.7,25,-38+tz*.3));camera.lookAt(C(tx*.85,0,tz*.4));}
 else {camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));}
 camera.fov=50;camera.updateProjectionMatrix();renderer.render(scene,camera);
 // ---- UI
 const used={c1:false,c2:false};for(const [id,a,b,txt] of CAPS){if(t>=a&&t<=b){const el=$(id);if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;}popAt(el,t,a,b);used[id]=true;}}for(const id in used)if(!used[id])$(id).style.opacity=0;
 {const c=CMTS.find(c=>t>=c[0]&&t<=c[1]);if(c){if($('cmt').dataset.k!=c[0]){$('cmt').dataset.k=c[0];$('cmav').textContent=c[2];$('cmav').style.background=c[3];$('cmnm').textContent=c[4]+' · 💬 comment';$('cmq').textContent=c[5];}popAt($('cmt'),t,c[0],c[1]);}else $('cmt').style.opacity=0;}
 {const on=popAt($('stamp'),t,T_WIN,37.45,{inDur:.22});if(on)$('stamp').dataset.base='rotate(-5deg)';}
 popAt($('rule'),t,2.94,7.4);[...$('rule').querySelectorAll('.r')].forEach((r,i)=>popAt(r,t,[2.94,3.58,4.26,5.62][i],7.4));
 HEARTS.forEach((h,i)=>{const ph=((t-3.0)*.9+i/10)%1;const on=t>3.0&&t<7.4;h.style.opacity=on?(1-ph):0;h.style.left=(160+((i*137)%760))+'px';h.style.top=(1600-ph*360)+'px';h.style.transform=`scale(${.7+ph*.5})`;});
 {$('chip').style.top='1330px';popAt($('chip'),t,6.0,23.3);let v=Math.round(ease(clamp((t-6.2)/.7))*99);if(t>=11.9)v-=Math.round(ease(clamp((t-11.9)/.6))*50);if(t>=20.4)v-=Math.round(ease(clamp((t-20.4)/.4)));$('chipv').textContent='🪙 '+v;
  $('chipd').textContent=(t>=11.9&&t<13.2)?'−50':((t>=20.4&&t<21.8)?'−1':'');}
 popAt($('score'),t,T_KO+.1,58.2);{const h=(t>=G2?1:0)+(t>=G3?1:0),ko=t>=G1?1:0;$('scv').textContent=h+' - '+ko;}
 popAt($('goalp'),t,58.5,61.75);{const kk=ease(clamp((t-58.9)/.9));$('gfill').style.width=(kk*16)+'%';}
 const chs=[...$('choices').children];$('choices').style.opacity=t>=61.8&&t<=DUR+1?1:0;chs.forEach((c,i)=>popAt(c,t,[61.84,62.3,62.8][i],DUR+1));
 popAt($('topc'),t,62.9,DUR+1);popAt($('dec'),t,63.6,DUR+1);
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const p2=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,p2[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,p2[1])+'px';popAt(el,t,a,b);if(p2[2]>1)el.style.opacity=0;});
 let fl=0;for(const c of window.CUTS){if(c>0&&tr>=c&&tr<c+.12)fl=.5*(1-(tr-c)/.12);}$('flash').style.opacity=fl;
};
window.DUR=DUR;window.__T2={camera,renderer,scene,L:(u,v,h=0)=>v3(u,h,v)};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
