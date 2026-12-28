// toon.js: flat "plain 3D" characters with arms that never pass through the body.
// The shoulders sit outside the torso and arm poses are clamped so the hands stay clear of the hips and chest.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const gradient=(vals)=>{const d=new Uint8Array(vals.length*4);vals.forEach((v,i)=>d.set([v,v,v,255],i*4));const t=new THREE.DataTexture(d,vals.length,1);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return t;};
const G3=gradient([150,210,255]),G2=gradient([185,255]);
const OUT=(th,c='#1b1b24')=>new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:{th:{value:th},c:{value:new THREE.Color(c)}},
 vertexShader:'uniform float th;void main(){vec3 p=position+normal*th;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',
 fragmentShader:'uniform vec3 c;void main(){gl_FragColor=vec4(c,1.);}'});
export const STYLES=[
 {id:1,name:'Soft Toon',desc:'smooth rounded shapes, 3-tone flat shading',shape:'capsule',mat:'toon',head:'sphere',eyes:'big',p:{}},
 {id:2,name:'Cel Outline',desc:'like style 1 + clean black outline (cartoon look)',shape:'capsule',mat:'toon',head:'sphere',eyes:'dot',outline:.014,p:{}},
 {id:3,name:'Chibi',desc:'big head, short body, rosy cheeks, outline',shape:'capsule',mat:'toon',head:'sphere',eyes:'big',cheeks:true,outline:.012,p:{headR:.3,legU:.2,legL:.19,torso:.36,torsoW:.32,armU:.19,armL:.18,armR:.055,handR:.07,legR:.07,footL:.17,neck:.02}},
 {id:4,name:'Blocky Toy',desc:'rounded boxes, toy-figure look, flat colours',shape:'box',mat:'lambert',head:'box',eyes:'dot',p:{headR:.2,torsoW:.38,torsoD:.22}},
 {id:5,name:'Low-Poly',desc:'faceted low-poly, flat shaded, very simple',shape:'lowpoly',mat:'flat',head:'ico',eyes:'dot',p:{}},
 {id:6,name:'Bean Buddy',desc:'round bean body, no neck, big friendly eyes',shape:'capsule',mat:'toon',head:'sphere',body:'bean',eyes:'big',outline:.012,p:{headR:.24,torso:.5,torsoW:.46,torsoD:.36,legU:.22,legL:.2,armU:.22,armL:.2,neck:-.06,legR:.08,armR:.065,hipW:.12}},
 {id:7,name:'Flat Paper',desc:'thin like paper cut-outs, 2-tone, outline',shape:'capsule',mat:'toon2',head:'sphere',eyes:'dot',outline:.016,flat:.26,p:{}},
 {id:8,name:'Clay',desc:'chunky soft matte shapes, like modelling clay',shape:'capsule',mat:'matte',head:'sphere',eyes:'dot',p:{legR:.1,armR:.08,handR:.09,torsoW:.4,torsoD:.26,headR:.22,footL:.22}},
 {id:9,name:'Slim Infographic',desc:'realistic proportions, minimal face, clean',shape:'capsule',mat:'toon',head:'sphere',eyes:'dot',p:{headR:.15,legU:.47,legL:.47,torso:.6,torsoW:.32,armU:.33,armL:.32,legR:.06,armR:.05,handR:.06,footL:.2}},
 {id:10,name:'Big Hands Cartoon',desc:'big mitten hands and shoes, outline, expressive',shape:'capsule',mat:'toon',head:'sphere',eyes:'big',outline:.013,p:{headR:.22,handR:.115,footL:.32,footH:.1,footW:.17,armR:.055,legR:.07}},
];
export function toon(S,C){
 const P=Object.assign({legU:.4,legL:.4,legR:.075,hipW:.1,torso:.55,torsoW:.34,torsoD:.22,armU:.29,armL:.28,armR:.06,handR:.075,neck:.06,headR:.2,footL:.24,footH:.07,footW:.13},S.p);
 const M={};const mat=c=>{if(M[c])return M[c];let m;
  if(S.mat==='toon')m=new THREE.MeshToonMaterial({color:c,gradientMap:G3});
  else if(S.mat==='toon2')m=new THREE.MeshToonMaterial({color:c,gradientMap:G2});
  else if(S.mat==='flat')m=new THREE.MeshLambertMaterial({color:c,flatShading:true});
  else if(S.mat==='matte')m=new THREE.MeshStandardMaterial({color:c,roughness:1,metalness:0});
  else m=new THREE.MeshLambertMaterial({color:c});return M[c]=m;};
 const seg=S.shape==='lowpoly'?[2,6]:[8,20];
 const limbGeo=(len,r)=>S.shape==='box'?new RoundedBoxGeometry(r*2,len+r*2,r*2,3,r*.55):new THREE.CapsuleGeometry(r,len,seg[0],seg[1]);
 const meshes=[];const add=(parent,geo,c,x=0,y=0,z=0)=>{const m=new THREE.Mesh(geo,mat(c));m.position.set(x,y,z);m.castShadow=true;parent.add(m);meshes.push(m);return m;};
 const root=new THREE.Group(),fig=new THREE.Group();root.add(fig);
 const footY=P.footH,hipY=footY+P.legL+P.legU+P.legR*.5;
 // legs: hip pivot -> knee pivot -> foot
 const legs=[-1,1].map(s=>{const up=new THREE.Group();up.position.set(s*P.hipW,hipY,0);fig.add(up);
  add(up,limbGeo(P.legU,P.legR*1.08),C.shorts,0,-P.legU/2,0);
  const lo=new THREE.Group();lo.position.y=-P.legU;up.add(lo);add(lo,limbGeo(P.legL,P.legR),C.skin,0,-P.legL/2,0);
  const ft=new THREE.Group();ft.position.y=-P.legL-P.legR*.5;lo.add(ft);
  const fg=S.shape==='box'||S.shape==='lowpoly'?new RoundedBoxGeometry(P.footW,P.footH,P.footL,2,P.footH*.35):new RoundedBoxGeometry(P.footW,P.footH,P.footL,4,P.footH*.48);
  add(ft,fg,C.shoes,0,-P.footH/2+.01,P.footL*.28);return {up,lo,ft};});
 // torso + shorts
 const tw=P.torsoW,td=P.torsoD;let torso;
 if(S.shape==='box')torso=add(fig,new RoundedBoxGeometry(tw,P.torso,td,3,.06),C.shirt,0,hipY+P.torso/2,0);
 else{const g=new THREE.CapsuleGeometry(tw/2,Math.max(.01,P.torso-tw),seg[0],seg[1]);torso=add(fig,g,C.shirt,0,hipY+P.torso/2,0);torso.scale.z=td/tw;}
 const pel=S.shape==='box'?new RoundedBoxGeometry(tw*.98,.16,td*.98,3,.05):new THREE.CapsuleGeometry(tw/2*.98,.02,seg[0],seg[1]);
 const pm=add(fig,pel,C.shorts,0,hipY+.02,0);if(S.shape!=='box'){pm.scale.set(1,.55,td/tw*.98);}
 // arms: shoulder pivot sits OUTSIDE the torso so arms can never pass through the body
 const shY=hipY+P.torso-(S.body==='bean'?P.torso*.38:P.armR*1.4);const shX=tw/2+P.armR+(S.body==='bean'?.03:.012);
 const arms=[-1,1].map(s=>{const up=new THREE.Group();up.position.set(s*shX,shY,0);fig.add(up);
  add(up,limbGeo(P.armU,P.armR*1.1),C.shirt,0,-P.armU/2,0);
  const lo=new THREE.Group();lo.position.y=-P.armU;up.add(lo);add(lo,limbGeo(P.armL,P.armR),C.skin,0,-P.armL/2,0);
  const hand=new THREE.Group();hand.position.y=-P.armL-P.armR*.4;lo.add(hand);
  const hg=S.shape==='box'?new RoundedBoxGeometry(P.handR*1.7,P.handR*1.9,P.handR*1.3,2,P.handR*.4):S.shape==='lowpoly'?new THREE.IcosahedronGeometry(P.handR,0):new THREE.SphereGeometry(P.handR,16,12);
  add(hand,hg,C.skin,0,-P.handR*.6,0);return {up,lo,hand,s};});
 // neck + head
 const headY=hipY+P.torso+P.neck+P.headR*.92;
 if(P.neck>0)add(fig,new THREE.CylinderGeometry(P.armR*1.1,P.armR*1.2,P.neck+.06,12),C.skin,0,hipY+P.torso+P.neck/2,0);
 const head=new THREE.Group();head.position.set(0,headY,0);fig.add(head);const r=P.headR;
 let hg;if(S.head==='box')hg=new RoundedBoxGeometry(r*2,r*1.95,r*1.85,4,r*.32);else if(S.head==='ico')hg=new THREE.IcosahedronGeometry(r,1);else hg=new THREE.SphereGeometry(r,32,24);
 add(head,hg,C.skin);
 const front=(x,y)=>S.head==='box'?r*.925:Math.sqrt(Math.max(0,r*r-x*x-y*y))*(S.head==='ico'?.93:1);
 const put=(o,x,y,dz=0)=>{const z=front(x,y)+dz;o.position.set(x,y,z);if(S.head!=='box'){o.rotation.y=Math.atan2(x,z);o.rotation.x=-Math.atan2(y,z);}head.add(o);return o;};
 const black=new THREE.MeshBasicMaterial({color:'#1d1d27'}),white=new THREE.MeshBasicMaterial({color:'#ffffff'});
 for(const s of [-1,1]){const ex=s*r*.36,ey=r*.08;
  if(S.eyes==='big'){const w=new THREE.Mesh(new THREE.SphereGeometry(r*.17,20,14),white);w.scale.set(1,1.15,.35);put(w,ex,ey);
   const pu=new THREE.Mesh(new THREE.SphereGeometry(r*.1,16,12),black);pu.scale.set(1,1.15,.4);put(pu,ex,ey-r*.01,r*.045);
   const hl=new THREE.Mesh(new THREE.SphereGeometry(r*.035,8,6),white);put(hl,ex+r*.04,ey+r*.05,r*.075);}
  else{const d=new THREE.Mesh(new THREE.SphereGeometry(r*.075,14,10),black);d.scale.set(1,1.35,.4);put(d,ex,ey,.004);}
  const br=new THREE.Mesh(new THREE.CapsuleGeometry(r*.03,r*.16,4,8),new THREE.MeshBasicMaterial({color:C.hair}));br.rotation.z=Math.PI/2;const bg=new THREE.Group();bg.add(br);put(bg,ex,ey+r*(S.eyes==='big'?.3:.24),.006);bg.rotation.z=-s*.12;
  if(S.cheeks){const ck=new THREE.Mesh(new THREE.SphereGeometry(r*.09,12,8),new THREE.MeshBasicMaterial({color:'#ff8a8a',transparent:true,opacity:.55}));ck.scale.set(1,.7,.25);put(ck,s*r*.55,-r*.18,.004);}}
 const mouth=new THREE.Mesh(new THREE.TorusGeometry(r*.13,r*.028,8,20,Math.PI),new THREE.MeshBasicMaterial({color:'#7a2a2a'}));mouth.rotation.z=Math.PI;const mg=new THREE.Group();mg.add(mouth);put(mg,0,-r*.3,.004);
 // hair or cap
 if(C.cap){const cap=add(head,new THREE.SphereGeometry(r*1.06,32,16,0,Math.PI*2,0,Math.PI*.42),C.cap);cap.rotation.x=-.18;
  const brim=add(head,new THREE.CylinderGeometry(r*.75,r*.75,r*.07,24,1,false,-Math.PI/2,Math.PI),C.cap,0,r*.42,r*.35);brim.rotation.x=.08;brim.scale.z=1.15;
  if(S.head==='box'){cap.scale.set(1.05,1,1.02);}}
 else if(S.head==='box'){add(head,new RoundedBoxGeometry(r*2.08,r*.55,r*1.95,3,r*.2),C.hair,0,r*.78,-r*.02);add(head,new RoundedBoxGeometry(r*2.08,r*1.4,r*.5,3,r*.2),C.hair,0,r*.25,-r*.72);}
 else{const hseg=S.shape==='lowpoly'?[7,4]:[32,16];const hair=add(head,new THREE.SphereGeometry(r*1.05,hseg[0],hseg[1],0,Math.PI*2,0,Math.PI*.48),C.hair);hair.rotation.x=-.35;
  const fr=add(head,new THREE.SphereGeometry(r*1.04,hseg[0],hseg[1],-Math.PI*.4,Math.PI*.8,Math.PI*.22,Math.PI*.12),C.hair);}
 // outlines
 if(S.outline){const om=OUT(S.outline);for(const m of meshes){const o=new THREE.Mesh(m.geometry,om);m.add(o);}}
 if(S.flat)fig.scale.z=S.flat;
 root.userData={legs,arms,head,P,shY,hipY,height:headY+r*1.05,minOut:S.body==='bean'?.22:.1};return root;
}
// Arm pose with collision guard: an arm hanging down must lean outward enough to clear the hips/torso.
export function setArm(f,i,x,z,elbow=0,elbowZ=0){const a=f.userData.arms[i];const s=a.s;
 let out=z;const fwd=Math.abs(x);if(fwd<1.0)out=Math.max(out,f.userData.minOut);   // when the arm is near the body's side, keep it outside
 a.up.rotation.set(x,0,s*out);a.lo.rotation.set(Math.min(0,elbow),0,s*elbowZ);}
export function pose(f,name,t=0){const U=f.userData;U.legs.forEach(l=>{l.up.rotation.set(0,0,0);l.lo.rotation.set(0,0,0);l.ft.rotation.set(0,0,0);});U.head.rotation.set(0,0,0);
 if(name==='stand'){setArm(f,0,0,.1,-.1);setArm(f,1,0,.1,-.1);}
 else if(name==='wave'){setArm(f,0,0,2.3,0,.6);setArm(f,1,0,.12,-.15);U.head.rotation.z=.08;}
 else if(name==='point'){setArm(f,1,-1.45,.12,-.05);setArm(f,0,.25,.12,-.35);U.head.rotation.y=.1;
  U.legs[0].up.rotation.x=-.32;U.legs[0].lo.rotation.x=.25;U.legs[1].up.rotation.x=.3;U.legs[1].lo.rotation.x=.35;U.legs[1].ft.rotation.x=-.2;}
 else if(name==='cheer'){setArm(f,0,0,2.7,0,.25);setArm(f,1,0,2.7,0,.25);}
}
