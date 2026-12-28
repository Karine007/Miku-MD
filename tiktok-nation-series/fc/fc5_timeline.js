// ---------- timeline: design time = the voice take's time (line starts from the transcript)
const TD=[0,6.16,8.68,13.44,19.18,23.96,28.16,33.48,39.14,45.02,51.0,60.2];
const TR=window.FC_TR||TD,DUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD),toR=td=>pw(td,TD,TR);
const lerp=(a,b,k)=>a+(b-a)*k;
const SEATW=i=>SEATS[i].getWorldPosition(v3(0,0,0));
const T_NETS=18.06,T_SHOT=19.7,T_IN=20.62,T_GAB=23.96,T_DOTO=26.3,T_GOKU=28.3,T_BUS=31.68,T_BURG=43.2,T_MORT=45.02,T_FP=47.6;
const SH=[
 {t0:0,t1:2.2,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:2.2,t1:8.68,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:8.68,t1:13.44,p:[v3(-20,30,-52),v3(-10,26,-46)],l:[v3(-30,2,10),v3(-26,3,12)]},
 {t0:13.44,t1:19.18,p:[v3(-PL/2+16,9,15),v3(-PL/2+12,8,12)],l:[v3(-PL/2-1,3.6,0),v3(-PL/2-1,3.6,0)]},
 {t0:19.18,t1:23.96,p:[v3(20,10,22),v3(23,9,24)],l:[v3(28,3,1),v3(32,3,1)]},
 {t0:23.96,t1:26.3,p:[v3(-1,9,-31),v3(-3,9.5,-30)],l:[v3(-4,4.2,-13),v3(-4,4.4,-13)]},
 {t0:26.3,t1:28.16,p:[v3(7,9,-31),v3(5,9.5,-30)],l:[v3(4,4.2,-13),v3(4,4.4,-13)]},
 {t0:28.16,t1:33.48,mower:true},
 {t0:33.48,t1:39.14,p:[v3(38,8,16),v3(40,7.5,18)],l:[v3(33,3,30),v3(33,3,30)]},
 {t0:39.14,t1:45.02,p:[v3(30,9,10),v3(36,4.5,20)],l:[v3(40,2,27),v3(40,1.8,27)]},
 {t0:45.02,t1:51.0,stand:true},
 {t0:51.0,t1:60.2,p:[v3(0,40,-70),v3(0,52,-92)],l:[v3(0,0,10),v3(0,0,12)]},
];
const CAPS=[['c1',.2,2.2,'Day 5:<br><b>Herberg FC</b> ⚽'],['c1',2.2,6.16,'From <b>your</b><br>last video'],['c1',6.16,8.68,'The club<br><b>fund</b> 🪙'],['c1',8.68,13.44,'You <b>voted</b> 🗳️'],
 ['c1',13.44,18.0,'What can we<br><b>afford?</b>'],['c1',18.0,19.18,'<b>REAL NETS!</b> 🥅'],['c1',19.18,20.6,'Milan <b>tests</b><br>them...'],['c1',20.6,23.96,'It <b>stays in!</b> 🥅'],
 ['c1',23.96,28.16,'New <b>signings</b> ✍️'],['c1',28.16,31.6,'Our <b>bus driver</b> 🚌'],['c1',31.6,33.48,"...it's a<br><b>lawn mower</b>"],['c1',33.48,39.14,'Tacos sold:<br><b>zero</b> 🌮'],
 ['c1',39.14,42.9,'A <b>hamburger</b><br>stand? 🍔'],['c1',42.9,45.02,'A <b>VERY</b> small<br>one 🤏'],['c1',45.02,51.0,'Hi <b>Mort!</b> 👋'],['c1',51.0,53.9,'<b>0 coins</b> left'],['c1',53.9,60.2,'Who do we<br><b>play next?</b>']];
const TAGS=[
 ['<span class="no">#29</span>LEFT WING','Gabriel',()=>gab.getWorldPosition(v3(0,7.6,0)),24.2,26.3],
 ['<span class="no">#22</span>LEFT BACK','DOTOSWIRL',()=>doto.getWorldPosition(v3(0,7.6,0)),26.5,28.16],
 ['🚌 BUS DRIVER','goku master',()=>goku.getWorldPosition(v3(0,3.2,0)),29.0,31.6],
 ['🍔 BURGER CHEF','JUST MIXO',()=>BURG.localToWorld(v3(0,5.4,0)),43.6,45.02],
 ['👋 THAT\'S ME!','mort',()=>SEATW(8).add(v3(0,3.6,0)),45.3,47.5],
 ['💺 TOOK A SEAT','footballplayer · supports small creators',()=>SEATW(12).add(v3(0,3.6,0)),47.8,51.0],
];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
const HEARTS=[...Array(10)].map(()=>{const d=document.createElement('div');d.className='heart';d.textContent='🪙';$('hearts').appendChild(d);return d;});
const CMTS=[[9.5,13.3,'🦺','#1d232b','kenny','fix the goals'],[33.48,36.2,'🌮','#5f646b','Online_Stranger','how many tacos have we sold?'],[39.14,42.3,'🍔','#d63a3a','JUST MIXO','can I get a hamburger stand me as worker']];
window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),CMTS.map(c=>c[0]),[2.2,2.62,3.52,4.54,6.7,10.92,12.44,13.6,15.9,17.2,T_NETS,T_IN,T_BUS,36.3,42.3,T_BURG,T_FP,52.2,54.18,55.32,56.18,57.4,58.4]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);window.BOOMS=[12.44,T_NETS,T_IN,36.3].map(toR);
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inDur),ko=clamp((b-t)/outDur);const s=k<1?(k<.6?.55+.6*(k/.6):1.15-.15*((k-.6)/.4)):1;
 el.style.opacity=Math.min(k*2,ko,1);el.style.transform=(el.dataset.base||'')+` scale(${s})`;return 1;}
const proj=v=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const walk=(p,t,sp=8,amp=.5)=>{const {legs,arms}=p.userData;legs[0].rotation.z=Math.sin(t*sp)*amp;legs[1].rotation.z=-Math.sin(t*sp)*amp;arms[0].rotation.z=-Math.sin(t*sp)*amp;arms[1].rotation.z=Math.sin(t*sp)*amp;};
const still=p=>{const {legs,arms}=p.userData;legs.forEach(l=>{l.rotation.z=0;l.rotation.x=0;});arms.forEach(a=>{a.rotation.z=0;a.rotation.x=0;});};
const sit=(p,x,z)=>{still(p);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(x,-.25,z);p.rotation.set(0,Math.PI/2,0);};
const popS=(o,t,t0,s=1)=>{const kk=clamp((t-t0)/.5);o.visible=kk>0;if(kk>0)o.scale.setScalar(s*Math.max(.001,backOut(kk)));return kk;};
const LINE5=[extras[0],extras[1],chef,aeth,devin,rda,aqq,frinz,equi,milan,raph];
const FANTEX={};function fanTex(n){if(!FANTEX[n])FANTEX[n]=textTex(n+(n==1?' FAN':' FANS'),'#ffffff',n?'#1f8a4c':'#d63a3a',1024,Math.round(1024*2.2/7),Math.round(1024*2.2/7*.55));return FANTEX[n];}

window.setTime=function(tr){const t=toD(tr);const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];const k=ease(clamp((t-sh.t0)/(sh.t1-sh.t0)));
 // the stadium as Day 4 left it
 LAMPS[1].material.emissiveIntensity=(Math.sin(t*23)>.3&&Math.sin(t*7.1)>-.2)?1.4:0;
 GULLS.forEach((g,i)=>{const a=t*.35+i*1.3;g.position.set(Math.cos(a)*(50+i*8),34+i*3+Math.sin(t+i)*2,Math.sin(a)*(36+i*5));g.rotation.y=-a;});
 seagull.position.y=2.3+Math.abs(Math.sin(t*3))*.12;seagull.rotation.y=-Math.PI/2+Math.sin(t*.7)*.5;
 trophy.visible=false;SPARK.forEach(s=>s.visible=false);SPARK2.forEach(s=>s.visible=false);patch.visible=false;NS.visible=false;TACO.visible=false;PUFF.forEach(p=>p.visible=false);CARS.forEach(c=>c.visible=false);
 DRIPS.forEach((d,i)=>{const ph=((t*.9+i/4)%1);d.position.set(1.2,8-ph*7,6);d.visible=ph<.95;});bucket.visible=true;
 DIRTM.forEach(m=>{m.visible=true;m.scale.setScalar(1);});PUD.forEach((p,i)=>{p.visible=true;p.scale.setScalar(1+Math.sin(t*2+i)*.03);});
 HOLEM.forEach((m,i)=>{m.visible=i!==0&&i!==2;m.scale.setScalar(1);});FIXED.forEach(d=>{d.visible=true;d.scale.setScalar(1);});BENCH.visible=true;BENCH.scale.setScalar(1);
 // coins rain on the stand
 BILLS.forEach(b=>{const {x,z,d,r}=b.userData;const tt=t-2.3-d;b.visible=tt>0&&t<8.68;if(!b.visible)return;const y=Math.max(.25+(r%5)*.09,26-tt*9);b.material=M.gold;b.scale.setScalar(1);
  b.position.set(x*.5,y,PW/2+4+((z+20)%14));b.rotation.set(y>.5?tt*3+r:0,r,y>.5?tt*2:0);});
 // the nets arrive
 {const kk=clamp((t-T_NETS)/.45);NETL.visible=NETR.visible=kk>0;NETL.scale.setScalar(Math.max(.001,backOut(kk)));NETR.scale.setScalar(Math.max(.001,backOut(kk)));goalL.rotation.x=.12*(1-ease(clamp((t-T_NETS+.3)/.5)));NONET.forEach(o=>o.visible=t<T_NETS);
  SPARK2.forEach((sp,i)=>{const ph=clamp((t-T_NETS)/1.3);const on=ph>0&&ph<1;sp.visible=on;if(on){const gx=i%2?PL/2+2:-PL/2-2;sp.position.set(gx+Math.cos(i)*3*ph,2+ph*7,Math.sin(i*1.7)*6*ph);sp.scale.setScalar(1.2*(1-ph)+.2);sp.rotation.set(t*3,t*2,0);}});}
 // squad
 LINE5.forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.position.set(-27+i*5.4,0,-6);p.rotation.set(0,Math.PI/2,0);p.userData.head.rotation.set(0,Math.sin(t*1.1+i)*.25,0);});
 sit(keeper,15.5,PW/2+4.3);sit(extras[2],21,PW/2+4.3);
 // Milan tests the nets
 if(t>=19.18&&t<23.96){const kk=clamp((t-19.18)/(T_SHOT-19.18));milan.position.set(lerp(20,27,kk),0,.5);milan.rotation.set(0,0,0);if(t<T_SHOT)walk(milan,t,10,.6);else{milan.userData.legs[0].rotation.z=t<T_SHOT+.3?-1:0;}
  if(t>=T_IN+.4){milan.userData.arms.forEach((a,j)=>a.rotation.x=Math.sin(t*7)>-.3?(j?-2.8:2.8):(j?-1.6:1.6));milan.position.y=Math.abs(Math.sin(t*7))*.6;}
  let b;if(t<T_SHOT)b=v3(milan.position.x+1.3,.55,.6);else if(t<T_IN){const s=clamp((t-T_SHOT)/(T_IN-T_SHOT));b=v3(lerp(28.3,38.6,s),.55+4*2.2*s*(1-s),lerp(.6,1.5,s));}else{const s=t-T_IN;b=v3(38.6-Math.min(.6,s*.8),.55+Math.abs(Math.sin(s*7))*Math.exp(-s*3)*1.2,1.5);}
  ball.position.copy(b);}else ball.position.set(-3,.55,-16);
 popS(gab,t,T_GAB);if(gab.visible){still(gab);gab.position.set(-4,0,-13);gab.rotation.set(0,Math.PI/2,0);if(t>T_GAB+.4&&t<T_GAB+1.6)gab.userData.arms.forEach((a,j)=>a.rotation.x=j?-2.6:2.6);}
 popS(doto,t,T_DOTO);if(doto.visible){still(doto);doto.position.set(4,0,-13);doto.rotation.set(0,Math.PI/2,0);if(t>T_DOTO+.4&&t<T_DOTO+1.6)doto.userData.arms.forEach((a,j)=>a.rotation.x=j?-2.6:2.6);}
 // the "team bus": Goku Master takes over the King's mower
 {const drv=t>=T_GOKU;goku.visible=drv;king.visible=!drv;busSign.visible=busSign2.visible=t>=T_BUS;
  const mx=sh.mower?lerp(-24,6,(t-28.16)/5.32):-20+((t*3.4)%44);mower.position.set(mx,0,-14);mower.rotation.y=0;mower.visible=true;
  king.userData.arms.forEach(a=>a.rotation.z=-1.1);king.userData.head.rotation.y=Math.sin(t*1.5)*.3;if(drv){goku.userData.arms.forEach(a=>{a.rotation.z=-1.1;a.rotation.x=0;});goku.userData.head.rotation.y=Math.sin(t*1.5)*.3;if(t>T_BUS&&t<T_BUS+1.4)goku.userData.arms[1].rotation.x=-2.6;}}
 kingStand.visible=true;
 if(sh.mower){kingStand.position.set(mower.position.x-6,0,-19);kingStand.rotation.y=0;kingStand.userData.arms[1].rotation.x=t>30.7?-2.4:0;}else{kingStand.position.set(-22,0,PW/2+3);kingStand.rotation.y=0;kingStand.userData.arms[1].rotation.x=0;}
 // staff; Online_Stranger looks at where his taco stand used to be
 shane.visible=true;shane.scale.setScalar(1);still(shane);shane.rotation.y=Math.PI/2;shane.position.set(-8,0,PW/2+2.6);
 idc.visible=true;idc.scale.setScalar(.7);still(idc);idc.rotation.y=Math.PI/2;idc.position.set(30,0,PW/2+2.4);
 kenny.visible=true;kenny.scale.setScalar(1);still(kenny);kenny.rotation.y=Math.PI/2;kenny.position.set(-31,0,PW/2+5);kenny.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);
 if(t>=T_NETS&&t<19.18)kenny.userData.arms.forEach((a,j)=>a.rotation.x=j?-2.7:2.7);
 ref.visible=t>=33.48&&t<39.14;if(ref.visible){ref.scale.setScalar(1);still(ref);ref.position.set(33,0,30);ref.rotation.set(0,Math.PI/2,0);if(t>36.3){ref.userData.arms.forEach((a,j)=>{a.rotation.x=j?-1.2:1.2;a.rotation.z=-.6;});ref.userData.head.rotation.z=-.4;}else ref.userData.head.rotation.z=0;}
 striker.position.set(8,Math.abs(Math.sin(t*5))*.6,20);striker.rotation.y=Math.PI/2;striker.userData.tl.rotation.z=Math.sin(t*12)*.4;sash.visible=sash2.visible=true;
 KOLA.forEach(p=>p.visible=false);
 // the very small hamburger stand
 popS(BURG,t,T_BURG);if(BURG.visible){mixo.userData.arms[0].rotation.x=Math.sin(t*6)*.6;burger.rotation.y=t*1.5;}
 // stand: everyone so far + footballplayer; mort waves
 OGS.forEach(({i,p})=>{p.visible=true;p.scale.setScalar(1);SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold;});ardaPlate.visible=punzPlate.visible=true;ardaPlate.scale.setScalar(1);punzPlate.scale.setScalar(1);
 [3,6].forEach(i=>SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold);
 [...NEWSEATS,DSEAT].forEach(({p,f})=>{p.visible=f.visible=true;p.scale.setScalar(1);f.scale.setScalar(.38);});Object.values(FANS).forEach(f=>{f.visible=true;f.scale.setScalar(.38);});
 popS(FPSEAT.p,t,T_FP);popS(FPSEAT.f,t,T_FP+.15,.38);
 const allF=[...Object.entries(FANS).map(([i,f])=>[+i,f]),...NEWSEATS.map(s=>[s.i,s.f]),[11,DSEAT.f],[12,FPSEAT.f]];
 allF.forEach(([i,f],n)=>{if(!f.visible)return;let ch=Math.sin(t*5+n*1.7)>.2||(t>=T_IN&&t<23.96);f.userData.arms.forEach((a,j)=>{a.rotation.x=ch?(j?-2.7:2.7):0;});f.position.y=SEATS[i].position.y-.72+(ch?.08:0);});
 {const mort=NEWSEATS[1].f;if(t>=T_MORT&&t<51.0){mort.userData.arms[1].rotation.x=-2.8;mort.userData.arms[1].rotation.y=0;mort.userData.arms[1].rotation.z=Math.sin(t*12)*.5;mort.position.y=SEATS[8].position.y-.72+Math.abs(Math.sin(t*6))*.25;}else mort.userData.arms[1].rotation.z=0;}
 const nf=9+(t>=T_FP+.15?1:0);fanSign.material.map=fanTex(nf);$('fans').textContent=nf;
 // camera
 if(sh.mower){const m=mower.position;camera.position.set(m.x+6,7.5,m.z-15);camera.lookAt(m.x,2.5,m.z);}
 else if(sh.stand){const a=SEATW(8),b2=SEATW(12);const kk=ease(clamp((t-47.0)/1.2));const s=a.clone().lerp(b2,kk);camera.position.set(s.x-9,s.y+5,s.z-13);camera.lookAt(s.x,s.y+1,s.z);}
 else {camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));}
 camera.fov=50;camera.updateProjectionMatrix();renderer.render(scene,camera);
 // UI
 const used={c1:false,c2:false};for(const [id,a,b,txt] of CAPS){if(t>=a&&t<=b){const el=$(id);if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;}popAt(el,t,a,b);used[id]=true;}}for(const id in used)if(!used[id])$(id).style.opacity=0;
 {const c=CMTS.find(c=>t>=c[0]&&t<=c[1]);if(c){if($('cmt').dataset.k!=c[0]){$('cmt').dataset.k=c[0];$('cmav').textContent=c[2];$('cmav').style.background=c[3];$('cmnm').textContent=c[4]+' · 💬 comment';$('cmq').textContent=c[5];}popAt($('cmt'),t,c[0],c[1]);}else $('cmt').style.opacity=0;}
 popAt($('cmt2'),t,10.92,13.3);{const on=popAt($('stamp'),t,12.44,13.4,{inDur:.22});if(on)$('stamp').dataset.base='rotate(-6deg)';}
 popAt($('rule'),t,2.2,6.1);[...$('rule').querySelectorAll('.r')].forEach((r,i)=>popAt(r,t,[2.2,2.62,3.52,4.54][i],6.1));
 HEARTS.forEach((h,i)=>{const ph=((t-2.3)*.9+i/10)%1;const on=t>2.3&&t<6.1;h.style.opacity=on?(1-ph):0;h.style.left=(160+((i*137)%760))+'px';h.style.top=(1600-ph*360)+'px';h.style.transform=`scale(${.7+ph*.5})`;});
 popAt($('fund'),t,6.3,8.6);{const n=93+Math.round(ease(clamp((t-6.7)/.8))*75);$('fundv').textContent='🪙 '+n.toLocaleString('en-US');}
 {popAt($('price'),t,13.6,17.9);$('price').className=t>=14.9?'panel no':'panel';popAt($('price2'),t,15.9,17.9);}
 popAt($('zero'),t,36.3,39.0,{inDur:.22});
 {const a0=16.4,b0=19.1,a1=41.4,b1=45.0;$('chip').style.top=t<30?'1330px':'1330px';const on=popAt($('chip'),t,t<30?a0:a1,t<30?b0:b1);
  let v=168;if(t>=17.2)v-=Math.round(ease(clamp((t-17.2)/.6))*150);if(t>=42.3)v-=Math.round(ease(clamp((t-42.3)/.6))*18);$('chipv').textContent='🪙 '+v.toLocaleString('en-US');
  $('chipd').textContent=(t>=17.2&&t<18.4)?'−150':((t>=42.3&&t<43.5)?'−18':'');}
 popAt($('goalp'),t,51.4,53.85);$('gfill').style.width='0%';
 const ch=[...$('choices').children];$('choices').style.opacity=t>=53.95&&t<=DUR+1?1:0;ch.forEach((c,i)=>popAt(c,t,[54.18,55.32,56.18][i],DUR+1));
 popAt($('topc'),t,57.4,DUR+1);popAt($('dec'),t,58.4,DUR+1);
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const pp=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,pp[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,pp[1])+'px';popAt(el,t,a,b);if(pp[2]>1)el.style.opacity=0;});
 let fl=0;for(const c of window.CUTS){if(c>0&&tr>=c&&tr<c+.12)fl=.5*(1-(tr-c)/.12);}$('flash').style.opacity=fl;
};
window.DUR=DUR;window.__T2={camera,renderer,scene,L:(u,v,h=0)=>v3(u,h,v)};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
