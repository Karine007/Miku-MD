// ---------- timeline: design time = the voice take's time (line starts from the transcript)
const TD=[0,7.94,16.36,21.34,26.16,29.52,34.9,39.46,40.84,45.82,53.9];
const TR=window.FC_TR||TD,DUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD),toR=td=>pw(td,TD,TR);
const lerp=(a,b,k)=>a+(b-a)*k;
const SEATW=i=>SEATS[i].getWorldPosition(v3(0,0,0));
const T_TRL=14.92,T_EREN=16.36,T_QAR=19.04,T_VOTE=23.88,T_CARS=26.3,T_OUT=27.4,T_KO=28.6,G1=32.0,G2=38.1,T_PEN=39.46,T_SAVE=41.78,T_WIN=43.22;
const SH=[
 {t0:0,t1:1.7,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:1.7,t1:7.94,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:7.94,t1:16.36,mower:true},
 {t0:16.36,t1:19.0,p:[v3(4,7,-PW/2+12),v3(2,7.5,-PW/2+11)],l:[v3(0,4.2,-PW/2-1),v3(0,4.4,-PW/2-1)]},
 {t0:19.0,t1:21.34,p:[v3(22,6,14),v3(23,6.5,15)],l:[v3(28,2.6,PW/2+2.4),v3(28,2.6,PW/2+2.4)]},
 {t0:21.34,t1:26.16,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:26.16,t1:28.6,p:[v3(36,11,-6),v3(24,12,-6)],l:[v3(30,2,-31),v3(6,2,-26)]},
 {t0:28.6,t1:34.9,match:1},{t0:34.9,t1:39.46,match:1},
 {t0:39.46,t1:42.4,p:[v3(-12,6,-9),v3(-14,5.5,-8)],l:[v3(-32,3,0),v3(-33,3,0)]},
 {t0:42.4,t1:45.82,p:[v3(12,6,-9),v3(14,5.5,-8)],l:[v3(32,3,0),v3(33,3,0)]},
 {t0:45.82,t1:53.9,p:[v3(0,40,-70),v3(0,52,-92)],l:[v3(0,0,10),v3(0,0,12)]},
];
const CAPS=[['c1',.2,1.7,'Day 7:<br><b>Herberg FC</b> ⚽'],['c1',1.7,7.94,'From <b>your</b><br>last video'],['c1',7.94,14.9,'He asked <b>again</b> 🚌'],['c1',14.9,16.36,'<b>TEAM BUS 2.0</b> 🚜'],
 ['c1',16.36,19.0,'Our new<br><b>linesman</b> 🚩'],['c1',19.0,21.34,'<b>Two</b> ball boys ⚽'],['c1',21.34,26.16,'You <b>voted</b> 🗳️'],['c1',26.16,28.6,'<b>THE DECIDER</b> 🔥'],
 ['c1',28.6,32.0,'<b>KICKOFF!</b> ⚽'],['c1',32.0,34.9,'It hits<br>our <b>net!</b> 🥅'],['c1',34.9,38.1,'Herberg<br><b>strikes back...</b>'],['c1',38.1,39.46,'<b>FRINZ!</b><br>1 - 1'],
 ['c1',39.46,41.7,'<b>PENALTIES!</b> 😱'],['c1',41.7,42.4,'<b>SAVED!</b> 🧤'],['c1',42.4,43.2,'Milan<br><b>steps up...</b>'],['c1',43.2,45.82,'<b>WE WIN</b><br>the decider! 🏆'],['c1',45.82,50.1,'<b>100 coins</b><br>left 🪙'],['c1',50.1,53.9,'Who do we<br><b>play next?</b>']];
const TAGS=[
 ['🚜 TEAM BUS 2.0','for goku master · 25 coins',()=>TRAILER.localToWorld(v3(0,4.4,0)),15.2,16.36],
 ['🚩 LINESMAN','eren yeager',()=>eren.getWorldPosition(v3(0,7.6,0)),16.6,19.0],
 ['⚽ BALL BOY','QARDO',()=>qardo.getWorldPosition(v3(0,5.6,0)),19.3,21.34],
 ['🚗 KOLA MOTORS','1 – 1 in the series',()=>CARS[0].localToWorld(v3(0,6.4,0)),26.8,28.6],
];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
const HEARTS=[...Array(10)].map(()=>{const d=document.createElement('div');d.className='heart';d.textContent='🪙';$('hearts').appendChild(d);return d;});
const CMTS=[[7.94,11.2,'🚌','#2f5fb5','goku master','can i be a bus driver?'],[21.4,23.8,'🚗','#c8102e','kenny','koala motors']];
window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),CMTS.map(c=>c[0]),[1.78,3.14,4.16,4.74,6.8,T_TRL,15.2,T_EREN,T_QAR,T_VOTE,T_CARS,46.2,50.2,50.9,51.6,51.9,52.6]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);window.BOOMS=[T_VOTE,G1,G2,T_SAVE,T_WIN].map(toR);
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inDur),ko=clamp((b-t)/outDur);const s=k<1?(k<.6?.55+.6*(k/.6):1.15-.15*((k-.6)/.4)):1;
 el.style.opacity=Math.min(k*2,ko,1);el.style.transform=(el.dataset.base||'')+` scale(${s})`;return 1;}
const proj=v=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const walk=(p,t,sp=8,amp=.5)=>{const {legs,arms}=p.userData;legs[0].rotation.z=Math.sin(t*sp)*amp;legs[1].rotation.z=-Math.sin(t*sp)*amp;arms[0].rotation.z=-Math.sin(t*sp)*amp;arms[1].rotation.z=Math.sin(t*sp)*amp;};
const still=p=>{const {legs,arms}=p.userData;legs.forEach(l=>{l.rotation.z=0;l.rotation.x=0;});arms.forEach(a=>{a.rotation.z=0;a.rotation.x=0;});};
const cheer=(p,t,i=0)=>{const up=Math.sin(t*7+i)>-.3;p.userData.arms.forEach((a,j)=>a.rotation.x=up?(j?-2.8:2.8):(j?-1.6:1.6));p.position.y+=Math.abs(Math.sin(t*7+i))*.7;};
const sit=(p,x,z)=>{still(p);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(x,-.25,z);p.rotation.set(0,Math.PI/2,0);};
const popS=(o,t,t0,s=1)=>{const kk=clamp((t-t0)/.5);o.visible=kk>0;if(kk>0)o.scale.setScalar(s*Math.max(.001,backOut(kk)));return kk;};
// ---------- the decider: ball keyframes [t, x, z, y, arc, jump]
const KF=[[0,0,0,0],[T_KO,0,0,0],[29.4,0,0,0],[30.9,-22,3,0],[31.9,-37.4,1,1.4,1],[32.4,-38.6,1.3,0],[34.9,-38.6,1.3,0],
 [34.9,26,15,0,0,1],[36.7,26,15,0],[37.5,29,1,5.4,3],[38.1,37.4,-2,3.2],[38.6,38.6,-2,0],[39.46,38.6,-2,0],
 [39.46,-24,0,0,0,1],[41.2,-24,0,0],[41.78,-34.6,-3,1.8,.4],[42.4,-34.6,-3,1.8],
 [42.4,24,0,0,0,1],[43.0,24,0,0],[43.22,37.4,2.6,2.2,.6],[43.7,38.6,2.6,0],[99,38.6,2.6,0]];
function ballAt(t){if(t<T_KO)return null;for(let i=0;i<KF.length-1;i++){const a=KF[i],b=KF[i+1];if(t>=a[0]&&t<b[0]){if(b[5])return v3(a[1],a[3],a[2]);const k=(t-a[0])/(b[0]-a[0]);
 return v3(a[1]+(b[1]-a[1])*k,a[3]+(b[3]-a[3])*k+4*(b[4]||0)*k*(1-k),a[2]+(b[2]-a[2])*k);}}return v3(38.6,0,2.6);}
const HOME=new Map([[raph,[-33,0]],[maxx,[-25,-7]],[aeth,[-25,7]],[doto,[-20,-15]],[devin,[-15,3]],[rda,[-15,-5]],[aqq,[-8,9]],[gab,[-6,-14]],[milan,[-2,3]],[frinz,[-3,-4]],[equi,[-3,16]]]);
const LINE7=[extras[0],extras[1],chef,aeth,devin,rda,aqq,frinz,equi,milan,raph,gab,doto,maxx];
const FANTEX={};function fanTex(n){if(!FANTEX[n])FANTEX[n]=textTex(n+(n==1?' FAN':' FANS'),'#ffffff',n?'#1f8a4c':'#d63a3a',1024,Math.round(1024*2.2/7),Math.round(1024*2.2/7*.55));return FANTEX[n];}

window.setTime=function(tr){const t=toD(tr);const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];const raw=clamp((t-sh.t0)/(sh.t1-sh.t0)),k=ease(raw);
 // ---- home (Day 6 end)
 LAMPS[1].material.emissiveIntensity=(Math.sin(t*23)>.3&&Math.sin(t*7.1)>-.2)?1.4:0;
 GULLS.forEach((g,i)=>{const a=t*.35+i*1.3;g.position.set(Math.cos(a)*(50+i*8),34+i*3+Math.sin(t+i)*2,Math.sin(a)*(36+i*5));g.rotation.y=-a;});
 seagull.position.y=2.3+Math.abs(Math.sin(t*3))*.12;seagull.rotation.y=-Math.PI/2+Math.sin(t*.7)*.5;
 trophy.visible=false;SPARK.forEach(s=>s.visible=false);SPARK2.forEach(s=>s.visible=false);patch.visible=false;NS.visible=false;TACO.visible=false;PUFF.forEach(p=>p.visible=false);PLANE.visible=false;TRAIL.forEach(s=>s.visible=false);
 DRIPS.forEach((d,i)=>{const ph=((t*.9+i/4)%1);d.position.set(1.2,8-ph*7,6);d.visible=ph<.95;});bucket.visible=true;
 DIRTM.forEach(m=>{m.visible=true;m.scale.setScalar(1);});PUD.forEach((p,i)=>{p.visible=true;p.scale.setScalar(1+Math.sin(t*2+i)*.03);});
 HOLEM.forEach((m,i)=>{m.visible=i!==0&&i!==2;m.scale.setScalar(1);});FIXED.forEach(d=>{d.visible=true;d.scale.setScalar(1);});BENCH.visible=true;BENCH.scale.setScalar(1);
 NETL.visible=NETR.visible=true;NETL.scale.setScalar(1);NETR.scale.setScalar(1);goalL.rotation.x=0;NONET.forEach(o=>o.visible=false);
 BACKNET.forEach(g=>{g.visible=true;g.scale.setScalar(1);});MINI.visible=true;MINI.scale.setScalar(1);
 BURG.visible=true;BURG.scale.setScalar(1);mixo.userData.arms[0].rotation.x=Math.sin(t*6)*.6;burger.rotation.y=t*1.5;tacoBurger.visible=false;
 BILLS.forEach(b=>{const {x,z,d,r}=b.userData;const tt=t-1.9-d;b.visible=tt>0&&t<7.94;if(!b.visible)return;const y=Math.max(.25+(r%5)*.09,26-tt*9);b.material=M.gold;b.scale.setScalar(1);b.position.set(x*.5,y,PW/2+4+((z+20)%14));b.rotation.set(y>.5?tt*3+r:0,r,y>.5?tt*2:0);});
 // the team bus 2.0
 {const drv=true;goku.visible=true;king.visible=false;busSign.visible=busSign2.visible=true;goku.userData.arms.forEach(a=>{a.rotation.z=-1.1;a.rotation.x=0;});
  mower.visible=t<26.16||t>=45.82;const mx=sh.mower?lerp(-28,4,(t-7.94)/8.42):-20+((t*3.4)%44);mower.position.set(mx,0,-14);mower.rotation.y=0;popS(TRAILER,t,T_TRL);
  TPASS.forEach((p,i)=>{p.userData.arms.forEach((a,j)=>a.rotation.x=(t>T_TRL+.4&&Math.sin(t*6+i)>0)?(j?-2.6:2.6):0);});}
 kingStand.visible=true;kingStand.position.set(-22,0,PW/2+3);kingStand.rotation.y=0;
 const B0=ballAt(t);const match=t>=T_KO,pens=t>=T_PEN;
 if(!match){LINE7.forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.position.set(-33+i*5.1,0,-6);p.rotation.set(0,Math.PI/2,0);p.userData.head.rotation.set(0,Math.sin(t*1.1+i)*.25,0);});ball.position.set(-3,.55,-16);}
 else {[extras[0],extras[1],chef].forEach(p=>p.visible=false);}
 sit(keeper,15.5,PW/2+4.3);sit(extras[2],21,PW/2+4.3);
 striker.position.set(8,Math.abs(Math.sin(t*5))*.6*(t>=T_WIN?2:1),20);striker.rotation.y=Math.PI/2;striker.userData.tl.rotation.z=Math.sin(t*12)*.4;sash.visible=sash2.visible=true;
 shane.visible=true;shane.scale.setScalar(1);still(shane);shane.rotation.y=Math.PI/2;shane.position.set(-8,0,PW/2+2.6);if(t>=T_WIN)shane.userData.arms[1].rotation.x=-2.8;
 idc.visible=true;idc.scale.setScalar(.7);still(idc);idc.rotation.y=Math.PI/2;idc.position.set(30,0,PW/2+2.4);
 popS(qardo,t,T_QAR,.7);if(qardo.visible){still(qardo);qardo.rotation.y=Math.PI/2;qardo.position.set(25.6,0,PW/2+2.4);if(t>T_QAR+.3&&t<T_QAR+1.4)qardo.userData.arms.forEach((a,j)=>a.rotation.x=j?-2.5:2.5);}
 kenny.visible=true;kenny.scale.setScalar(1);still(kenny);kenny.rotation.y=Math.PI/2;kenny.position.set(-31,0,PW/2+5);kenny.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);
 jeri.visible=true;jeri.scale.setScalar(1);still(jeri);jeri.position.set(-26.5,0,PW/2+5);jeri.rotation.set(0,Math.PI/2,0);jeri.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);
 noob.visible=true;noob.scale.setScalar(1);noob.rotation.set(0,Math.PI/2,0);noob.userData.arms[1].rotation.x=-2.2;
 const B=B0||v3(0,0,0);noob.position.set(match?clamp(B.x*.8,-30,30):4,0,match?PW/2+4:-13);
 popS(eren,t,T_EREN);if(eren.visible){still(eren);eren.rotation.set(0,-Math.PI/2,0);eren.position.set(match?clamp(B.x*.9,-34,34):0,0,-PW/2-1);eren.userData.arms[1].rotation.x=(t>T_EREN+.4&&t<T_EREN+1.8)||(t>=G1&&t<G1+1.2)?-2.6:-.3;if(match&&!pens)walk(eren,t,6,.3);}
 ref.visible=match;if(match){ref.scale.setScalar(1);still(ref);ref.rotation.set(0,Math.PI/2,0);if(!pens){ref.position.set(B.x*.7+3,0,clamp(B.z+10,-18,20));walk(ref,t,6,.3);}else ref.position.set(t<42.4?-22:22,0,9);}
 // Kola Motors arrive by car
 CARS.forEach((c,i)=>{const kk=ease(clamp((t-T_CARS-i*.35)/1.8));c.visible=t>=T_CARS-.1&&t<T_KO;c.position.set(lerp(92+i*12,12-i*15,kk),0,-31+i*.5);c.rotation.y=Math.PI;});
 KOLA.forEach((p,i)=>{still(p);p.position.y=0;p.rotation.set(0,Math.PI,0);p.userData.head.rotation.set(0,0,0);const h=p.userData.home;p.visible=t>=T_OUT;if(!p.visible)return;
  if(!match){const st=[i%2?-3:12,-29];const kk=clamp((t-T_OUT-i*.1)/1.1);p.position.set(lerp(st[0],h[0],kk),0,lerp(st[1],h[1],kk));if(kk<1){p.rotation.y=-Math.atan2(h[1]-st[1],h[0]-st[0]);walk(p,t,9,.6);}return;}
  let x=h[0],z=h[1];if(!pens){if(i){x+=(B.x-h[0])*.18;z+=(B.z-h[1])*.18;}else z=clamp(B.z*.3,-4,4);walk(p,t,7,.35);}else{x=h[0]*.3+8;z=h[1]*.4+12;}p.position.set(x,0,z);});
 if(match){[...HOME.keys()].forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.rotation.set(0,0,0);p.userData.head.rotation.set(0,0,0);const h=HOME.get(p);let x=h[0],z=h[1];
   if(!pens){if(p!==raph){x+=(B.x-h[0])*.16;z+=(B.z-h[1])*.16;}else z=clamp(B.z*.3,-4,4);walk(p,t,7,.35);}else if(p!==raph&&p!==milan){x=h[0]*.3-8;z=h[1]*.4+12;}p.position.set(x,0,z);});
  if(!pens){const nine=KOLA[6];if(t>=29.4&&t<31.0){nine.position.set(B.x+1.3,0,B.z-.2);walk(nine,t,11,.7);}
   if(t>=31.3&&t<34.9){const dk=ease(clamp((t-31.3)/.35));raph.position.set(-33,.6*dk,-1+3*dk);raph.rotation.x=1.25*dk;}
   if(t>=G1&&t<34.9)KOLA.forEach((p,i)=>{if(i)cheer(p,t,i);});
   if(t>=34.9&&t<36.7){equi.position.set(B.x-1.4,0,B.z+.3);walk(equi,t,11,.7);}
   if(t>=36.9&&t<38.1){frinz.position.set(28.4,0,1.3);const jk=clamp((t-37.1)/.5);frinz.position.y=4*jk*(1-jk)*2.2;frinz.rotation.set(0,-.2,0);}
   if(t>=G2){cheer(frinz,t,0);cheer(equi,t,1.3);}
   if(t>=37.6&&t<39.46){const dk=ease(clamp((t-37.6)/.3));KOLA[0].position.set(33,.5*dk,1+2.6*dk);KOLA[0].rotation.set(1.2*dk,Math.PI,0);}}
  else{// penalties: Kola's #9 vs Raphael, then Milan vs Kola's keeper
   const nine=KOLA[6];if(t<42.4){nine.position.set(t<41.0?-21.5:-22.4,0,0);nine.rotation.set(0,Math.PI,0);if(t>=40.9&&t<41.3)nine.userData.legs[0].rotation.z=-1.1;
    raph.position.set(-35.5,0,0);raph.rotation.set(0,0,0);if(t>=41.3){const dk=ease(clamp((t-41.3)/.45));raph.position.set(-35.2,.8*dk,-2.6*dk);raph.rotation.set(-1.2*dk,0,0);raph.userData.arms.forEach((a,j)=>a.rotation.x=(j?-2.6:2.6)*dk);}
    KOLA[0].position.set(14,0,13);milan.position.set(-6,0,12);}
   else{milan.position.set(t<42.9?21.6:22.6,0,.2);milan.rotation.set(0,0,0);if(t>=42.85&&t<43.2)milan.userData.legs[0].rotation.z=-1.1;KOLA[0].position.set(35.5,0,0);KOLA[0].rotation.set(0,Math.PI,0);
    if(t>=42.9){const dk=ease(clamp((t-42.9)/.4));KOLA[0].position.set(35.2,.6*dk,-2.4*dk);KOLA[0].rotation.set(1.1*dk,Math.PI,0);}
    nine.position.set(8,0,13);raph.position.set(-8,0,13);raph.rotation.set(0,0,0);
    if(t>=T_WIN){[...HOME.keys()].forEach((p,i)=>cheer(p,t,i*1.3));KOLA.forEach(p=>{if(p!==KOLA[0]){still(p);p.position.y=0;p.userData.head.rotation.z=-.5;}});}}}}
 if(B0)ball.position.set(B.x,.55+B.y,B.z);
 // the stand
 OGS.forEach(({i,p})=>{p.visible=true;p.scale.setScalar(1);SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold;});ardaPlate.visible=punzPlate.visible=true;ardaPlate.scale.setScalar(1);punzPlate.scale.setScalar(1);
 [3,6].forEach(i=>SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold);
 [...NEWSEATS,DSEAT,FPSEAT].forEach(({p,f})=>{p.visible=f.visible=true;p.scale.setScalar(1);f.scale.setScalar(.38);});Object.values(FANS).forEach(f=>{f.visible=true;f.scale.setScalar(.38);});
 const allF=[...Object.entries(FANS).map(([i,f])=>[+i,f]),...NEWSEATS.map(s=>[s.i,s.f]),[11,DSEAT.f],[12,FPSEAT.f]];
 allF.forEach(([i,f],n)=>{const ch=(t>=G2&&t<39.46)||t>=T_WIN||(!match&&Math.sin(t*5+n*1.7)>.2)||(match&&Math.sin(t*5+n*1.7)>.75);f.userData.arms.forEach((a,j)=>{a.rotation.x=ch?(j?-2.7:2.7):0;});f.position.y=SEATS[i].position.y-.72+(ch?.08:0);});
 fanSign.material.map=fanTex(10);$('fans').textContent=10;
 // camera
 if(sh.mower){const m=mower.position;camera.position.set(m.x+3,8,m.z-17);camera.lookAt(m.x-2.5,2.4,m.z);}
 else if(sh.match){const tx=clamp(B.x,-38,38),tz=clamp(B.z,-12,12);camera.position.set(tx*.7,25,-38+tz*.3);camera.lookAt(tx*.85,0,tz*.4);}
 else {camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));}
 camera.fov=50;camera.updateProjectionMatrix();renderer.render(scene,camera);
 // UI
 const used={c1:false,c2:false};for(const [id,a,b,txt] of CAPS){if(t>=a&&t<=b){const el=$(id);if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;}popAt(el,t,a,b);used[id]=true;}}for(const id in used)if(!used[id])$(id).style.opacity=0;
 {const c=CMTS.find(c=>t>=c[0]&&t<=c[1]);if(c){if($('cmt').dataset.k!=c[0]){$('cmt').dataset.k=c[0];$('cmav').textContent=c[2];$('cmav').style.background=c[3];$('cmnm').textContent=c[4]+' · 💬 comment';$('cmq').textContent=c[5];}popAt($('cmt'),t,c[0],c[1]);}else $('cmt').style.opacity=0;}
 {const on=popAt($('stamp'),t,T_VOTE,26.1,{inDur:.22});if(on)$('stamp').dataset.base='rotate(-5deg)';}
 popAt($('rule'),t,1.78,7.8);[...$('rule').querySelectorAll('.r')].forEach((r,i)=>popAt(r,t,[1.78,3.14,4.16,4.74][i],7.8));
 HEARTS.forEach((h,i)=>{const ph=((t-1.9)*.9+i/10)%1;const on=t>1.9&&t<7.8;h.style.opacity=on?(1-ph):0;h.style.left=(160+((i*137)%760))+'px';h.style.top=(1600-ph*360)+'px';h.style.transform=`scale(${.7+ph*.5})`;});
 {$('chip').style.top='1330px';popAt($('chip'),t,6.5,16.3);let v=48+Math.round(ease(clamp((t-6.8)/.7))*77);if(t>=15.2)v-=Math.round(ease(clamp((t-15.2)/.5))*25);$('chipv').textContent='🪙 '+v;$('chipd').textContent=(t>=15.2&&t<16.3)?'−25':'';}
 popAt($('score'),t,T_KO+.1,39.4);{const h=t>=G2?1:0,ko=t>=G1?1:0;$('scv').textContent=h+' - '+ko;}
 popAt($('pens'),t,39.6,45.75);$('pk').textContent=t>=T_SAVE?'❌':'⚪';$('ph').textContent=t>=T_WIN?'✅':'⚪';
 popAt($('goalp'),t,46.0,50.05);{const kk=ease(clamp((t-46.4)/.9));$('gfill').style.width=(kk*33.3)+'%';}
 const chs=[...$('choices').children];$('choices').style.opacity=t>=50.1&&t<=DUR+1?1:0;chs.forEach((c,i)=>popAt(c,t,[50.2,50.9,51.6][i],DUR+1));
 popAt($('topc'),t,51.9,DUR+1);popAt($('dec'),t,52.6,DUR+1);
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const p2=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,p2[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,p2[1])+'px';popAt(el,t,a,b);if(p2[2]>1)el.style.opacity=0;});
 let fl=0;for(const c of window.CUTS){if(c>0&&tr>=c&&tr<c+.12)fl=.5*(1-(tr-c)/.12);}$('flash').style.opacity=fl;
};
window.DUR=DUR;window.__T2={camera,renderer,scene,L:(u,v,h=0)=>v3(u,h,v)};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
