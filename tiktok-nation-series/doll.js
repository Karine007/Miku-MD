// doll.js: tall, stiff "paper-doll 3D" characters: painted faces, flat-shaded clothes,
// arms hung outside the torso so hands never pass through the body.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export const shade=(hex,f)=>{const c=new THREE.Color(hex);c.lerp(new THREE.Color(f<0?'#000000':'#ffffff'),Math.abs(f));return '#'+c.getHexString();};
// set window.DOLL_PBR=true before building dolls to light them physically (realistic sets)
const lam=(c,o={})=>window.DOLL_PBR?new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.72,metalness:0,envMapIntensity:.6},o)):new THREE.MeshLambertMaterial(Object.assign({color:c},o));
const tex=cv=>{const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;};
function mk(geo,mat,x=0,y=0,z=0,p){const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.castShadow=true;if(p)p.add(m);return m;}
// ---------- painted face on an equirect sphere texture (front of the head = u 0.25)
function faceCanvas(o){const C=document.createElement('canvas');C.width=1024;C.height=512;const x=C.getContext('2d');const cx=256,cy=256,k=163;
 x.fillStyle=o.skin;x.fillRect(0,0,1024,512);
 let g=x.createRadialGradient(cx,cy-20,k*.25,cx,cy,k*1.4);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(70,35,20,.16)');x.fillStyle=g;x.fillRect(0,0,1024,512);
 g=x.createRadialGradient(cx,cy+k*.75,k*.05,cx,cy+k*.75,k*.6);g.addColorStop(0,'rgba(70,35,20,0)');g.addColorStop(1,'rgba(70,35,20,0)');
 const hs=o.hairStyle||'short';
 if(o.hair&&hs!=='none'){x.fillStyle=o.hair;
  if(hs!=='bald'){const hl=cy-k*(o.hairline??.6);x.fillRect(0,0,1024,hl);x.beginPath();x.ellipse(cx,hl,k*.62,k*.07,0,0,Math.PI);x.fill();}
  x.beginPath();x.ellipse(768,cy-k*.25,k*1.35,k*(o.long?1.7:.82),0,0,7);x.fill();
  for(const ux of [512,0,1024]){x.beginPath();x.ellipse(ux,cy-k*.45,k*.32,k*.48,0,0,7);x.fill();}}
 const dark='#24180f',sk=s=>shade(o.skin,s);
 for(const s of [-1,1]){const ex=cx+s*k*.33,ey=cy-k*.08;
  x.fillStyle=sk(-.14);x.beginPath();x.ellipse(ex,ey+k*.01,k*.17,k*.1,0,0,7);x.fill();
  const EW=k*.14,EH=k*(o.wide?.09:.07);x.fillStyle='#fbfaf6';x.beginPath();x.ellipse(ex,ey,EW,EH,0,0,7);x.fill();
  const lx=ex+(o.look||0)*k*.04;x.save();x.beginPath();x.ellipse(ex,ey,EW,EH,0,0,7);x.clip();
  x.fillStyle=o.eye||'#4a3222';x.beginPath();x.arc(lx,ey+1,k*.064,0,7);x.fill();x.fillStyle='#120c08';x.beginPath();x.arc(lx,ey+1,k*.032,0,7);x.fill();
  x.fillStyle='#fff';x.beginPath();x.arc(lx+k*.02,ey-k*.015,k*.012,0,7);x.fill();x.restore();
  x.strokeStyle=dark;x.lineCap='round';x.lineWidth=k*.028;x.beginPath();x.ellipse(ex,ey+k*.004,EW*1.03,EH*1.06,0,Math.PI*1.02,Math.PI*1.98);x.stroke();
  x.strokeStyle=sk(-.3);x.lineWidth=k*.012;x.beginPath();x.ellipse(ex,ey-k*.005,EW*1.02,EH*1.6,0,Math.PI*1.2,Math.PI*1.8);x.stroke();
  x.strokeStyle=sk(-.2);x.lineWidth=k*.01;x.beginPath();x.ellipse(ex,ey+k*.01,EW*.9,EH*1.3,0,Math.PI*.25,Math.PI*.75);x.stroke();
  x.strokeStyle=o.brow||shade(o.hair||'#333333',-.15);x.lineWidth=k*(o.browW||.06);x.beginPath();
  const bu=(o.browUp||0)*k*.05,bf=(o.frown||0)*k*.05;x.moveTo(ex-s*k*.13,ey-k*.16+bf);x.quadraticCurveTo(ex+s*k*.01,ey-k*.23-bu,ex+s*k*.17,ey-k*.17);x.stroke();
  if(o.age){x.strokeStyle=sk(-.22);x.lineWidth=k*.01;x.beginPath();x.arc(ex,ey+k*.06,k*.08,Math.PI*.2,Math.PI*.8);x.stroke();
   x.beginPath();x.moveTo(cx+s*k*.12,cy+k*.2);x.quadraticCurveTo(cx+s*k*.23,cy+k*.35,cx+s*k*.21,cy+k*.5);x.stroke();}}
 if(o.age){x.strokeStyle=sk(-.18);x.lineWidth=k*.011;for(const dy of [.42,.5]){x.beginPath();x.moveTo(cx-k*.2,cy-k*dy);x.quadraticCurveTo(cx,cy-k*(dy+.03),cx+k*.2,cy-k*dy);x.stroke();}}
 // nose
 x.fillStyle=sk(-.13);x.beginPath();x.ellipse(cx+k*.06,cy+k*.08,k*.05,k*.17,0,0,7);x.fill();
 x.strokeStyle=sk(-.4);x.lineWidth=k*.02;x.beginPath();x.moveTo(cx+k*.035,cy-k*.07);x.quadraticCurveTo(cx+k*.1,cy+k*.14,cx+k*.055,cy+k*.21);x.stroke();
 x.beginPath();x.moveTo(cx-k*.065,cy+k*.2);x.quadraticCurveTo(cx-k*.01,cy+k*.26,cx+k*.055,cy+k*.21);x.stroke();
 // stubble / beard
 if(o.stubble){x.save();x.fillStyle=o.hair;x.globalAlpha=.13;x.beginPath();x.moveTo(cx-k*.6,cy+k*.15);x.quadraticCurveTo(cx-k*.55,cy+k*.95,cx,cy+k*1.0);x.quadraticCurveTo(cx+k*.55,cy+k*.95,cx+k*.6,cy+k*.15);x.quadraticCurveTo(cx+k*.35,cy+k*.5,cx,cy+k*.32);x.quadraticCurveTo(cx-k*.35,cy+k*.5,cx-k*.6,cy+k*.15);x.fill();x.restore();}
 // mouth
 const my=cy+k*.42,m=o.mouth||'neutral';
 if(m==='open'){x.fillStyle='#5a1f1c';x.beginPath();x.ellipse(cx,my+k*.02,k*.1,k*.085,0,0,7);x.fill();x.fillStyle='#fff';x.fillRect(cx-k*.05,my-k*.045,k*.1,k*.025);x.strokeStyle='#9a5a50';x.lineWidth=k*.015;x.stroke();}
 else{x.strokeStyle='#6a2e28';x.lineWidth=k*.026;x.beginPath();const c=m==='smile'?.06:m==='sad'?-.04:0;x.moveTo(cx-k*.18,my-k*c);x.quadraticCurveTo(cx,my+k*c*1.4+k*.01,cx+k*.18,my-k*c);x.stroke();
  x.strokeStyle=sk(-.16);x.lineWidth=k*.025;x.beginPath();x.moveTo(cx-k*.07,my+k*.07);x.quadraticCurveTo(cx,my+k*.1,cx+k*.07,my+k*.07);x.stroke();}
 if(o.lips){x.strokeStyle=o.lips;x.lineWidth=k*.035;x.beginPath();x.moveTo(cx-k*.12,my);x.quadraticCurveTo(cx,my+k*.05,cx+k*.12,my);x.stroke();}
 if(o.mustache){x.fillStyle=o.hair;x.beginPath();x.moveTo(cx-k*.2,my-k*.01);x.quadraticCurveTo(cx-k*.12,my-k*.13,cx,my-k*.09);x.quadraticCurveTo(cx+k*.12,my-k*.13,cx+k*.2,my-k*.01);x.quadraticCurveTo(cx,my-k*.05,cx-k*.2,my-k*.01);x.fill();}
 if(o.glasses){x.strokeStyle=o.glasses;x.lineWidth=k*.02;for(const s of [-1,1]){const ex=cx+s*k*.33,ey=cy-k*.08;x.beginPath();x.roundRect(ex-k*.17,ey-k*.11,k*.34,k*.22,k*.06);x.stroke();
  x.beginPath();x.moveTo(ex+s*k*.17,ey-k*.05);x.lineTo(ex+s*k*1.1,ey-k*.07);x.stroke();}x.beginPath();x.moveTo(cx-k*.16,cy-k*.12);x.quadraticCurveTo(cx,cy-k*.18,cx+k*.16,cy-k*.12);x.stroke();}
 return C;}
// ---------- clothes front, painted on the flat jacket face
const JW=.25;
function topCanvas(t,H){const CW=512,CH=Math.round(512*(H+.04)/(2*JW));const C=document.createElement('canvas');C.width=CW;C.height=CH;const x=C.getContext('2d');
 const X=v=>(v+JW)/(2*JW)*CW,Y=v=>(1-(v+.02)/(H+.04))*CH,T=H;const col=t.color;x.fillStyle=col;x.fillRect(0,0,CW,CH);
 const poly=(pts,f,s,w=3)=>{x.beginPath();pts.forEach(([a,b],i)=>i?x.lineTo(X(a),Y(b)):x.moveTo(X(a),Y(b)));x.closePath();if(f){x.fillStyle=f;x.fill();}if(s){x.strokeStyle=s;x.lineWidth=w;x.stroke();}};
 const line=(pts,s,w=3)=>{x.beginPath();pts.forEach(([a,b],i)=>i?x.lineTo(X(a),Y(b)):x.moveTo(X(a),Y(b)));x.strokeStyle=s;x.lineWidth=w;x.lineCap='round';x.stroke();};
 const dk=shade(col,-.28),lt=shade(col,.12);
 const k=t.kind;
 if(k==='suit'||k==='coat'||k==='blazer'){const vb=k==='coat'?T-.2:T-.27;
  poly([[-.065,T],[.065,T],[0,vb]],t.shirt||'#f4f4f0');
  if(t.tie){poly([[-.016,T-.005],[.016,T-.005],[.012,T-.035],[-.012,T-.035]],shade(t.tie,-.1));poly([[-.012,T-.035],[.012,T-.035],[.026,vb+.02],[0,vb-.01],[-.026,vb+.02]],t.tie);}
  for(const s of [-1,1]){poly([[s*.065,T],[s*.105,T-.015],[s*(k==='coat'?.17:.135),T-.1],[s*.11,T-.12],[s*.02,vb-.04],[0,vb]],shade(col,-.08),dk,3);}
  line([[0,vb],[0.004,.02]],dk,3);poly([[-.04,0],[0,.05],[.04,0]],shade(col,-.35));
  const bt=k==='coat'?[[.05,T-.3],[.05,T-.42],[-.05,T-.3],[-.05,T-.42],[.05,T-.54],[-.05,T-.54]]:[[0,vb-.06],[0,vb-.16]];
  for(const [a,b] of bt){x.fillStyle=shade(col,-.45);x.beginPath();x.arc(X(a+.012),Y(b),5,0,7);x.fill();}
  if(k==='coat'){poly([[-.25,T*.47],[.25,T*.47],[.25,T*.47-.045],[-.25,T*.47-.045]],shade(col,-.12),dk,2);poly([[-.03,T*.47+.005],[.03,T*.47+.005],[.03,T*.47-.05],[-.03,T*.47-.05]],null,'#3a2a1a',4);}
  else{line([[.07,.14],[.17,.14]],dk,3);line([[-.17,.14],[-.07,.14]],dk,3);line([[.1,T-.2],[.17,T-.2]],dk,3);}}
 if(k==='hoodie'){x.fillStyle=dk;x.beginPath();x.ellipse(X(0),Y(T),CW*.14,CH*.06,0,0,7);x.fill();line([[-.025,T-.02],[-.03,T-.16]],'#eeeeee',4);line([[.025,T-.02],[.03,T-.16]],'#eeeeee',4);
  poly([[-.11,.05],[.11,.05],[.08,.2],[-.08,.2]],shade(col,-.06),dk,3);poly([[-.25,0],[.25,0],[.25,.035],[-.25,.035]],shade(col,-.15));}
 if(k==='uniform'||k==='work'){poly([[-.05,T],[.05,T],[0,T-.06]],t.shirt||shade(col,-.3));for(const s of [-1,1]){poly([[s*.05,T],[s*.12,T-.01],[s*.09,T-.08],[s*.012,T-.065]],shade(col,-.1),dk,2);}
  line([[0,T-.06],[0,.0]],dk,3);if(k==='uniform')for(let i=0;i<5;i++){x.fillStyle=shade(col,-.5);x.beginPath();x.arc(X(.012),Y(T-.11-i*.1),5,0,7);x.fill();}
  else line([[0.006,T-.06],[0.006,.0]],'#b0b0b0',2);
  for(const s of [-1,1]){poly([[s*.06,T-.14],[s*.16,T-.14],[s*.16,T-.27],[s*.06,T-.27]],null,dk,3);poly([[s*.055,T-.13],[s*.165,T-.13],[s*.165,T-.17],[s*.055,T-.17]],shade(col,-.06),dk,2);}
  if(k==='uniform'){x.fillStyle='#e2b53c';x.beginPath();const bx=X(.11),by=Y(T-.1);for(let i=0;i<10;i++){const a=i/10*Math.PI*2-Math.PI/2,r=i%2?9:20;x.lineTo(bx+Math.cos(a)*r,by+Math.sin(a)*r);}x.fill();
   poly([[-.25,0],[.25,0],[.25,.05],[-.25,.05]],'#1b1b1b');poly([[-.025,.005],[.025,.005],[.025,.045],[-.025,.045]],null,'#c9a227',4);}}
 if(k==='dress'){poly([[-.07,T],[.07,T],[0,T-.1]],t.skin||'#f2c9a8');line([[-.07,T],[0,T-.1],[.07,T]],shade(col,-.15),3);}
 if(t.badge){x.fillStyle='#1e2a44';x.fillRect(X(.06),Y(T-.2),X(.17)-X(.06),Y(T-.36)-Y(T-.2));x.fillStyle='#e2b53c';x.beginPath();x.arc(X(.115),Y(T-.25),12,0,7);x.fill();x.fillStyle='#ffffff';x.fillRect(X(.075),Y(T-.3),X(.155)-X(.075),Y(T-.34)-Y(T-.3));}
 return C;}
function jacketGeo(hemY,flare){const sh=1.5,P=[[.225,1.44],[.207,1.3],[.168,1.04],[.18,Math.max(hemY+.03,.9)],[flare?.215:.19,hemY]];
 const s=new THREE.Shape(),Y=y=>y-hemY;s.moveTo(-.06,Y(sh));s.lineTo(.06,Y(sh));s.quadraticCurveTo(.19,Y(sh),.225,Y(1.44));
 s.splineThru(P.slice(1).map(([a,b])=>new THREE.Vector2(a,Y(b))));s.lineTo(-P[4][0],Y(hemY));
 s.splineThru(P.slice(0,4).reverse().map(([a,b])=>new THREE.Vector2(-a,Y(b))));s.quadraticCurveTo(-.19,Y(sh),-.06,Y(sh));
 return new THREE.ExtrudeGeometry(s,{depth:.06,bevelEnabled:true,bevelThickness:.02,bevelSize:.02,bevelSegments:4,curveSegments:16});}
// ---------- the character
export function doll(o){const root=new THREE.Group(),fig=new THREE.Group();root.add(fig);const t=o.top;
 const skin=lam(o.skin),cloth=lam(t.color),pant=lam(o.pants||'#2b2f3a'),shoe=lam(o.shoes||'#1f1f22'),cuffM=lam(t.cuff||'#f6f6f2');
 const hemY=t.hem??(t.kind==='coat'?.5:t.kind==='uniform'?.86:t.kind==='dress'?.95:.8),H=1.5-hemY;
 // torso: painted front half + plain back half
 const tc=tex(topCanvas(Object.assign({skin:o.skin},t),H));tc.repeat.set(1/(2*JW),1/(H+.04));tc.offset.set(.5,.02/(H+.04));
 const jf=mk(jacketGeo(hemY,t.kind==='coat'),[lam('#ffffff',{map:tc}),cloth],0,hemY,0,fig);
 const jb=mk(jacketGeo(hemY,t.kind==='coat'),[cloth,cloth],0,hemY,-.1,fig);
 if(t.kind==='hoodie'){mk(new RoundedBoxGeometry(.26,.2,.07,3,.03),cloth,0,1.5,-.15,fig);}
 // skirt for dresses, else legs
 const legs=[];
 if(t.kind==='dress'){const pts=[[.17,.97],[.2,.8],[.25,.5],[.3,.15],[.31,.02],[0,.02]].map(([r,y])=>new THREE.Vector2(r,y));const sk=mk(new THREE.LatheGeometry(pts,48),cloth,0,0,0,fig);sk.scale.z=.8;
  for(const s of [-1,1]){mk(new RoundedBoxGeometry(.09,.05,.2,2,.02),shoe,s*.08,.025,.12,fig);}}
 else for(const s of [-1,1]){const up=new THREE.Group();up.position.set(s*.078,.92,-.02);fig.add(up);
  mk(new THREE.CylinderGeometry(.064,.06,.46,20),pant,0,-.23,0,up);const lo=new THREE.Group();lo.position.y=-.43;up.add(lo);
  mk(new THREE.CylinderGeometry(.06,.054,.44,20),pant,0,-.21,0,lo);const an=new THREE.Group();an.position.y=-.43;lo.add(an);
  mk(new RoundedBoxGeometry(.1,.065,.25,3,.028),shoe,0,-.03,.045,an);legs.push({up,lo,an});}
 // arms: shoulder pivot OUTSIDE the torso silhouette
 const SX=.278,SY=1.43;const arms=[-1,1].map(s=>{const up=new THREE.Group();up.position.set(s*SX,SY,-.02);fig.add(up);
  mk(new THREE.SphereGeometry(.05,20,14),cloth,0,0,0,up);mk(new THREE.CylinderGeometry(.05,.044,.31,20),cloth,0,-.155,0,up);
  const lo=new THREE.Group();lo.position.y=-.3;up.add(lo);mk(new THREE.SphereGeometry(.044,16,12),cloth,0,0,0,lo);
  mk(new THREE.CylinderGeometry(.044,.04,.27,20),cloth,0,-.135,0,lo);mk(new THREE.CylinderGeometry(.041,.041,.04,20),cuffM,0,-.27,0,lo);
  const hand=new THREE.Group();hand.position.y=-.29;lo.add(hand);const pm=mk(new THREE.SphereGeometry(.046,20,14),skin,0,-.045,0,hand);pm.scale.set(.62,1.25,.95);
  const th=mk(new THREE.SphereGeometry(.018,12,8),skin,0,-.03,.04,hand);th.scale.set(1,1.8,1);th.rotation.x=.4;
  return {up,lo,hand,s};});
 // neck + head
 mk(new THREE.CylinderGeometry(.043,.047,.14,16),skin,0,1.52,-.02,fig);
 const head=new THREE.Group();head.position.set(0,1.67,-.02);fig.add(head);const hs=new THREE.Group();hs.scale.set(1,1.22,.98);head.add(hs);const r=.11;
 const FO=Object.assign({skin:o.skin,hair:o.hair},o.face||{});const FT={};const ft=FT['{}']=tex(faceCanvas(FO));
 const headMat=lam('#ffffff',{map:ft});mk(new THREE.SphereGeometry(r,64,40),headMat,0,0,0,hs);
 const expr=(over={})=>{const k=JSON.stringify(over);if(!FT[k])FT[k]=tex(faceCanvas(Object.assign({},FO,over)));if(headMat.map!==FT[k]){headMat.map=FT[k];headMat.needsUpdate=true;}};
 for(const s of [-1,1]){const e=mk(new THREE.SphereGeometry(.026,12,10),skin,s*.106,-.004,-.004,hs);e.scale.set(.45,1,.75);}
 const hairM=lam(o.hair||'#333333');const hsty=o.face?.hairStyle||'short';
 if(o.hat==='police'){mk(new THREE.CylinderGeometry(.123,.112,.08,32),lam('#1d2a44'),0,.1,-.004,hs);const top=mk(new THREE.CylinderGeometry(.135,.123,.025,32),lam('#1d2a44'),0,.15,-.01,hs);
  const br=mk(new THREE.CylinderGeometry(.11,.11,.012,32,1,false,-Math.PI/2,Math.PI),lam('#111111'),0,.06,.03,hs);br.rotation.x=.15;br.scale.z=.9;mk(new THREE.SphereGeometry(.014,10,8),lam('#e2b53c'),0,.11,.118,hs);}
 else if(o.hat==='flat'){const c=mk(new THREE.SphereGeometry(r*1.09,32,16,0,Math.PI*2,0,Math.PI*.4),lam(o.hatColor||'#2f3640'),0,0,-.012,hs);c.scale.set(1.04,.8,1.12);c.rotation.x=.14;
  const pk=mk(new THREE.SphereGeometry(.07,24,12,0,Math.PI*2,0,Math.PI/2),lam(shade(o.hatColor||'#2f3640',-.1)),0,.045,.075,hs);pk.scale.set(1.25,.25,.8);}
 else if(o.hair&&hsty!=='bald'&&hsty!=='none'){const c=mk(new THREE.SphereGeometry(r*1.05,40,20,0,Math.PI*2,0,Math.PI*(o.face?.capT||.31)),hairM,0,.002,-.004,hs);c.rotation.x=-.32;}
 if(o.longHair){const bk=mk(new THREE.CapsuleGeometry(.11,.2,8,24),hairM,0,-.1,-.06,head);bk.scale.set(1.08,1,.55);
  for(const s of [-1,1]){const st=mk(new RoundedBoxGeometry(.045,.28,.1,3,.02),hairM,s*.11,-.07,-.015,head);st.rotation.z=s*.06;}}
 const V=(x,y,z)=>new THREE.Vector3(x,y,z);const qa={head:[head,V(0,.15,0)],face:[head,V(0,-.01,.115)],handL:[arms[0].hand,V(0,-.085,0)],handR:[arms[1].hand,V(0,-.085,0)]};
 if(legs.length){qa.footL=[legs[0].an,V(0,-.03,.12)];qa.footR=[legs[1].an,V(0,-.03,.12)];}else{qa.footL=[fig,V(-.08,.04,.22)];qa.footR=[fig,V(.08,.04,.22)];}
 root.userData={legs,arms,head,fig,qa,name:o.name,expr};pose(root,'stand');return root;}
// ---------- poses (stiff, upright). Arms hanging at the sides always lean slightly OUTWARD.
export function setArm(f,i,{x=0,z=.05,ex=-.06,ez=0}={}){const a=f.userData.arms[i],s=a.s;const out=Math.abs(x)<.9?Math.max(z,.04):z;a.up.rotation.set(x,0,s*out);a.lo.rotation.set(Math.min(0,ex),0,s*ez);a.hand.rotation.set(0,s*.3,0);}
export function pose(f,name){const U=f.userData;U.legs.forEach(l=>{l.up.rotation.set(0,0,0);l.lo.rotation.set(0,0,0);l.an.rotation.set(0,0,0);});U.head.rotation.set(0,0,0);U.fig.position.y=0;if(!U.legs.length&&(name==='sit'||name==='walk'))name='stand';
 setArm(f,0);setArm(f,1);
 if(name==='sit'){U.legs.forEach(l=>{l.up.rotation.x=-Math.PI/2;l.lo.rotation.x=Math.PI/2;});U.fig.position.y=-.42;for(const i of [0,1])setArm(f,i,{x:-.3,z:.1,ex:-.95});}
 if(name==='hold'){setArm(f,1,{x:-.55,z:.12,ex:-1.15});}
 if(name==='holdBoth'){for(const i of [0,1])setArm(f,i,{x:-.5,z:.14,ex:-1.15});}
 if(name==='point'){setArm(f,0,{x:-1.4,z:.15,ex:-.05});}
 if(name==='wave'){setArm(f,1,{x:-.15,z:2.75,ex:0,ez:-.55});}
 if(name==='walk'){U.legs[0].up.rotation.x=-.28;U.legs[0].lo.rotation.x=.12;U.legs[1].up.rotation.x=.22;U.legs[1].lo.rotation.x=.3;U.legs[1].an.rotation.x=-.25;setArm(f,0,{x:.28});setArm(f,1,{x:-.28,ex:-.15});}
}
export function inHand(f,i,obj,{x=0,y=-.08,z=.03}={}){const h=f.userData.arms[i].hand;h.updateWorldMatrix(true,false);const g=new THREE.Group();g.position.set(x,y,z);h.add(g);
 // cancel the arm's rotation so the prop faces forward
 const q=new THREE.Quaternion();h.getWorldQuaternion(q);const fq=new THREE.Quaternion();f.getWorldQuaternion(fq);g.quaternion.copy(q.invert().multiply(fq));g.add(obj);return g;}

// stiff walk: legs swing, arms swing forward/back only (never inward)
export function walkCycle(f,ph,amp=.32){const U=f.userData;if(!U.legs.length)return;const s=Math.sin(ph);
 U.legs[0].up.rotation.x=-s*amp;U.legs[1].up.rotation.x=s*amp;U.legs[0].lo.rotation.x=Math.max(0,s)*amp*1.1;U.legs[1].lo.rotation.x=Math.max(0,-s)*amp*1.1;
 setArm(f,0,{x:s*amp*.8,ex:-.1});setArm(f,1,{x:-s*amp*.8,ex:-.1});U.fig.position.y=Math.abs(Math.cos(ph))*.012;}
