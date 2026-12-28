// ---------- timeline: design time = the voice take's time (line starts from the transcript)
const TD=[0,5.24,10.34,16.38,22.86,26.98,31.56,39.04,46.04,51.08,53.38,58.52,61.92,70.6];
const TR=window.FC_TR||TD,DUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD),toR=td=>pw(td,TD,TR);
const lerp=(a,b,k)=>a+(b-a)*k;
const SEATW=i=>SEATS[i].getWorldPosition(v3(0,0,0));
const T_FIX=[20.6,21.2],T_BENCH=25.3,T_SIT=27.3,T_RAPH=29.3,T_RDA=31.56,T_FRZ=35.22,T_KEN=39.04,T_DSEAT=44.62,T_KO=46.5,G1=49.6,G2=52.5,T_SAVE=57.3,G3=60.6;
const SH=[
 {t0:0,t1:5.24,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:5.24,t1:10.34,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:10.34,t1:16.38,p:[v3(-62,13,10),v3(-56,15,-4)],l:[v3(0,5,0),v3(0,6,0)]},
 {t0:16.38,t1:22.86,p:[v3(-15,62,-14),v3(-15,54,-10)],l:[v3(-15,0,-2),v3(-15,0,-2)]},
 {t0:22.86,t1:31.56,p:[v3(4,9,4),v3(8,8,8)],l:[v3(17,3,PW/2+3),v3(15,3,PW/2+2)]},
 {t0:31.56,t1:35.22,p:[v3(-1,9,-31),v3(-3,9.5,-30)],l:[v3(-4,4.2,-13),v3(-4,4.4,-13)]},
 {t0:35.22,t1:39.04,p:[v3(7,9,-31),v3(5,9.5,-30)],l:[v3(4,4.2,-13),v3(4,4.4,-13)]},
 {t0:39.04,t1:41.3,p:[v3(-25,7,14),v3(-27,7.5,15)],l:[v3(-31,4,PW/2+5),v3(-31,4,PW/2+5)]},
 {t0:41.3,t1:46.04,dseat:true},
 {t0:46.04,t1:51.08,match:1},{t0:51.08,t1:53.38,match:1},{t0:53.38,t1:58.52,match:1},{t0:58.52,t1:61.92,match:1},
 {t0:61.92,t1:70.6,p:[v3(0,40,-70),v3(0,52,-92)],l:[v3(0,0,10),v3(0,0,12)]},
];
const CAPS=[['c1',.2,5.24,'Day 4: the coins<br>are <b>real</b> 🪙'],['c1',5.24,10.34,'From <b>your</b><br>last video'],['c1',10.34,13.8,'The club<br><b>fund</b>'],['c1',13.8,16.38,'Sorry <b>Alex</b> 😅'],
 ['c1',16.38,22.86,'Fix the<br><b>holes!</b> 🕳️'],['c1',22.86,26.98,'A <b>subs bench</b> 🪑'],['c1',26.98,31.56,'New<br><b>goalkeeper!</b> 🧤'],
 ['c1',31.56,35.22,'New <b>signing</b> ✍️'],['c1',35.22,39.04,'Number<br><b>99!</b> 👑'],['c1',39.04,41.3,'<b>Security</b> 🦺'],['c1',41.3,46.04,"Where's my<br><b>house?</b> 🏠"],
 ['c1',46.04,50.0,'The <b>rematch!</b> ⚽'],['c1',50.0,51.08,'<b>Again?!</b> 😩'],['c1',51.08,53.38,'<b>FRINZ!</b><br>1 - 1 ⚽'],['c1',53.38,55.9,'Last<br><b>minute...</b>'],
 ['c1',55.9,57.3,"But it's<br><b>FIXED!</b> ✅"],['c1',57.3,58.52,'<b>SAVED!</b> 🧤'],['c1',58.52,60.6,'Counter<br><b>attack...</b>'],['c1',60.6,61.92,'<b>WE WIN!</b><br>2 - 1 🏆'],
 ['c1',61.92,70.6,'What do we<br><b>fix next?</b>']];
const TAGS=[
 ['🪑 SUBS BENCH','asked by Online_Stranger',()=>BENCH.localToWorld(v3(0,7.4,0)),25.6,26.98],
 ['<span class="no">#1</span>GOALKEEPER','RY#$U · raphaelryeku',()=>raph.getWorldPosition(v3(0,7.6,0)),29.5,31.56],
 ['<span class="no">#33</span>DEF. MIDFIELD','RDA',()=>rda.getWorldPosition(v3(0,7.6,0)),31.8,35.22],
 ['<span class="no">#99</span>STAR PLAYER','frinz · followed + liked + shared',()=>frinz.getWorldPosition(v3(0,8.4,0)),35.5,39.04],
 ['🦺 SECURITY','kenny',()=>kenny.getWorldPosition(v3(0,7.6,0)),39.3,41.3],
 ['💺 TOOK A SEAT','D',()=>SEATW(11).add(v3(0,3.6,0)),44.9,46.04],
];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
const HEARTS=[...Array(10)].map(()=>{const d=document.createElement('div');d.className='heart';d.textContent='🪙';$('hearts').appendChild(d);return d;});
const CMTS=[[13.9,16.3,'😭','#3a2a10','Alex Gertc','nooooooooooooooooooo!!!'],[16.38,18.5,'🕳️','#7a4f2a','itsvicc','fix the the holes'],
 [22.86,25.2,'🪑','#5f646b','Online_Stranger','we need a bench for the players that replace the others if they get injured'],[41.38,44.5,'🙊','#e8a33a','D','where\'s my house']];
window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),CMTS.map(c=>c[0]),[5.24,5.86,6.7,7.92,11.3,18.6,T_FIX[0],T_FIX[1],T_BENCH,T_SIT,T_RAPH,T_DSEAT,64.5,65.06,65.76,67.3,68.6]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);window.BOOMS=[G1,G2,T_SAVE,G3].map(toR);
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inDur),ko=clamp((b-t)/outDur);const s=k<1?(k<.6?.55+.6*(k/.6):1.15-.15*((k-.6)/.4)):1;
 el.style.opacity=Math.min(k*2,ko,1);el.style.transform=(el.dataset.base||'')+` scale(${s})`;return 1;}
const proj=v=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const walk=(p,t,sp=8,amp=.5)=>{const {legs,arms}=p.userData;legs[0].rotation.z=Math.sin(t*sp)*amp;legs[1].rotation.z=-Math.sin(t*sp)*amp;arms[0].rotation.z=-Math.sin(t*sp)*amp;arms[1].rotation.z=Math.sin(t*sp)*amp;};
const still=p=>{const {legs,arms}=p.userData;legs.forEach(l=>{l.rotation.z=0;l.rotation.x=0;});arms.forEach(a=>{a.rotation.z=0;a.rotation.x=0;});};
const cheer=(p,t,i=0)=>{const up=Math.sin(t*7+i)>-.3;p.userData.arms.forEach((a,j)=>a.rotation.x=up?(j?-2.8:2.8):(j?-1.6:1.6));p.position.y=Math.abs(Math.sin(t*7+i))*.7;};
const sit=(p,x,z)=>{still(p);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(x,-.25,z);p.rotation.set(0,Math.PI/2,0);};
const popS=(o,t,t0,s=1)=>{const kk=clamp((t-t0)/.5);o.visible=kk>0;if(kk>0)o.scale.setScalar(s*Math.max(.001,backOut(kk)));return kk;};
// ---------- the rematch: ball keyframes [t, x, z, y, arcHeight, jump]
const KF=[[0,0,0,0],[T_KO,0,0,0],[47.0,0,0,0],[48.4,-22,3,0],[49.4,-37,1,0],[50.1,-50,0,0],[50.9,-57,-1,0],
 [51.08,10,-5,0,0,1],[52.0,24,-3,0],[52.5,37,1,1.6,1],[53.2,41,2,0,.6],
 [53.38,-6,-8,0,0,1],[54.3,-6,-8,0],[55.7,-23,-11,0],[57.2,-31.4,-10.4,1.6,.3],[58.52,-31.4,-10.4,1.6],
 [58.6,-30.6,-10,1.2,0,1],[59.6,10,3,0,10],[60.3,26,2,0],[60.6,37,1,1.6,1],[61.3,41,1,0,.6],[99,41,1,0]];
function ballAt(t){if(t<T_KO)return null;for(let i=0;i<KF.length-1;i++){const a=KF[i],b=KF[i+1];if(t>=a[0]&&t<b[0]){if(b[5])return v3(a[1],a[3],a[2]);const k=(t-a[0])/(b[0]-a[0]);
 return v3(a[1]+(b[1]-a[1])*k,a[3]+(b[3]-a[3])*k+4*(b[4]||0)*k*(1-k),a[2]+(b[2]-a[2])*k);}}return v3(41,0,1);}
const HOME=new Map([[raph,[-33,0]],[chef,[-25,-7]],[aeth,[-25,7]],[extras[1],[-20,-15]],[devin,[-15,3]],[rda,[-15,-5]],[aqq,[-8,9]],[extras[0],[-8,-11]],[milan,[-2,3]],[frinz,[-3,-4]],[equi,[-3,16]]]);
const PRE=new Map([[extras[0],[-24,-6]],[keeper,[-18,-6]],[extras[1],[-12,-6]],[chef,[-6,-6]],[aeth,[0,-6]],[devin,[6,-6]],[aqq,[12,-6]],[equi,[18,-6]],[milan,[24,-6]],[rda,[-4,-13]],[frinz,[4,-13]],[raph,[12,20]]]);
const POPT=new Map([[raph,T_RAPH],[rda,T_RDA],[frinz,T_FRZ]]);
const SQUAD=[...new Set([...HOME.keys(),...PRE.keys(),extras[2]])];
const FANTEX={};function fanTex(n){if(!FANTEX[n])FANTEX[n]=textTex(n+(n==1?' FAN':' FANS'),'#ffffff',n?'#1f8a4c':'#d63a3a',1024,Math.round(1024*2.2/7),Math.round(1024*2.2/7*.55));return FANTEX[n];}

window.setTime=function(tr){const t=toD(tr);const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];const k=ease(clamp((t-sh.t0)/(sh.t1-sh.t0)));
 // life
 LAMPS[1].material.emissiveIntensity=(Math.sin(t*23)>.3&&Math.sin(t*7.1)>-.2)?1.4:0;
 GULLS.forEach((g,i)=>{const a=t*.35+i*1.3;g.position.set(Math.cos(a)*(50+i*8),34+i*3+Math.sin(t+i)*2,Math.sin(a)*(36+i*5));g.rotation.y=-a;});
 seagull.position.y=2.3+Math.abs(Math.sin(t*3))*.12;seagull.rotation.y=-Math.PI/2+Math.sin(t*.7)*.5;
 mower.visible=t<16.38;mower.position.set(-20+((t*3.4)%44),0,-14);king.userData.arms.forEach(a=>a.rotation.z=-1.1);king.userData.head.rotation.y=Math.sin(t*1.5)*.3;
 kingStand.visible=true;trophy.visible=false;SPARK.forEach(s=>s.visible=false);
 // the old stadium (Day 3 end): no nets, holes, leaking roof, no new stand, no taco stand, no cars
 NETL.visible=NETR.visible=false;goalL.rotation.x=.12;NONET.forEach(o=>o.visible=true);patch.visible=false;NS.visible=false;TACO.visible=false;PUFF.forEach(p=>p.visible=false);CARS.forEach(c=>c.visible=false);
 DRIPS.forEach((d,i)=>{const ph=((t*.9+i/4)%1);d.position.set(1.2,8-ph*7,6);d.visible=ph<.95;});bucket.visible=true;
 DIRTM.forEach(m=>{m.visible=true;m.scale.setScalar(1);});PUD.forEach((p,i)=>{p.visible=true;p.scale.setScalar(1+Math.sin(t*2+i)*.03);});
 // coins rain on the stand (real coins this time), then two holes get fixed
 BILLS.forEach(b=>{const {x,z,d,r}=b.userData;const tt=t-5.4-d;b.visible=tt>0&&t<10.34;if(!b.visible)return;const y=Math.max(.25+(r%5)*.09,26-tt*9);b.material=M.gold;b.scale.setScalar(1);
  b.position.set(x*.5,y,PW/2+4+((z+20)%14));b.rotation.set(y>.5?tt*3+r:0,r,y>.5?tt*2:0);});
 HOLEM.forEach((m,i)=>{const fi=[0,2].indexOf(i);const kk=fi<0?0:clamp((t-T_FIX[fi])/.5);m.visible=kk<1;m.scale.setScalar(Math.max(.001,1-ease(kk)));});
 FIXED.forEach((d,fi)=>{const kk=clamp((t-T_FIX[fi])/.5);d.visible=kk>0;d.scale.setScalar(Math.max(.001,backOut(kk)));});
 SPARK2.forEach((sp,i)=>{const fi=i%2;const ph=clamp((t-T_FIX[fi])/1.4);const on=ph>0&&ph<1;sp.visible=on;if(on){const h=HOLES[[0,2][fi]];sp.position.set(h[0]+Math.cos(i)*2.4*ph,1+ph*6,h[1]+Math.sin(i)*2.4*ph);sp.scale.setScalar(1.2*(1-ph)+.2);sp.rotation.set(t*3,t*2,0);}});
 // bench
 {const kk=popS(BENCH,t,T_BENCH);}
 // the squad
 const B=ballAt(t);if(B)ball.position.set(B.x,.55+B.y,B.z);else ball.position.set(-3,.55,-16);
 const match=t>=T_KO;
 SQUAD.forEach((p,i)=>{if(!p.userData.legs)return;still(p);p.position.y=0;p.rotation.set(0,0,0);p.userData.head.rotation.set(0,0,0);
  const t0=POPT.get(p);if(t0!==undefined&&!match)popS(p,t,t0);else{p.visible=true;p.scale.setScalar(1);}
  if(p===extras[2]){sit(p,21,PW/2+4.3);p.userData.head.rotation.y=Math.sin(t*.9)*.4;return;}
  if(p===keeper&&t>=26.98){const kk=clamp((t-26.98)/.3);if(t<T_SIT){keeper.position.set(15,0,PW/2+2.6);keeper.rotation.y=Math.PI;walk(keeper,t,8,.5);}else{sit(keeper,15.5,PW/2+4.3);keeper.userData.arms.forEach((a,j)=>a.rotation.x=(t>T_SIT+.2&&t<T_SIT+1.2)?(j?-.6:.6):0);}return;}
  if(!match){const h=PRE.get(p);p.position.set(h[0],0,h[1]);p.rotation.y=Math.PI/2;p.userData.head.rotation.y=Math.sin(t*1.1+i)*.25;if(t0!==undefined&&t>t0+.4&&t<t0+1.6)p.userData.arms.forEach((a,j)=>a.rotation.x=j?-2.6:2.6);return;}
  const h=HOME.get(p);if(!h)return;let x=h[0],z=h[1];if(p!==raph){x+=(B.x-h[0])*.16;z+=(B.z-h[1])*.16;}else{z=clamp(B.z*.3,-4,4);}
  p.position.set(x,0,z);p.rotation.y=0;walk(p,t,7,.35);});
 if(match){
  if(t>=51.08&&t<52.0){frinz.position.set(B.x-1.4,0,B.z+.3);walk(frinz,t,11,.7);}
  if(t>=52.5&&t<53.38){cheer(frinz,t,0);}
  if(t>=48.9&&t<51.08){const dk=ease(clamp((t-48.9)/.35));raph.position.z=-1-3*dk;raph.rotation.x=-1.25*dk;raph.position.y=.6*dk;}
  if(t>=56.7&&t<58.52){const dk=ease(clamp((t-56.7)/.5));raph.position.set(-32.4,.5*dk,lerp(-3,-10.6,dk));raph.rotation.set(1.1*dk,0,0);raph.userData.arms.forEach((a,j)=>a.rotation.x=(j?-2.2:2.2)*dk);}
  if(t>=58.52&&t<58.8){raph.position.set(-31.8,0,-10);raph.userData.legs[0].rotation.z=-.9;}
  if(t>=59.6&&t<60.4){milan.position.set(B.x-1.4,0,B.z+.3);walk(milan,t,11,.7);}
  if(t>=G3){[...HOME.keys()].forEach((p,i)=>cheer(p,t,i*1.3));}}
 // the pig mascot on the sideline
 striker.position.set(8,Math.abs(Math.sin(t*5))*.6*(t>=G3?2:1),20);striker.rotation.y=Math.PI/2;striker.userData.tl.rotation.z=Math.sin(t*12)*.4;sash.visible=sash2.visible=true;
 // Kola Motors (only for the rematch)
 KOLA.forEach((p,i)=>{still(p);p.position.y=0;p.rotation.set(0,Math.PI,0);p.userData.head.rotation.set(0,0,0);p.visible=match;if(!match)return;
  const h=p.userData.home;let x=h[0],z=h[1];if(i){x+=(B.x-h[0])*.18;z+=(B.z-h[1])*.18;}else z=clamp(B.z*.3,-4,4);p.position.set(x,0,z);walk(p,t,7,.35);});
 if(match){const nine=KOLA[6],eight=KOLA[5];if(t>=47.0&&t<48.5){nine.position.set(B.x+1.3,0,B.z-.2);walk(nine,t,11,.7);}
  if(t>=53.6&&t<54.4){eight.position.set(-4.6,0,-7.8);}
  if(t>=52.2&&t<53.38){const dk=ease(clamp((t-52.2)/.3));KOLA[0].position.z=-1-2.6*dk;KOLA[0].rotation.x=-1.2*dk;KOLA[0].position.y=.5*dk;}
  if(t>=G1+.1&&t<51.08)KOLA.forEach((p,i)=>{if(i)cheer(p,t,i);});
  if(t>=G3)KOLA.forEach(p=>{still(p);p.position.y=0;p.userData.head.rotation.z=-.5;});}
 // staff
 shane.visible=true;shane.scale.setScalar(1);still(shane);shane.rotation.y=Math.PI/2;shane.position.set(-8,0,PW/2+2.6);if(match)shane.userData.arms[1].rotation.x=t>=G3?-2.8:Math.sin(t*5)*1.2-1.2;
 idc.visible=true;idc.scale.setScalar(.7);still(idc);idc.rotation.y=Math.PI/2;idc.position.set(30,0,PW/2+2.4);
 ref.visible=match;if(match){ref.scale.setScalar(1);still(ref);ref.position.set(B.x*.7+3,0,clamp(B.z+10,-18,20));ref.rotation.y=Math.PI/2;walk(ref,t,6,.3);}
 popS(kenny,t,T_KEN);if(kenny.visible){still(kenny);kenny.rotation.y=Math.PI/2;kenny.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);kenny.userData.head.rotation.y=Math.sin(t*1.3)*.5;}
 // the stand: everyone from Day 2 and Day 3, plus D
 OGS.forEach(({i,p})=>{p.visible=true;p.scale.setScalar(1);SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold;});ardaPlate.visible=punzPlate.visible=true;ardaPlate.scale.setScalar(1);punzPlate.scale.setScalar(1);
 SEATS[6].children[0].material=SEATS[6].children[1].material=M.gold;SEATS[3].children[0].material=SEATS[3].children[1].material=M.gold;
 Object.values(FANS).forEach(f=>{f.visible=true;f.scale.setScalar(.38);});NEWSEATS.forEach(({p,f})=>{p.visible=f.visible=true;p.scale.setScalar(1);f.scale.setScalar(.38);});
 popS(DSEAT.p,t,T_DSEAT);popS(DSEAT.f,t,T_DSEAT+.15,.38);
 const allF=[...Object.entries(FANS).map(([i,f])=>[+i,f]),...NEWSEATS.map(s=>[s.i,s.f]),[11,DSEAT.f]];
 allF.forEach(([i,f],n)=>{if(!f.visible)return;const ch=match?((t>=G2&&t<53.38)||t>=G3||Math.sin(t*5+n*1.7)>.7):Math.sin(t*5+n*1.7)>.2;
  f.userData.arms.forEach((a,j)=>{a.rotation.x=ch?(j?-2.7:2.7):0;});f.position.y=SEATS[i].position.y-.72+(ch?.08:0);});
 const nf=8+(t>=T_DSEAT+.15?1:0);fanSign.material.map=fanTex(nf);$('fans').textContent=nf;
 // camera
 if(sh.dseat){const s=SEATW(11);const kk=ease(clamp((t-41.3)/4));camera.position.set(s.x-4+1.5*kk,s.y+5,s.z-14+3*kk);camera.lookAt(s.x,s.y+1,s.z);}
 else if(sh.match){const BB=B||v3(0,0,0);const tx=clamp(BB.x,-38,38),tz=clamp(BB.z,-12,12);camera.position.set(tx*.7,25,-38+tz*.3);camera.lookAt(tx*.85,0,tz*.4);}
 else {camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));}
 camera.fov=50;camera.updateProjectionMatrix();renderer.render(scene,camera);
 // UI
 const used={c1:false,c2:false};for(const [id,a,b,txt] of CAPS){if(t>=a&&t<=b){const el=$(id);if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;}popAt(el,t,a,b);used[id]=true;}}for(const id in used)if(!used[id])$(id).style.opacity=0;
 {const c=CMTS.find(c=>t>=c[0]&&t<=c[1]);if(c){if($('cmt').dataset.k!=c[0]){$('cmt').dataset.k=c[0];$('cmav').textContent=c[2];$('cmav').style.background=c[3];$('cmnm').textContent=c[4]+' · 💬 comment';$('cmq').textContent=c[5];}popAt($('cmt'),t,c[0],c[1]);}else $('cmt').style.opacity=0;}
 popAt($('rule'),t,5.24,10.2);[...$('rule').querySelectorAll('.r')].forEach((r,i)=>popAt(r,t,[5.24,5.86,6.7,7.92][i],10.2));
 HEARTS.forEach((h,i)=>{const ph=((t-5.3)*.9+i/10)%1;const on=t>5.3&&t<10.2;h.style.opacity=on?(1-ph):0;h.style.left=(160+((i*137)%760))+'px';h.style.top=(1600-ph*360)+'px';h.style.transform=`scale(${.7+ph*.5})`;});
 popAt($('fund'),t,10.6,13.8);{const n=1024+Math.round(ease(clamp((t-11.3)/1.0))*169);$('fundv').textContent='🪙 '+n.toLocaleString('en-US');}
 popAt($('price'),t,18.6,22.7);
 {$('chip').style.top=t<27?'1330px':'1450px';popAt($('chip'),t,t<27?19.8:63.0,t<27?26.98:DUR+1);
  let v=1193;if(t>=21.7)v-=Math.round(ease(clamp((t-21.7)/.6))*800);if(t>=26.0)v-=Math.round(ease(clamp((t-26.0)/.6))*300);$('chipv').textContent='🪙 '+v.toLocaleString('en-US');
  $('chipd').textContent=t>=26.0&&t<26.98?'−300':(t>=21.7&&t<22.9?'−800':'');}
 popAt($('score'),t,T_KO+.1,61.9);{const h=(t>=G2?1:0)+(t>=G3?1:0),ko=t>=G1?1:0;$('scv').textContent=h+' - '+ko;}
 const ch=[...$('choices').children];$('choices').style.opacity=t>=64.3&&t<=DUR+1?1:0;ch.forEach((c,i)=>popAt(c,t,[64.5,65.06,65.76][i],DUR+1));
 popAt($('topc'),t,67.3,DUR+1);popAt($('dec'),t,68.6,DUR+1);
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const pp=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,pp[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,pp[1])+'px';popAt(el,t,a,b);if(pp[2]>1)el.style.opacity=0;});
 let fl=0;for(const c of window.CUTS){if(c>0&&tr>=c&&tr<c+.12)fl=.5*(1-(tr-c)/.12);}$('flash').style.opacity=fl;
};
window.DUR=DUR;window.__T2={camera,renderer,scene,L:(u,v,h=0)=>v3(u,h,v)};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
