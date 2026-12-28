// ---------- timeline: design time = the voice take's time (line starts from the transcript)
const TD=[0,8.46,15.86,19.88,24.46,28.08,31.66,36.82,40.54,48.24,55.68,62.8];
const TR=window.FC_TR||TD,DUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD),toR=td=>pw(td,TD,TR);
const lerp=(a,b,k)=>a+(b-a)*k;
const SEATW=i=>SEATS[i].getWorldPosition(v3(0,0,0));
const T_TRL=13.58,T_EREN=15.86,T_QAR=17.56,T_VOTE=21.84,T_CARS=24.5,T_OUT=25.6,T_KO=27.28,G1=29.7,G2=35.5,G3=37.7,T_END=38.2,T_PEN=999,T_SAVE=999,T_WIN=999;
const SH=[
 {t0:0,t1:1.9,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:1.9,t1:8.46,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:8.46,t1:15.86,mower:true},
 {t0:15.86,t1:17.5,p:[v3(4,7,-PW/2+12),v3(2,7.5,-PW/2+11)],l:[v3(0,4.2,-PW/2-1),v3(0,4.4,-PW/2-1)]},
 {t0:17.5,t1:19.88,p:[v3(22,6,14),v3(23,6.5,15)],l:[v3(28,2.6,PW/2+2.4),v3(28,2.6,PW/2+2.4)]},
 {t0:19.88,t1:24.46,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:24.46,t1:27.28,p:[v3(36,11,-6),v3(24,12,-6)],l:[v3(30,2,-31),v3(6,2,-26)]},
 {t0:27.28,t1:31.66,match:1},{t0:31.66,t1:36.82,match:1},{t0:36.82,t1:40.54,match:1},
 {t0:40.54,t1:44.8,p:[v3(-14,16,-30),v3(-18,13,-26)],l:[v3(-20,0,-6),v3(-22,0,-4)]},
 {t0:44.8,t1:48.24,clubhouse:true},
 {t0:48.24,t1:55.68,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:55.68,t1:62.8,p:[v3(0,40,-70),v3(0,52,-92)],l:[v3(0,0,10),v3(0,0,12)]},
];
const CAPS=[['c1',.2,1.9,'Day 7:<br><b>Herberg FC</b> ⚽'],['c1',1.9,8.46,'From <b>your</b><br>last video'],['c1',8.46,13.5,'He asked <b>again</b> 🚌'],['c1',13.5,15.86,'<b>TEAM BUS 2.0</b> 🚜'],
 ['c1',15.86,17.5,'Our new<br><b>linesman</b> 🚩'],['c1',17.5,19.88,'<b>Two</b> ball boys ⚽'],['c1',19.88,24.46,'You <b>voted</b> 🗳️'],['c1',24.46,27.28,'<b>THE DECIDER</b> 🔥'],
 ['c1',27.28,29.7,'<b>KICKOFF!</b> ⚽'],['c1',29.7,31.66,'<b>0 - 1</b> 😬'],['c1',31.66,35.5,'Past <b>everyone...</b>'],['c1',35.5,36.82,'<b>0 - 2</b> 😩'],['c1',36.82,40.54,'<b>0 - 3.</b><br>Kola wins. 💔'],
 ['c1',40.54,44.8,"The truth?<br>We're <b>too weak</b>"],['c1',44.8,48.24,'A roof<br>that <b>leaks</b> 💧'],['c1',48.24,55.68,'Herberg FC<br><b>needs YOU</b> 🫵'],['c1',55.68,62.8,'What do we<br><b>invest in?</b>']];
const TAGS=[
 ['🚜 TEAM BUS 2.0','for goku master · 25 coins',()=>TRAILER.localToWorld(v3(0,4.4,0)),14.0,15.86],
 ['🚩 LINESMAN','eren yeager',()=>eren.getWorldPosition(v3(0,7.6,0)),16.1,17.5],
 ['⚽ BALL BOY','QARDO',()=>qardo.getWorldPosition(v3(0,5.6,0)),17.8,19.88],
 ['🚗 KOLA MOTORS','1 – 1 in the series',()=>CARS[0].localToWorld(v3(0,6.4,0)),25.0,27.28],
];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
const HEARTS=[...Array(10)].map(()=>{const d=document.createElement('div');d.className='heart';d.textContent='🪙';$('hearts').appendChild(d);return d;});
const CMTS=[[8.46,11.5,'🚌','#2f5fb5','goku master','can i be a bus driver?'],[19.9,21.8,'🚗','#c8102e','kenny','koala motors']];
window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),CMTS.map(c=>c[0]),[1.96,2.72,3.74,4.66,6.4,T_TRL,14.64,T_EREN,T_QAR,T_VOTE,T_CARS,41.0,49.5,51.58,52.9,54.32,57.58,58.56,59.7,60.7,61.3]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);window.BOOMS=[T_VOTE,G1,G2,G3].map(toR);
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inDur),ko=clamp((b-t)/outDur);const s=k<1?(k<.6?.55+.6*(k/.6):1.15-.15*((k-.6)/.4)):1;
 el.style.opacity=Math.min(k*2,ko,1);el.style.transform=(el.dataset.base||'')+` scale(${s})`;return 1;}
const proj=v=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const walk=(p,t,sp=8,amp=.5)=>{const {legs,arms}=p.userData;legs[0].rotation.z=Math.sin(t*sp)*amp;legs[1].rotation.z=-Math.sin(t*sp)*amp;arms[0].rotation.z=-Math.sin(t*sp)*amp;arms[1].rotation.z=Math.sin(t*sp)*amp;};
const still=p=>{const {legs,arms}=p.userData;legs.forEach(l=>{l.rotation.z=0;l.rotation.x=0;});arms.forEach(a=>{a.rotation.z=0;a.rotation.x=0;});};
const cheer=(p,t,i=0)=>{const up=Math.sin(t*7+i)>-.3;p.userData.arms.forEach((a,j)=>a.rotation.x=up?(j?-2.8:2.8):(j?-1.6:1.6));p.position.y+=Math.abs(Math.sin(t*7+i))*.7;};
const sit=(p,x,z)=>{still(p);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(x,-.25,z);p.rotation.set(0,Math.PI/2,0);};
const popS=(o,t,t0,s=1)=>{const kk=clamp((t-t0)/.5);o.visible=kk>0;if(kk>0)o.scale.setScalar(s*Math.max(.001,backOut(kk)));return kk;};
// ---------- the decider: ball keyframes [t, x, z, y, arc, jump]
const KF=[[0,0,0,0],[T_KO,0,0,0],[27.9,0,0,0],[29.0,-22,3,0],[29.7,-37.4,1,1.4,1],[30.2,-38.6,1.3,0],[31.66,-38.6,1.3,0],
 [31.66,0,-2,0,0,1],[32.6,-10,-6,0],[33.5,-18,2,0],[34.6,-28,-3,0],[35.4,-37.4,-2,2,.8],[35.9,-38.6,-2,0],[36.82,-38.6,-2,0],
 [36.82,-12,6,0,0,1],[37.0,-12,6,0],[37.7,-37.4,0,4.5,1.8],[38.2,-38.6,0,0],[99,-38.6,0,0]];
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
 BILLS.forEach(b=>{const {x,z,d,r}=b.userData;const tt=(t<48.24?t-2.0:t-50.0)-d;b.visible=tt>0&&(t<8.46||(t>=48.24&&t<55.68));if(!b.visible)return;const y=Math.max(.25+(r%5)*.09,26-tt*9);b.material=M.gold;b.scale.setScalar(1);b.position.set(x*.5,y,PW/2+4+((z+20)%14));b.rotation.set(y>.5?tt*3+r:0,r,y>.5?tt*2:0);});
 // the team bus 2.0
 {const drv=true;goku.visible=true;king.visible=false;busSign.visible=busSign2.visible=true;goku.userData.arms.forEach(a=>{a.rotation.z=-1.1;a.rotation.x=0;});
  mower.visible=t<24.46||t>=48.24;const mx=sh.mower?lerp(-28,4,(t-8.46)/7.4):-20+((t*3.4)%44);mower.position.set(mx,0,-14);mower.rotation.y=0;popS(TRAILER,t,T_TRL);
  TPASS.forEach((p,i)=>{p.userData.arms.forEach((a,j)=>a.rotation.x=(t>T_TRL+.4&&Math.sin(t*6+i)>0)?(j?-2.6:2.6):0);});}
 kingStand.visible=true;kingStand.position.set(-22,0,PW/2+3);kingStand.rotation.y=0;
 const B0=ballAt(t);const match=t>=T_KO,pens=t>=T_PEN;
 if(t>=40.54){LINE7.forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.position.set(-33+i*5.1,0,-6);p.rotation.set(0,Math.PI/2,0);p.userData.head.rotation.set(0,0,-.5);p.userData.arms.forEach(a=>a.rotation.x=0);});KOLA.forEach(p=>p.visible=false);ref.visible=false;ball.position.set(-3,.55,-16);}
 else if(!match){LINE7.forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.position.set(-33+i*5.1,0,-6);p.rotation.set(0,Math.PI/2,0);p.userData.head.rotation.set(0,Math.sin(t*1.1+i)*.25,0);});ball.position.set(-3,.55,-16);}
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
 ref.visible=match&&t<40.54;if(ref.visible){ref.scale.setScalar(1);still(ref);ref.rotation.set(0,Math.PI/2,0);if(!pens){ref.position.set(B.x*.7+3,0,clamp(B.z+10,-18,20));walk(ref,t,6,.3);}else ref.position.set(t<42.4?-22:22,0,9);}
 // Kola Motors arrive by car
 CARS.forEach((c,i)=>{const kk=ease(clamp((t-T_CARS-i*.35)/1.8));c.visible=t>=T_CARS-.1&&t<T_KO;c.position.set(lerp(92+i*12,12-i*15,kk),0,-31+i*.5);c.rotation.y=Math.PI;});
 KOLA.forEach((p,i)=>{still(p);p.position.y=0;p.rotation.set(0,Math.PI,0);p.userData.head.rotation.set(0,0,0);const h=p.userData.home;p.visible=t>=T_OUT&&t<40.54;if(!p.visible)return;
  if(!match){const st=[i%2?-3:12,-29];const kk=clamp((t-T_OUT-i*.1)/1.1);p.position.set(lerp(st[0],h[0],kk),0,lerp(st[1],h[1],kk));if(kk<1){p.rotation.y=-Math.atan2(h[1]-st[1],h[0]-st[0]);walk(p,t,9,.6);}return;}
  let x=h[0],z=h[1];if(!pens){if(i){x+=(B.x-h[0])*.18;z+=(B.z-h[1])*.18;}else z=clamp(B.z*.3,-4,4);walk(p,t,7,.35);}else{x=h[0]*.3+8;z=h[1]*.4+12;}p.position.set(x,0,z);});
 if(match&&t<40.54){[...HOME.keys()].forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.rotation.set(0,0,0);p.userData.head.rotation.set(0,0,0);const h=HOME.get(p);let x=h[0],z=h[1];
   if(!pens){if(p!==raph){x+=(B.x-h[0])*.16;z+=(B.z-h[1])*.16;}else z=clamp(B.z*.3,-4,4);walk(p,t,7,.35);}else if(p!==raph&&p!==milan){x=h[0]*.3-8;z=h[1]*.4+12;}p.position.set(x,0,z);});
  {const nine=KOLA[6];
   if(t>=27.9&&t<29.05){nine.position.set(B.x+1.3,0,B.z-.2);walk(nine,t,11,.7);}
   if(t>=31.66&&t<34.65){nine.position.set(B.x+1.3,0,B.z-.2);walk(nine,t,12,.8);}
   if(t>=36.82&&t<37.1){nine.position.set(-10.6,0,6.2);nine.userData.legs[0].rotation.z=-1.1;}
   if(t>=29.2&&t<31.66){const dk=ease(clamp((t-29.2)/.35));raph.position.set(-33,.6*dk,-1+3*dk);raph.rotation.x=1.25*dk;}
   if(t>=34.9&&t<36.82){const dk=ease(clamp((t-34.9)/.35));raph.position.set(-33,.6*dk,1-3*dk);raph.rotation.x=-1.25*dk;}
   if(t>=37.2&&t<38.2){const dk=ease(clamp((t-37.2)/.35));raph.position.set(-33,1.2*dk,0);raph.userData.arms.forEach((a,j)=>a.rotation.x=(j?-2.8:2.8)*dk);}
   if(t>=33.4&&t<36.82){const dk=ease(clamp((t-33.4)/.4));maxx.position.set(-20,.3,-2);maxx.rotation.set(0,0,-1.5*dk);}// tripped in a hole
   if((t>=G1&&t<31.66)||(t>=G2&&t<36.82)||t>=G3)KOLA.forEach((p,i)=>{if(i)cheer(p,t,i);});
   if(t>=T_END)[...HOME.keys()].forEach(p=>{still(p);p.position.y=0;p.userData.head.rotation.z=-.5;});}}
 if(B0)ball.position.set(B.x,.55+B.y,B.z);
 // the stand
 OGS.forEach(({i,p})=>{p.visible=true;p.scale.setScalar(1);SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold;});ardaPlate.visible=punzPlate.visible=true;ardaPlate.scale.setScalar(1);punzPlate.scale.setScalar(1);
 [3,6].forEach(i=>SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold);
 [...NEWSEATS,DSEAT,FPSEAT].forEach(({p,f})=>{p.visible=f.visible=true;p.scale.setScalar(1);f.scale.setScalar(.38);});Object.values(FANS).forEach(f=>{f.visible=true;f.scale.setScalar(.38);});
 const allF=[...Object.entries(FANS).map(([i,f])=>[+i,f]),...NEWSEATS.map(s=>[s.i,s.f]),[11,DSEAT.f],[12,FPSEAT.f]];
 allF.forEach(([i,f],n)=>{const sad=t>=G1&&t<48.24;const ch=!sad&&((!match&&Math.sin(t*5+n*1.7)>.2)||(t>=48.24&&Math.sin(t*5+n*1.7)>-.2));f.userData.head.rotation.z=sad?-.45:0;f.userData.arms.forEach((a,j)=>{a.rotation.x=ch?(j?-2.7:2.7):0;});f.position.y=SEATS[i].position.y-.72+(ch?.08:0);});
 fanSign.material.map=fanTex(10);$('fans').textContent=10;
 // camera
 if(sh.clubhouse){const c=CH.localToWorld(v3(-6+4*k,17,27));camera.position.copy(c);camera.lookAt(CH.localToWorld(v3(1,7.5,0)));}
 else if(sh.mower){const m=mower.position;camera.position.set(m.x+3,8,m.z-17);camera.lookAt(m.x-2.5,2.4,m.z);}
 else if(sh.match){const tx=clamp(B.x,-38,38),tz=clamp(B.z,-12,12);camera.position.set(tx*.7,25,-38+tz*.3);camera.lookAt(tx*.85,0,tz*.4);}
 else {camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));}
 camera.fov=50;camera.updateProjectionMatrix();renderer.render(scene,camera);
 // UI
 const used={c1:false,c2:false};for(const [id,a,b,txt] of CAPS){if(t>=a&&t<=b){const el=$(id);if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;}popAt(el,t,a,b);used[id]=true;}}for(const id in used)if(!used[id])$(id).style.opacity=0;
 {const c=CMTS.find(c=>t>=c[0]&&t<=c[1]);if(c){if($('cmt').dataset.k!=c[0]){$('cmt').dataset.k=c[0];$('cmav').textContent=c[2];$('cmav').style.background=c[3];$('cmnm').textContent=c[4]+' · 💬 comment';$('cmq').textContent=c[5];}popAt($('cmt'),t,c[0],c[1]);}else $('cmt').style.opacity=0;}
 {const on=popAt($('stamp'),t,T_VOTE,26.1,{inDur:.22});if(on)$('stamp').dataset.base='rotate(-5deg)';}
 popAt($('rule'),t,1.96,8.3);[...$('rule').querySelectorAll('.r')].forEach((r,i)=>popAt(r,t,[1.96,2.72,3.74,4.66][i],8.3));
 HEARTS.forEach((h,i)=>{const ph=((t-2.0)*.9+i/10)%1;const on=(t>2.0&&t<8.3)||(t>51.5&&t<55.6);h.style.opacity=on?(1-ph):0;h.style.left=(160+((i*137)%760))+'px';h.style.top=(1600-ph*360)+'px';h.style.transform=`scale(${.7+ph*.5})`;});
 {$('chip').style.top='1330px';popAt($('chip'),t,6.1,15.8);let v=48+Math.round(ease(clamp((t-6.4)/.7))*77);if(t>=14.64)v-=Math.round(ease(clamp((t-14.64)/.5))*25);$('chipv').textContent='🪙 '+v;$('chipd').textContent=(t>=14.64&&t<15.8)?'−25':'';}
 popAt($('score'),t,T_KO+.1,40.4);{const ko=(t>=G1?1:0)+(t>=G2?1:0)+(t>=G3?1:0);$('scv').textContent='0 - '+ko;}
 $('pens').style.opacity=0;popAt($('weak'),t,41.0,48.1);[...$('weak').querySelectorAll('.b')].forEach((b,i)=>{b.style.transform=`scaleX(${ease(clamp((t-41.3-Math.floor(i/2)*.5)/.6))})`;});popAt($('inv'),t,49.5,55.6);
 $('goalp').style.opacity=0;
 const chs=[...$('choices').children];$('choices').style.opacity=t>=57.4&&t<=DUR+1?1:0;chs.forEach((c,i)=>popAt(c,t,[57.58,58.56,59.7][i],DUR+1));
 popAt($('topc'),t,60.7,DUR+1);popAt($('dec'),t,61.3,DUR+1);
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const p2=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,p2[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,p2[1])+'px';popAt(el,t,a,b);if(p2[2]>1)el.style.opacity=0;});
 let fl=0;for(const c of window.CUTS){if(c>0&&tr>=c&&tr<c+.12)fl=.5*(1-(tr-c)/.12);}$('flash').style.opacity=fl;
};
window.DUR=DUR;window.__T2={camera,renderer,scene,L:(u,v,h=0)=>v3(u,h,v)};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
