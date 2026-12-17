// ---------- timeline: design time = the voice take's time (line starts from the transcript)
const TD=[0,5.92,11.32,14.96,18.14,21.56,25.58,28.16,34.08,39.18,43.84,47.74,54.4];
const TR=window.FC_TR||TD,DUR=TR[TR.length-1];
const pw=(x,A,B)=>{for(let i=0;i<A.length-1;i++)if(x<=A[i+1]||i==A.length-2)return B[i]+(B[i+1]-B[i])*clamp((x-A[i])/(A[i+1]-A[i]));};
const toD=tr=>pw(tr,TR,TD),toR=td=>pw(td,TD,TR);
const SEATW=i=>SEATS[i].getWorldPosition(v3(0,0,0));
// the far ocean lies beyond the volcano: turn the clouds and the giant islands that way
const YAX=v3(0,1,0),PHI=Math.PI-Math.asin(.42);
const F=(x,y,z)=>v3(x,y,z).applyAxisAngle(YAX,PHI);
[...CLOUDS,...WALL,MEGA.g,...OTHERS.map(o=>o.g)].forEach(o=>{o.position.applyAxisAngle(YAX,PHI);o.rotation.y+=PHI;});
const FOGD=[260,700],FOGFAR=[4000,26000],FOGWIDE=[9000,52000];
const SH=[
 {t0:0,t1:3.4,rel:[v3(-30,9,-20),v3(40,-8,0)],plane:[v3(170,30,-200),v3(95,33,-110)]},
 {t0:3.4,t1:5.92,rel:[v3(12.5,3.2,5.5),v3(6.8,1.4,0)],plane:[v3(95,33,-110),v3(48,36,-55)]},
 {t0:5.92,t1:7.5,p:[v3(2,2.6,-26),v3(2,2.6,-26)],l:[v3(30,34,-30),v3(-30,48,50)],plane:[v3(40,38,-45),v3(-40,62,80)],look:1},
 {t0:7.5,t1:8.9,look:1,p:[v3(-70,152,180),v3(-90,158,205)],l:[v3(0,0,0),v3(0,0,0)],plane:[v3(-95,140,215),v3(-150,160,330)]},
 {t0:8.9,t1:11.32,rel:[v3(60,14,0),v3(0,0,0)],plane:[F(0,170,-700),F(0,175,-900)],fog:FOGFAR,back:1},
 {t0:11.32,t1:14.96,rel:[v3(-26,7,22),v3(4,0,0)],plane:[F(0,180,-2300),F(0,185,-2800)],fog:FOGFAR},
 {t0:14.96,t1:18.14,rel:[v3(-42,9,0),v3(30,2,0)],plane:[F(0,150,-6450),F(0,150,-7050)],fog:FOGFAR},
 {t0:18.14,t1:21.56,p:[F(-1100,800,-6300),F(-900,700,-6800)],l:[F(0,80,-9200),F(0,80,-9200)],plane:[F(-300,260,-7200),F(-200,262,-7700)],fog:FOGFAR},
 {t0:21.56,t1:24.3,p:[F(-950,430,-8500),F(-550,390,-8950)],l:[F(-200,140,-9300),F(100,160,-9500)],fog:FOGFAR},
 {t0:24.3,t1:25.58,train:1,fog:FOGFAR},
 {t0:25.58,t1:28.16,orbit:1,fog:FOGFAR},
 {t0:28.16,t1:34.08,p:[F(0,2400,-5600),F(0,4400,-3600)],l:[F(0,0,-12500),F(0,0,-13000)],fog:FOGWIDE},
 {t0:34.08,t1:35.8,p:[v3(10,9,-24),v3(10,9,-24)],l:[v3(-60,50,110),v3(-20,40,40)],plane:[v3(-160,90,330),v3(-40,50,90)],look:1},
 {t0:35.8,t1:36.7,clubhouse:true},
 {t0:36.7,t1:37.8,drip:true},
 {t0:37.8,t1:39.18,p:[v3(4,4.5,12),v3(4.6,4.3,13)],l:[v3(8,2.4,20),v3(8,2.4,20)]},
 {t0:39.18,t1:43.84,p:[v3(30,26,30),v3(42,30,52)],l:[v3(140,8,160),v3(150,10,165)]},
 {t0:43.84,t1:47.74,rel:[v3(-46,14,-10),v3(40,0,0)],plane:[F(0,300,-6000),F(0,300,-6400)],fog:[5000,30000]},
 {t0:47.74,t1:54.4,p:[v3(0,40,-70),v3(0,52,-92)],l:[v3(0,0,10),v3(0,0,12)],circle:1},
];
const CAPS=[['c1',.2,3.4,'Something <b>huge</b><br>happened 😳'],['c1',3.4,5.92,'Captain <b>RDA</b> ✈️'],['c1',5.92,7.5,'Over our<br><b>stadium...</b>'],['c1',7.5,8.9,'Over the<br><b>volcano...</b>'],
 ['c1',8.9,11.32,'He <b>kept<br>going...</b>'],['c1',11.32,14.96,'Further than<br><b>ever</b> before'],['c1',14.96,16.8,'Through the<br><b>clouds...</b>'],['c1',16.8,18.14,'<b>WHAT</b> IS<br>THAT?! 😱'],
 ['c1',18.14,21.56,'<b>50×</b> bigger<br>than us 🤯'],['c1',21.56,23.1,'<b>Skyscrapers</b><br>everywhere 🏙️'],['c1',23.1,24.3,'<b>Flying</b><br>cars 🚗'],['c1',24.3,25.58,'Trains in<br>the <b>sky</b> 🚝'],
 ['c1',25.58,28.16,'<b>100,000</b><br>seats 🏟️'],['c1',28.16,34.08,"And it's not<br>the <b>only one</b> 🌊"],['c1',34.08,35.8,'Back <b>home...</b>'],['c1',35.8,36.7,'Our <b>shed</b> 🏚️'],
 ['c1',36.7,37.8,'Our <b>leaking</b><br>roof 💧'],['c1',37.8,39.18,'Our <b>pig</b> 🐷'],['c1',39.18,43.84,'New <b>goal</b> 🎯'],['c1',43.84,47.74,'One day... 👀'],['c1',47.74,54.4,'<b>Name</b> the<br>giant island 👇']];
const TAGS=[['✈️ CAPTAIN RDA','RDA North Pacific',()=>pilot.getWorldPosition(v3(0,2.6,0)),3.7,5.9]];
$('tags').innerHTML=TAGS.map(t=>`<div class="ntag"><div class="tt">${t[0]}</div><div class="ts">${t[1]}</div></div>`).join('');
window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[1]))].concat(TAGS.map(t=>t[3]),[18.6,39.3,44.2,47.9,50.5]).map(toR);
window.CUTS=SH.map(s=>s.t0).map(toR);window.BOOMS=[17.0,18.14,25.58].map(toR);
window.MOOD='epic';
function popAt(el,t,a,b,{inDur=.28,outDur=.15}={}){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inDur),ko=clamp((b-t)/outDur);const s=k<1?(k<.6?.55+.6*(k/.6):1.15-.15*((k-.6)/.4)):1;
 el.style.opacity=Math.min(k*2,ko,1);el.style.transform=(el.dataset.base||'')+` scale(${s})`;return 1;}
const proj=v=>{const p=v.clone().project(camera);return [(p.x+1)/2*1080,(1-p.y)/2*1920,p.z];};
const still=p=>{const {legs,arms}=p.userData;legs.forEach(l=>{l.rotation.z=0;l.rotation.x=0;});arms.forEach(a=>{a.rotation.z=0;a.rotation.x=0;});};
const sit=(p,x,z)=>{still(p);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(x,-.25,z);p.rotation.set(0,Math.PI/2,0);};
const PRE=new Map([[extras[0],[-24,-6]],[extras[1],[-12,-6]],[chef,[-6,-6]],[aeth,[0,-6]],[devin,[6,-6]],[aqq,[12,-6]],[equi,[18,-6]],[milan,[24,-6]],[rda,[-4,-13]],[frinz,[4,-13]],[raph,[-18,-6]]]);
const FANTEX={};function fanTex(n){if(!FANTEX[n])FANTEX[n]=textTex(n+(n==1?' FAN':' FANS'),'#ffffff',n?'#1f8a4c':'#d63a3a',1024,Math.round(1024*2.2/7),Math.round(1024*2.2/7*.55));return FANTEX[n];}
function setPlane(p,q,bank=0){PLANE.position.copy(p);PLANE.lookAt(q);PLANE.rotateY(-Math.PI/2);PLANE.rotateX(bank);}

window.setTime=function(tr){const t=toD(tr);const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];const raw=clamp((t-sh.t0)/(sh.t1-sh.t0)),k=ease(raw);
 const fog=(t>=14.96&&t<16.8)?[200,1500]:(sh.fog||FOGD);scene.fog.near=fog[0];scene.fog.far=fog[1];
 // ---- home: the stadium as Day 4 left it
 LAMPS[1].material.emissiveIntensity=(Math.sin(t*23)>.3&&Math.sin(t*7.1)>-.2)?1.4:0;
 GULLS.forEach((g,i)=>{const a=t*.35+i*1.3;g.position.set(Math.cos(a)*(50+i*8),34+i*3+Math.sin(t+i)*2,Math.sin(a)*(36+i*5));g.rotation.y=-a;});
 seagull.position.y=2.3+Math.abs(Math.sin(t*3))*.12;seagull.rotation.y=-Math.PI/2+Math.sin(t*.7)*.5;
 mower.visible=false;trophy.visible=false;SPARK.forEach(s=>s.visible=false);SPARK2.forEach(s=>s.visible=false);BILLS.forEach(b=>b.visible=false);
 NETL.visible=NETR.visible=false;goalL.rotation.x=.12;NONET.forEach(o=>o.visible=true);patch.visible=false;NS.visible=false;TACO.visible=false;PUFF.forEach(p=>p.visible=false);CARS.forEach(c=>c.visible=false);
 DRIPS.forEach((d,i)=>{const ph=((t*.9+i/4)%1);d.position.set(1.2,8-ph*7,6);d.visible=ph<.95;});bucket.visible=true;
 DIRTM.forEach(m=>{m.visible=true;m.scale.setScalar(1);});PUD.forEach((p,i)=>{p.visible=true;p.scale.setScalar(1+Math.sin(t*2+i)*.03);});
 HOLEM.forEach((m,i)=>{m.visible=i!==0&&i!==2;m.scale.setScalar(1);});FIXED.forEach(d=>{d.visible=true;d.scale.setScalar(1);});
 BENCH.visible=true;BENCH.scale.setScalar(1);ball.position.set(-3,.55,-16);
 const lookUp=t>=5.92&&t<7.5;
 PRE.forEach(([x,z],p)=>{still(p);p.visible=true;p.scale.setScalar(1);p.position.set(x,0,z);p.rotation.set(0,Math.PI/2,0);p.userData.head.rotation.set(0,Math.sin(t*1.1+x)*.25,0);
  if(lookUp){p.userData.head.rotation.set(0,0,.7);const w=Math.sin(t*9+x)>0;p.userData.arms[1].rotation.x=w?-2.8:-2.2;p.userData.arms[0].rotation.x=w?2.2:2.8;}});
 sit(keeper,15.5,PW/2+4.3);sit(extras[2],21,PW/2+4.3);if(lookUp){keeper.userData.head.rotation.z=.7;extras[2].userData.head.rotation.z=.7;}
 striker.position.set(8,Math.abs(Math.sin(t*5))*.6,20);striker.rotation.y=Math.PI/2;striker.userData.tl.rotation.z=Math.sin(t*12)*.4;sash.visible=sash2.visible=true;
 KOLA.forEach(p=>p.visible=false);ref.visible=false;
 shane.visible=true;shane.scale.setScalar(1);still(shane);shane.rotation.y=Math.PI/2;shane.position.set(-8,0,PW/2+2.6);if(lookUp)shane.userData.head.rotation.z=.7;else shane.userData.head.rotation.z=0;
 idc.visible=true;idc.scale.setScalar(.7);still(idc);idc.rotation.y=Math.PI/2;idc.position.set(30,0,PW/2+2.4);
 kenny.visible=true;kenny.scale.setScalar(1);still(kenny);kenny.rotation.y=Math.PI/2;kenny.userData.arms.forEach((a,j)=>a.rotation.x=j?-.5:.5);
 OGS.forEach(({i,p})=>{p.visible=true;p.scale.setScalar(1);SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold;});ardaPlate.visible=punzPlate.visible=true;ardaPlate.scale.setScalar(1);punzPlate.scale.setScalar(1);
 [3,6].forEach(i=>SEATS[i].children[0].material=SEATS[i].children[1].material=M.gold);
 const allF=[...Object.entries(FANS).map(([i,f])=>[+i,f]),...NEWSEATS.map(s=>[s.i,s.f]),[11,DSEAT.f]];
 [...NEWSEATS,DSEAT].forEach(({p})=>{p.visible=true;p.scale.setScalar(1);});
 allF.forEach(([i,f],n)=>{f.visible=true;f.scale.setScalar(.38);const ch=lookUp||Math.sin(t*5+n*1.7)>.2;f.userData.arms.forEach((a,j)=>{a.rotation.x=ch?(j?-2.7:2.7):0;});f.position.y=SEATS[i].position.y-.72+(ch?.08:0);});
 fanSign.material.map=fanTex(9);$('fans').textContent=9;
 // ---- the giant islands: flying cars and sky trains
 [MEGA,...OTHERS].forEach(I=>{I.cars.forEach(c=>{const {r,h,sp,ph}=c.userData;const a=ph+t*sp;c.position.set(Math.cos(a)*r,h+Math.sin(t*.8+ph)*6,Math.sin(a)*r);c.rotation.y=-a+(sp>0?-Math.PI/2:Math.PI/2);});
  if(I.train){const {TR,TH,cars}=I.train;cars.forEach((b,k)=>{const a=t*.22-k*.022;b.position.set(Math.cos(a)*TR,TH+8,Math.sin(a)*TR);b.rotation.y=-a-Math.PI/2;});}});
 // ---- the plane
 let pp=null;
 if(sh.plane){const [p0,p1]=sh.plane;pp=p0.clone().lerp(p1,raw);const q=p1.clone().add(p1.clone().sub(p0));setPlane(pp,q,Math.sin(t*.9)*.08);}
 else if(sh.circle){const a=t*.35;pp=v3(Math.cos(a)*70,60,Math.sin(a)*70);setPlane(pp,v3(Math.cos(a+.1)*70,60,Math.sin(a+.1)*70),-.35);}
 else if(sh.orbit){const S=MEGA.stad.getWorldPosition(v3(0,0,0));const a=t*.12;pp=v3(S.x+Math.cos(a)*420,320,S.z+Math.sin(a)*420);setPlane(pp,v3(S.x+Math.cos(a+.1)*420,320,S.z+Math.sin(a+.1)*420),-.3);}
 PLANE.visible=!!pp;
 pilot.userData.head.rotation.y=Math.sin(t*1.2)*.4;pilot.userData.arms[0].rotation.x=t>=3.4&&t<5.92?-1.4+Math.sin(t*6)*.3:0;
 TRAIL.forEach((s,i)=>{s.visible=PLANE.visible&&!(t>=3.4&&t<5.92);if(!s.visible)return;const w=PLANE.localToWorld(v3(-6-i*5,-1.6,i%2?5:-5));s.position.copy(w);s.scale.setScalar(1+i*.08);s.material.opacity=.55*(1-i/40);});
 // ---- camera
 if(sh.rel){const [o,lk]=sh.rel;const off=sh.back?v3(o.x-30*k,o.y,o.z):o;camera.position.copy(PLANE.localToWorld(off.clone()));camera.lookAt(PLANE.localToWorld(lk.clone()));}
 else if(sh.orbit){const S=MEGA.stad.getWorldPosition(v3(0,0,0));const a=1.0+k*.7;camera.position.set(S.x+Math.cos(a)*620,760-k*80,S.z+Math.sin(a)*620);camera.lookAt(S.x,60,S.z);}
 else if(sh.train){const w=MEGA.train.cars[2].getWorldPosition(v3(0,0,0));camera.position.copy(w).add(v3(26+10*k,70,26));camera.lookAt(w);}
 else if(sh.clubhouse){const c=CH.localToWorld(v3(-6+4*k,17,27));camera.position.copy(c);camera.lookAt(CH.localToWorld(v3(1,7.5,0)));}
 else if(sh.drip){camera.position.copy(CH.localToWorld(v3(5-1*k,8.5,15)));camera.lookAt(CH.localToWorld(v3(1.2,5,6)));}
 else if(sh.look&&pp){camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(pp);}
 else {camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));}
 camera.fov=50;camera.updateProjectionMatrix();renderer.render(scene,camera);
 // ---- UI
 const used={c1:false,c2:false};for(const [id,a,b,txt] of CAPS){if(t>=a&&t<=b){const el=$(id);if(el.dataset.txt!==txt){el.innerHTML=txt;el.dataset.txt=txt;}popAt(el,t,a,b);used[id]=true;}}for(const id in used)if(!used[id])$(id).style.opacity=0;
 popAt($('scale'),t,18.6,21.5);popAt($('vs'),t,39.3,43.75);popAt($('fix'),t,44.2,47.65);popAt($('chip'),t,47.9,DUR+1);popAt($('topc'),t,50.5,DUR+1);
 [...$('tags').children].forEach((el,i)=>{const [_,__,pf,a,b]=TAGS[i];const p2=proj(pf());el.dataset.base='translate(-50%,-100%)';const hw=el.offsetWidth/2+24;el.style.left=Math.min(1080-hw,Math.max(hw,p2[0]))+'px';el.style.top=Math.max(560+el.offsetHeight+18,p2[1])+'px';popAt(el,t,a,b);if(p2[2]>1)el.style.opacity=0;});
 let fl=0;for(const c of window.CUTS){if(c>0&&tr>=c&&tr<c+.12)fl=.5*(1-(tr-c)/.12);}if(t>=16.8&&t<17.3)fl=Math.max(fl,.85*(1-(t-16.8)/.5));$('flash').style.opacity=fl;
};
window.DUR=DUR;window.__T2={camera,renderer,scene,L:(u,v,h=0)=>v3(u,h,v)};
document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});
