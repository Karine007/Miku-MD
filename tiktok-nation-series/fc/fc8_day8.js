// ===== HERBERG FC, DAY 8: 104 real coins (15 likes + 7 saves x2 + 15 shares x5), the TRAINING CENTER wins Decision #6
// (kenny + Online_Stranger: "our team needs training"), Said becomes goalkeeper coach, kenny's training schedule, Mixo's burger
// count, Gabi to left wing, QARDO's Herberg cap, one week of training, team power 30 -> 55. Built on Days 2-7. =====
const TC=new THREE.Group();TC.position.set(62,0,-10);scene.add(TC);TC.visible=false;
const TCL=(x,y,z)=>v3(62+x,y,-10+z);
const TCB=new THREE.Group();TC.add(TCB);// the building (pops in)
{const wall=std('#e9eef2'),trim=std('#1f8a4c'),glass=std('#7fb6dc',{roughness:.2,metalness:.3});
 TCB.add(box(16,7,8,wall,4,3.5,-12));TCB.add(box(16.8,.7,8.8,trim,4,7.35,-12));TCB.add(box(16,.5,8,trim,4,.25,-12));
 TCB.add(box(4,4.6,.2,M.dark,4,2.3,-7.95));// door
 for(const x of [-1.5,9.5])TCB.add(box(4,2.6,.2,glass,x,4,-7.95));
 const s=sign2('HERBERG TRAINING CENTER','#1f8a4c','#ffffff',15,1.6);s.position.set(4,8.9,-7.6);TCB.add(s);
 const cr=new THREE.Mesh(new THREE.PlaneGeometry(2.2,2.6),new THREE.MeshStandardMaterial({map:crestTex,transparent:true}));cr.position.set(4,5.6,-7.82);TCB.add(cr);
 // weights out front
 const bench=new THREE.Group();bench.add(box(3,.4,1,M.dark,0,1.2,0));bench.add(box(.3,1,.3,M.metal,-1.2,.5,0));bench.add(box(.3,1,.3,M.metal,1.2,.5,0));
 bench.add(cyl(.08,.08,4,M.metal,.9,2.4,0,6).rotateX(Math.PI/2));for(const z of [-1.7,1.7]){const p=cyl(.7,.7,.25,M.blk,.9,2.4,z,14);p.rotation.x=Math.PI/2;bench.add(p);}
 bench.add(box(.2,1.3,.2,M.metal,.9,1.75,-1.2));bench.add(box(.2,1.3,.2,M.metal,.9,1.75,1.2));bench.position.set(14,0,-4.5);TCB.add(bench);
 for(let k=0;k<3;k++){const d=new THREE.Group();d.add(cyl(.08,.08,1.1,M.metal,0,0,0,6).rotateX(Math.PI/2));for(const z of [-.5,.5]){const p=cyl(.32,.32,.2,M.blk,0,0,z,10);p.rotation.x=Math.PI/2;d.add(p);}d.position.set(10.5+k*1.1,.35,-5);TCB.add(d);}
}
// turf, cones, tyres, practice goal, whiteboard
const turf=box(34,.12,26,std('#55b84a'),3,.1,4);TC.add(turf);
for(const [w,d,x,z] of [[34,.3,3,-9],[34,.3,3,17],[.3,26,-14,4],[.3,26,20,4]])TC.add(box(w,.14,d,M.line,x,.12,z));
const CONES=[];for(let k=0;k<8;k++){const c=new THREE.Mesh(new THREE.ConeGeometry(.45,1.2,10),std('#ff8a2a'));c.position.set(-10+k*2.6,.7,11);TC.add(c);CONES.push(c);}
const TYRES=[];for(let k=0;k<6;k++)for(const z of [14.3,15.9]){const t=new THREE.Mesh(new THREE.TorusGeometry(.62,.26,8,14),M.blk);t.rotation.x=Math.PI/2;t.position.set(-10+k*2,.3,z);TC.add(t);TYRES.push(t);}
const PGOAL=goal(0);PGOAL.scale.setScalar(.6);PGOAL.position.set(14,0,3);TC.add(PGOAL);
{const n=addNet(PGOAL,1);n.visible=true;}
const BOARDC=document.createElement('canvas');BOARDC.width=1024;BOARDC.height=640;
function drawBoard(n){const x=BOARDC.getContext('2d');x.fillStyle='#ffffff';x.fillRect(0,0,1024,640);x.strokeStyle='#1d232b';x.lineWidth=18;x.strokeRect(9,9,1006,622);
 x.fillStyle='#1f8a4c';x.font='bold 86px Lilita, sans-serif';x.textAlign='center';x.fillText('TRAINING',512,110);
 const R=[['MON','RUNNING'],['TUE','PASSING'],['WED','SHOOTING'],['THU','NO BURGERS']];x.textAlign='left';
 R.forEach(([d,w],i)=>{if(i>=n)return;x.fillStyle=i==3?'#d63a3a':'#1d232b';x.font='bold 74px Lilita, sans-serif';x.fillText(d,70,210+i*115);x.fillText(w,300,210+i*115);});}
drawBoard(0);const BOARDT=new THREE.CanvasTexture(BOARDC);
const BOARD=new THREE.Group();{const p=new THREE.Mesh(new THREE.PlaneGeometry(6.4,4),new THREE.MeshStandardMaterial({map:BOARDT,roughness:.6}));p.position.y=4.4;BOARD.add(p);
 BOARD.add(box(6.8,4.4,.2,M.dark,0,4.4,-.12));for(const x of [-2.8,2.8])BOARD.add(box(.25,2.6,.25,M.metal,x,1.2,-.1));}
BOARD.position.set(-8,0,-5);BOARD.rotation.y=.35;TC.add(BOARD);let boardN=-1;
const TBALL=ball.clone();TC.add(TBALL);TBALL.visible=false;
// Said, goalkeeper coach
const said=person({shirt:'#0f5c8c',shorts:'#0f5c8c',socks:'#0f5c8c',hair:'#111',skin:M.skin3});
said.userData.arms.forEach(a=>a.add(box(.75,.75,.85,std('#f2c230'),0,-2.05,0)));
{const w=cyl(.12,.12,.35,M.metal,.62,4.9,0,8);w.rotation.z=Math.PI/2;said.add(w);}
said.visible=false;scene.add(said);
// QARDO's Herberg cap
const QCAP=new THREE.Group();{const m=std(G);const d=new THREE.Mesh(new THREE.SphereGeometry(1.14,14,8,0,Math.PI*2,0,Math.PI/2.1),m);d.position.y=.08;QCAP.add(d);
 const b=box(1.3,.12,1.7,m,.95,.2,0);QCAP.add(b);const c=new THREE.Mesh(new THREE.PlaneGeometry(.9,1),new THREE.MeshStandardMaterial({map:crestTex,transparent:true}));c.position.set(1.0,.65,0);c.rotation.y=Math.PI/2;c.rotation.x=-.3;QCAP.add(c);}
qardo.userData.head.add(QCAP);QCAP.visible=false;
// burgers in players' hands (Mixo's 42 sold, 30 eaten by the team)
const HB=[];function handBurger(p){const b=burger.clone();b.position.set(.5,-2.2,0);b.scale.setScalar(.9);p.userData.arms[1].add(b);b.visible=false;HB.push(b);return b;}
// building pops from its own base
TCB.children.forEach(c=>c.position.add(v3(-4,0,12)));TCB.position.set(4,0,-12);
TC.traverse(o=>{if(o.isMesh)o.castShadow=true;});
