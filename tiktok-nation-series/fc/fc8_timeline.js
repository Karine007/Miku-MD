// ---------- timeline: design time = the voice take's time + 0.3 s lead-in (line starts from the transcript)
const TD=[0,8.5,13.54,20.24,24.52,30.8,36.0,40.38,45.8,50.08,55.0,62.0];
const TR=window.FC_TR||TD,DUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD),toR=td=>pw(td,TD,TR);
const lerp=(a,b,k)=>a+(b-a)*k;
const T_STAMP=9.2,T_TC=14.0,T_GYM=15.6,T_CONE=16.38,T_TYRE=16.78,T_PG=17.52,T_BOARD=18.1,T_PAY=18.96,T_SAID=20.4,T_KICK=23.5,T_DIVE=23.72,
 T_ROWS=[26.72,27.14,28.42,29.34],T_SOLD=33.3,T_ATE=34.74,T_GAB=36.1,T_DONE=37.58,T_CAP=39.3,T_POW=46.4,T_COME=48.9;
const faceTo=(p,x,z)=>{const q=p.position;p.rotation.set(0,Math.atan2(-(z-q.z),x-q.x),0);};
const SH=[
 {t0:0,t1:1.9,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:1.9,t1:8.5,p:[v3(-10,9,6),v3(8,8,10)],l:[v3(-2,4,PW/2+12),v3(2,4,PW/2+12)]},
 {t0:8.5,t1:13.54,p:[v3(-10,10,-32),v3(-6,9,-28)],l:[v3(-8,4.5,-6),v3(-5,4.5,-6)]},
 {t0:13.54,t1:20.24,p:[v3(36,24,26),v3(44,17,18)],l:[TCL(2,2,-1),TCL(3,2,-1)]},
 {t0:20.24,t1:24.52,p:[TCL(-6,7,15),TCL(-4,6,13.5)],l:[TCL(11,2.6,3),TCL(11,2.6,3)]},
 {t0:24.52,t1:30.8,p:[TCL(-3.2,5.2,9.2),TCL(-3.9,4.9,7.3)],l:[TCL(-8,4.2,-5),TCL(-8,4.2,-5)]},
 {t0:30.8,t1:36.0,p:[v3(27,11,2),v3(28.5,10,4.5)],l:[v3(40,1,25),v3(40,1,25)]},
 {t0:36.0,t1:37.9,p:[v3(0,30,26),v3(3,27,21)],l:[v3(5,0,-12),v3(6,0,-12)]},
 {t0:37.9,t1:40.38,p:[v3(28.6,5,15.4),v3(27.8,4.8,17)],l:[v3(25.6,3.4,25.4),v3(25.6,3.4,25.4)]},
 {t0:40.38,t1:42.7,p:[TCL(-20,12,33),TCL(-16,11,30)],l:[TCL(-2,1,12),TCL(-1,1,12)]},
 {t0:42.7,t1:45.8,p:[TCL(2,11,22),TCL(3,10,19)],l:[TCL(11,1.5,3),TCL(11,1.5,3)]},
 {t0:45.8,t1:50.08,p:[v3(-12,12,-36),v3(-15,10,-31)],l:[v3(-13,8,-6),v3(-14,7.5,-6)]},
 {t0:50.08,t1:55.0,p:[v3(110,120,-170),v3(60,46,-92)],l:[v3(0,0,10),v3(0,2,8)]},
 {t0:55.0,t1:62.0,p:[v3(0,40,-70),v3(0,52,-92)],l:[v3(0,0,10),v3(0,0,12)]},
];
const CAPS=[['c1',.2,1.9,'Day 8:<br><b>Herberg FC</b> ⚽'],['c1',1.9,8.5,'From <b>your</b><br>last video'],['c1',8.5,13.54,'You <b>voted</b> 🗳️'],['c1',13.54,20.24,'We <b>built it</b> 🏗️'],
 ['c1',20.24,24.52,'Goalkeeper<br><b>coach</b> 🧤'],['c1',24.52,30.8,'The <b>schedule</b> 📋'],['c1',30.8,36.0,'<b>42 burgers</b> 🍔'],['c1',36.0,37.9,'<b>Left wing</b> ⬅️'],
 ['c1',37.9,40.38,'The <b>Herberg cap</b> 🧢'],['c1',40.38,45.8,'<b>1 week</b> later... 💪'],['c1',45.8,50.08,"Kola Motors...<br><b>we're coming</b>"],['c1',50.08,55.0,'<b>54 coins</b> left 🪙'],['c1',55.0,62.0,"What's <b>next?</b>"]];
const TAGS=[
 ['🏋️ TRAINING CENTER','Decision #6 · 150 coins',()=>TCL(4,10.6,-8),T_PAY,20.24],
 ['🧤 GOALKEEPER COACH','Said',()=>said.getWorldPosition(v3(0,0,0)).add(v3(0,7.4,0)),20.7,22.9],
 ['⬅️ LEFT WING','Gabi · #29',()=>gab.getWorldPosition(v3(0,0,0)).add(v3(0,7.2,0)),T_DONE-.2,37.9],
 ['🧢 HERBERG CAP','for QARDO',()=>qardo.getWorldPosition(v3(0,0,0)).add(v3(0,5.4,0)),T_CAP+.2,40.38],
];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
const HEARTS=[...Array(10)].map(()=>{const d=document.createElement('div');d.className='heart';d.textContent='🪙';$('hearts').appendChild(d);return d;});
const CMTS=[[10.7,13.4,'💬','#1d232b','kenny','our team needs a training schedule'],[20.3,22.3,'🧤','#0f5c8c','Said ⚽😎','can I be a coach for goalkeepers'],
 [24.52,26.3,'📋','#1d232b','kenny','our team needs a training schedule'],[30.8,33.1,'🍔','#d63a3a','JUST MIXO','how many burgers did I sell?'],
 [36.0,37.5,'⬅️','#7b4fd6','Gabi ✨','can I be lw'],[37.9,39.25,'🧢','#1f8a4c','QARDO','can i have herberg cap?']];
const CMTS2=[[11.3,13.4,'🌮','#5f646b','Online_Stranger','our team is in need of training']];
window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),CMTS.map(c=>c[0]),CMTS2.map(c=>c[0]),T_ROWS,[2.48,3.28,4.04,5.14,6.6,T_STAMP,T_TC,T_GYM,T_CONE,T_TYRE,T_PG,T_BOARD,T_PAY,T_SOLD,T_ATE,T_CAP,46.1,T_POW,50.3,51.5,56.58,57.94,59.0,59.88,60.4]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);window.BOOMS=[T_STAMP,T_GYM,T_COME].map(toR);
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inDur),ko=clamp((b-t)/outDur);const s=k<1?(k<.6?.55+.6*(k/.6):1.15-.15*((k-.6)/.4)):1;
 el.style.opacity=Math.min(k*2,ko,1);el.style.transform=(el.dataset.base||'')+` scale(${s})`;return 1;}
const proj=v=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const walk=(p,t,sp=8,amp=.5)=>{const {legs,arms}=p.userData;legs[0].rotation.z=Math.sin(t*sp)*amp;legs[1].rotation.z=-Math.sin(t*sp)*amp;arms[0].rotation.z=-Math.sin(t*sp)*amp;arms[1].rotation.z=Math.sin(t*sp)*amp;};
const still=p=>{const {legs,arms}=p.userData;legs.forEach(l=>{l.rotation.z=0;l.rotation.x=0;});arms.forEach(a=>{a.rotation.z=0;a.rotation.x=0;});};
const cheer=(p,t,i=0)=>{const up=Math.sin(t*7+i)>-.3;p.userData.arms.forEach((a,j)=>a.rotation.x=up?(j?-2.8:2.8):(j?-1.6:1.6));p.position.y+=Math.abs(Math.sin(t*7+i))*.7;};
const sit=(p,x,z)=>{still(p);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(x,-.25,z);p.rotation.set(0,Math.PI/2,0);};
const popS=(o,t,t0,s=1)=>{const kk=clamp((t-t0)/.5);o.visible=kk>0;if(kk>0)o.scale.setScalar(s*Math.max(.001,backOut(kk)));return kk;};
const LINE7=[extras[0],extras[1],chef,aeth,devin,rda,aqq,frinz,equi,milan,raph,gab,doto,maxx];
const EATERS=[[aqq,35.6,23.6],[frinz,37.4,21.6],[devin,43.2,21.9],[rda,45.2,24.2],[chef,46.4,26.6]];EATERS.forEach(([p])=>handBurger(p));
const SLALOM=[aeth,devin,aqq,equi],HOP=[doto,maxx,frinz];
const FANTEX={};function fanTex(n){if(!FANTEX[n])FANTEX[n]=textTex(n+(n==1?' FAN':' FANS'),'#ffffff',n?'#1f8a4c':'#d63a3a',1024,Math.round(1024*2.2/7),Math.round(1024*2.2/7*.55));return FANTEX[n];}
// practice shots: [kick time, target z offset, dive side]
const SHOTS=[[T_KICK,TCL(6.2,0,8),1.6,1],[43.0,TCL(4,0,3),1.8,1],[44.3,TCL(4,0,3),-1.8,-1]];
function tballAt(t){for(const [k,from,dz] of SHOTS){if(t>=k-.6&&t<k+1.2){const tg=TCL(12.6,1.8,3+dz);if(t<k)return from.clone().setY(.55);const kk=clamp((t-k)/.45);return v3(lerp(from.x,tg.x,kk),.55+(tg.y-.55)*kk+1.2*kk*(1-kk)*4,lerp(from.z,tg.z,kk));}}return null;}

window.setTime=function(tr){const t=toD(tr);const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];const raw=clamp((t-sh.t0)/(sh.t1-sh.t0)),k=ease(raw);
 // ---- home (Day 7 end)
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
 BILLS.forEach(b=>{const {x,z,d,r}=b.userData;const tt=(t<30?t-2.0:t-50.4)-d;b.visible=tt>0&&(t<8.5||(t>=50.08&&t<55.0));if(!b.visible)return;const y=Math.max(.25+(r%5)*.09,26-tt*9);b.material=M.gold;b.scale.setScalar(1);b.position.set(x*.5,y,PW/2+4+((z+20)%14));b.rotation.set(y>.5?tt*3+r:0,r,y>.5?tt*2:0);});
 // the team bus 2.0 (only in the wide shots)
 goku.visible=true;king.visible=false;busSign.visible=busSign2.visible=true;goku.userData.arms.forEach(a=>{a.rotation.z=-1.1;a.rotation.x=0;});
 mower.visible=t<1.9||t>=50.08;mower.position.set(-20+((t*3.4)%44),0,-14);mower.rotation.y=0;TRAILER.visible=true;TRAILER.scale.setScalar(1);
 TPASS.forEach((p,i)=>{p.userData.arms.forEach((a,j)=>a.rotation.x=Math.sin(t*6+i)>0?(j?-2.6:2.6):0);});
 kingStand.visible=true;kingStand.position.set(-22,0,PW/2+3);kingStand.rotation.y=0;
 CARS.forEach(c=>c.visible=false);KOLA.forEach(p=>p.visible=false);ref.visible=false;ball.position.set(-3,.55,-16);
 // ---- the training center
 TC.visible=t>=T_TC;if(TC.visible){const kt=ease(clamp((t-T_TC)/.6));turf.scale.set(Math.max(.001,kt),1,Math.max(.001,kt));popS(TCB,t,T_GYM);
  CONES.forEach((c,i)=>{popS(c,t,T_CONE+i*.06);});TYRES.forEach((c,i)=>{popS(c,t,T_TYRE+i*.03);});popS(PGOAL,t,T_PG,.6);popS(BOARD,t,T_BOARD);}
 {const n=T_ROWS.filter(x=>t>=x).length+(t<24.0?4:0);if(n!==boardN){boardN=n;drawBoard(Math.min(4,n));BOARDT.needsUpdate=true;}}
 // ---- the squad: default = lined up on the pitch
 LINE7.forEach((p,i)=>{still(p);p.visible=true;p.scale.setScalar(1);p.position.set(-33+i*5.1,0,-6);p.rotation.set(0,Math.PI/2,0);p.userData.head.rotation.set(0,Math.sin(t*1.1+i)*.25,0);});
 HB.forEach(b=>b.visible=false);
 if(t>=8.5&&t<13.54)LINE7.forEach((p,i)=>{p.userData.head.rotation.set(0,0,-.45);p.userData.arms.forEach(a=>a.rotation.z=.15);p.position.y=-.05;});// tired
 if(t>=45.8&&t<50.08)LINE7.forEach((p,i)=>{p.userData.head.rotation.set(0,0,.12);if(t>=T_COME)cheer(p,t,i);});// proud
 // raph in the practice goal + Said the goalkeeper coach
 said.visible=false;TBALL.visible=false;
 const atTC=(t>=20.24&&t<24.52)||(t>=40.38&&t<45.8);
 if(atTC){raph.position.copy(TCL(13.2,0,3));raph.rotation.set(0,Math.PI,0);still(raph);raph.userData.arms.forEach((a,j)=>a.rotation.x=j?-.7:.7);
  for(const [kk,,dz,sd] of SHOTS){if(t>=kk+.15&&t<kk+1.4){const dk=ease(clamp((t-kk-.15)/.3));raph.position.copy(TCL(13.2,.7*dk,3+dz*.8*dk));raph.rotation.x=-sd*1.2*dk;raph.userData.arms.forEach((a,j)=>a.rotation.x=(j?-2.8:2.8)*dk);}}
  const bp=tballAt(t);if(bp){TBALL.visible=true;TBALL.position.copy(bp).sub(TC.position);}}
 if(t>=T_SAID-.1&&t<24.52){popS(said,t,T_SAID);still(said);said.position.copy(TCL(7,0,9.5));
  if(t<22.8){faceTo(said,TCL(-3,0,13).x,TCL(-3,0,13).z);if(t>21.6&&t<22.6)said.userData.arms.forEach((a,j)=>a.rotation.x=j?-2.6:2.6);else said.userData.arms[0].rotation.x=Math.sin(t*5)*.4+.5;}
  else{faceTo(said,TCL(13,0,3).x,TCL(13,0,3).z);said.userData.arms[1].rotation.z=2.2;if(t>T_KICK-.25&&t<T_KICK+.15)said.userData.legs[0].rotation.z=1.1;if(t>T_DIVE+.5)cheer(said,t);}}
 if(t>=40.38&&t<45.8){said.visible=true;said.scale.setScalar(1);still(said);said.position.copy(TCL(15,0,10));faceTo(said,TCL(13,0,3).x,TCL(13,0,3).z);if(t>=43.6)cheer(said,t);
  // slalom through the cones, hop through the tyres
  SLALOM.forEach((p,i)=>{still(p);const x=-13+((t-40.38)*5.2+i*3.1)%19;p.position.copy(TCL(x,0,11+Math.sin((x+10)*1.2)*1.1));p.rotation.set(0,-Math.cos((x+10)*1.2)*.5,0);walk(p,t,13,.75);});
  HOP.forEach((p,i)=>{still(p);const x=-11.5+((t-40.38)*2.6+i*3.6)%12;p.position.copy(TCL(x,Math.abs(Math.sin(t*8+i))*.8,15.1));p.rotation.set(0,0,0);walk(p,t,8,.6);});
  milan.position.copy(TCL(3.4,0,3));faceTo(milan,TCL(13,0,3).x,TCL(13,0,3).z);still(milan);for(const [kk] of SHOTS.slice(1))if(t>kk-.25&&t<kk+.15)milan.userData.legs[0].rotation.z=1.2;
  gab.position.copy(TCL(0,0,.4));faceTo(gab,TCL(13,0,3).x,TCL(13,0,3).z);rda.position.copy(TCL(-1,0,2.4));faceTo(rda,TCL(13,0,3).x,TCL(13,0,3).z);}
 // kenny at the whiteboard
 kenny.visible=true;kenny.scale.setScalar(1);still(kenny);kenny.rotation.y=Math.PI/2;kenny.position.set(-31,0,PW/2+5);kenny.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);
 if(t>=24.52&&t<30.8){kenny.position.copy(TCL(-12.2,0,-2.6));faceTo(kenny,TCL(-3.5,0,8).x,TCL(-3.5,0,8).z);kenny.userData.arms[1].rotation.x=-1.0;kenny.userData.arms[1].rotation.z=2.4;}
 // Mixo's burgers: the team eats them
 if(t>=30.8&&t<36.0)EATERS.forEach(([p,x,z],i)=>{still(p);p.position.set(x,0,z);faceTo(p,28,4);const b=HB[i];b.visible=t<T_ATE+.6||i%2==0;b.scale.setScalar(t>=T_ATE?Math.max(.25,.9-(t-T_ATE)*.4):.9);p.userData.arms[1].rotation.z=Math.sin(t*4+i)>0?2.5:1.6;p.position.y=Math.abs(Math.sin(t*3+i))*.15;});
 // Gabi runs to the left wing
 if(t>=36.0&&t<37.9){const kk=ease(clamp((t-T_GAB)/1.4));gab.position.set(lerp(-6,12,kk),0,lerp(-6,-17,kk));if(kk<1){gab.rotation.set(0,Math.atan2(11,18),0);walk(gab,t,12,.75);}else{gab.rotation.set(0,Math.PI/2,0);cheer(gab,t);}}
 sit(keeper,15.5,PW/2+4.3);sit(extras[2],21,PW/2+4.3);
 striker.position.set(8,Math.abs(Math.sin(t*5))*.6,20);striker.rotation.y=Math.PI/2;striker.userData.tl.rotation.z=Math.sin(t*12)*.4;sash.visible=sash2.visible=true;
 shane.visible=true;shane.scale.setScalar(1);still(shane);shane.rotation.y=Math.PI/2;shane.position.set(-8,0,PW/2+2.6);
 idc.visible=true;idc.scale.setScalar(.7);still(idc);idc.rotation.y=Math.PI/2;idc.position.set(30,0,PW/2+2.4);
 qardo.visible=true;qardo.scale.setScalar(.7);still(qardo);qardo.rotation.y=Math.PI/2;qardo.position.set(25.6,0,PW/2+2.4);popS(QCAP,t,T_CAP);if(t>T_CAP+.2&&t<40.38)cheer(qardo,t);
 jeri.visible=true;jeri.scale.setScalar(1);still(jeri);jeri.position.set(-26.5,0,PW/2+5);jeri.rotation.set(0,Math.PI/2,0);jeri.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);
 noob.visible=true;noob.scale.setScalar(1);noob.rotation.set(0,Math.PI/2,0);noob.userData.arms[1].rotation.x=-2.2;noob.position.set(4,0,-13);
 eren.visible=true;eren.scale.setScalar(1);still(eren);eren.rotation.set(0,-Math.PI/2,0);eren.position.set(0,0,-PW/2-1);
 // the stand
 OGS.forEach(({i,p})=>{p.visible=true;p.scale.setScalar(1);SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold;});ardaPlate.visible=punzPlate.visible=true;ardaPlate.scale.setScalar(1);punzPlate.scale.setScalar(1);
 [3,6].forEach(i=>SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold);
 [...NEWSEATS,DSEAT,FPSEAT].forEach(({p,f})=>{p.visible=f.visible=true;p.scale.setScalar(1);f.scale.setScalar(.38);});Object.values(FANS).forEach(f=>{f.visible=true;f.scale.setScalar(.38);});
 const allF=[...Object.entries(FANS).map(([i,f])=>[+i,f]),...NEWSEATS.map(s=>[s.i,s.f]),[11,DSEAT.f],[12,FPSEAT.f]];
 allF.forEach(([i,f],n)=>{const ch=Math.sin(t*5+n*1.7)>.2;f.userData.head.rotation.z=0;f.userData.arms.forEach((a,j)=>{a.rotation.x=ch?(j?-2.7:2.7):0;});f.position.y=SEATS[i].position.y-.72+(ch?.08:0);});
 fanSign.material.map=fanTex(10);$('fans').textContent=10;
 // camera
 camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));
 camera.fov=50;camera.updateProjectionMatrix();renderer.render(scene,camera);
 // UI
 const used={c1:false,c2:false};for(const [id,a,b,txt] of CAPS){if(t>=a&&t<=b){const el=$(id);if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;}popAt(el,t,a,b);used[id]=true;}}for(const id in used)if(!used[id])$(id).style.opacity=0;
 const card=(L,pre)=>{const c=L.find(c=>t>=c[0]&&t<=c[1]);const el=$('cmt'+pre);if(c){if(el.dataset.k!=c[0]){el.dataset.k=c[0];$('cmav'+pre).textContent=c[2];$('cmav'+pre).style.background=c[3];$('cmnm'+pre).textContent=c[4]+' · 💬 comment';$('cmq'+pre).textContent=c[5];}popAt(el,t,c[0],c[1]);}else el.style.opacity=0;};
 card(CMTS,'');card(CMTS2,'2');if(t>=10.7&&t<13.54){$('cmt').style.top='860px';$('cmt2').style.top='1120px';}else{$('cmt').style.top='620px';}
 {const on=popAt($('stamp'),t,T_STAMP,10.6,{inDur:.22});if(on)$('stamp').dataset.base='rotate(-5deg)';}
 popAt($('rule'),t,2.3,8.3);[...$('rule').querySelectorAll('.r')].forEach((r,i)=>popAt(r,t,[2.48,3.28,4.04,5.14][i],8.3));
 HEARTS.forEach((h,i)=>{const ph=((t-2.0)*.9+i/10)%1;const on=(t>2.0&&t<8.3)||(t>51.4&&t<54.9);h.style.opacity=on?(1-ph):0;h.style.left=(160+((i*137)%760))+'px';h.style.top=(1600-ph*360)+'px';h.style.transform=`scale(${.7+ph*.5})`;});
 {const on=(t>=6.6&&t<20.24)||(t>=50.3&&t<55.0);$('chip').style.top='1330px';if(t<30)popAt($('chip'),t,6.6,20.1);else popAt($('chip'),t,50.3,54.9);
  let v=100+Math.round(ease(clamp((t-6.9)/.7))*104);if(t>=T_PAY)v-=Math.round(ease(clamp((t-T_PAY)/.5))*150);$('chipv').textContent='🪙 '+v;$('chipd').textContent=(t>=T_PAY&&t<20.2)?'−150':'';}
 $('price').textContent='🏋️ TRAINING CENTER  🪙 150';$('price').style.fontSize='56px';$('price').style.width='860px';$('price').style.marginLeft='-430px';$('price').style.top='1150px';popAt($('price'),t,T_PAY-.2,20.1);
 $('burg').style.top='1180px';popAt($('burg'),t,T_SOLD-.2,35.9);[...$('burg').querySelectorAll('.r')].forEach((r,i)=>popAt(r,t,[T_SOLD,T_ATE][i],35.9));
 popAt($('pow'),t,46.1,50.0);{const kk=ease(clamp((t-T_POW)/1.0));$('powg').style.width=(30+25*kk)+'%';$('powv').textContent=Math.round(30+25*kk);}
 popAt($('inv'),t,51.5,54.9);[...$('inv').querySelectorAll('.row div')].forEach((d,i)=>popAt(d,t,[51.5,52.82,53.98][i],54.9));
 ['score','pens','weak','goalp'].forEach(id=>$(id).style.opacity=0);
 const chs=[...$('choices').children];$('choices').style.opacity=t>=56.4&&t<=DUR+1?1:0;chs.forEach((c,i)=>popAt(c,t,[56.58,57.94,59.0][i],DUR+1));
 popAt($('topc'),t,59.88,DUR+1);popAt($('dec'),t,60.4,DUR+1);
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const p2=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,p2[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,p2[1])+'px';popAt(el,t,a,b);if(p2[2]>1)el.style.opacity=0;});
 let fl=0;for(const c of window.CUTS){if(c>0&&tr>=c&&tr<c+.12)fl=.5*(1-(tr-c)/.12);}$('flash').style.opacity=fl;
};
window.DUR=DUR;window.__T2={camera,renderer,scene,L:(u,v,h=0)=>v3(u,h,v)};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
