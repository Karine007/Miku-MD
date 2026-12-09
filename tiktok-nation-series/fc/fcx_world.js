// ===== HERBERG FC SPECIAL: "THE DISCOVERY". RDA flies his plane past the edge of the known map and finds giant islands:
// skyscrapers everywhere, flying cars, sky trains and a 100,000-seat stadium. Built on the Day 2-4 assets. =====
camera.far=60000;camera.updateProjectionMatrix();
const bigSea=new THREE.Mesh(new THREE.PlaneGeometry(90000,90000),std('#3d9be0',{roughness:.25,flatShading:false}));bigSea.rotation.x=-Math.PI/2;bigSea.position.y=-1.3;scene.add(bigSea);
// ---------- RDA's plane (RDA North Pacific Airways)
const PLANE=new THREE.Group();scene.add(PLANE);
{const W=std('#f4f6f8',{roughness:.4}),BL=std('#1c4f9c',{roughness:.4}),RD=std('#d63a3a',{roughness:.4});
 const fus=cyl(1.6,1.6,16,W,0,0,0,16);fus.rotation.z=Math.PI/2;PLANE.add(fus);
 const nose=sph(1.6,W,8,0,0,16);nose.scale.set(1.6,1,1);PLANE.add(nose);
 const tailc=new THREE.Mesh(new THREE.ConeGeometry(1.6,5,16),W);tailc.rotation.z=Math.PI/2;tailc.position.x=-10.5;PLANE.add(tailc);
 PLANE.add(box(16.2,.5,3.3,BL,0,-.4,0));// belly stripe
 const glass=sph(1.15,new THREE.MeshStandardMaterial({color:'#bfe3f7',transparent:true,opacity:.28,roughness:.05}),6.8,1.45,0,16);glass.scale.set(1.7,.85,1);glass.castShadow=false;PLANE.add(glass);
 for(let k=0;k<9;k++)for(const z of [-1.62,1.62])PLANE.add(box(.6,.5,.05,std('#1d232b'),5.5-k*1.6,.45,z));
 const wing=box(4,.35,22,W,-.5,-.6,0);PLANE.add(wing);for(const z of [-11,11])PLANE.add(box(4,.36,.4,RD,-.5,-.6,z));
 for(const z of [-5,5]){const e=cyl(.8,.8,3.2,std('#c9d0d8',{metalness:.5,roughness:.3}),.6,-1.6,z,12);e.rotation.z=Math.PI/2;PLANE.add(e);}
 const fin=box(3.4,4.6,.3,BL,-10.6,2.6,0);fin.rotation.z=-.35;PLANE.add(fin);PLANE.add(box(2.6,.25,8,W,-11,.4,0));
 const lg=sign2('RDA','#1c4f9c','#ffffff',2.6,1.2);lg.position.set(-10.9,3,.17);PLANE.add(lg);const lg2=lg.clone();lg2.position.z=-.17;lg2.rotation.y=Math.PI;PLANE.add(lg2);
 const ln=sign2('RDA NORTH PACIFIC','#f4f6f8','#1c4f9c',9,.9);ln.position.set(.5,1.15,1.62);PLANE.add(ln);const ln2=ln.clone();ln2.position.z=-1.62;ln2.rotation.y=Math.PI;PLANE.add(ln2);}
PLANE.traverse(o=>{if(o.isMesh)o.castShadow=true;});
// pilot RDA (captain's hat) seen through the cockpit
const pilot=person({shirt:'#1c4f9c',hair:'#3b2a1c',skin:M.skin3,s:.32});{const h=pilot.userData.head;h.add(cyl(1.15,1.1,.5,std('#1d232b'),0,.75,0,14));h.add(box(1,.15,1.5,std('#1d232b'),.85,.55,0));h.add(box(.3,.32,.6,M.gold,1.1,.8,0));}
pilot.position.set(6.8,-.3,0);PLANE.add(pilot);
const TRAIL=[...Array(40)].map(()=>{const s=sph(.9,new THREE.MeshBasicMaterial({color:'#ffffff',transparent:true,opacity:.7}),0,0,0,6);s.castShadow=false;s.visible=false;scene.add(s);return s;});
// ---------- clouds along the route
function cloud(x,y,z,s){const g=new THREE.Group();const m=new THREE.MeshStandardMaterial({color:'#ffffff',roughness:1,flatShading:true});for(let k=0;k<7;k++){const p=new THREE.Mesh(new THREE.IcosahedronGeometry(s*(.6+((k*37)%10)/14),1),m);p.position.set((k-3)*s*.8,((k*13)%5)*s*.12,((k*7)%5-2)*s*.3);g.add(p);}g.position.set(x,y,z);scene.add(g);return g;}
const CLOUDS=[];for(let i=0;i<46;i++){const z=-600-i*130,x=((i*137)%500)-250;CLOUDS.push(cloud(x,70+((i*29)%60),z,10+((i*11)%14)));}
const WALL=[];for(let i=0;i<22;i++)WALL.push(cloud(-280+i*26,60+((i*17)%50),-6700-((i*7)%3)*20,26+((i*5)%10)));// the cloud bank just before the reveal
// ---------- window texture for the towers
const winTex=(()=>{const c=document.createElement('canvas');c.width=64;c.height=128;const x=c.getContext('2d');x.fillStyle='#ffffff';x.fillRect(0,0,64,128);
 for(let r=0;r<16;r++)for(let k=0;k<4;k++){x.fillStyle=((r*7+k*3)%5===0)?'#fff3b0':'#9fb8cc';x.fillRect(4+k*15,4+r*8,11,5);}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2,6);return t;})();
// ---------- a giant island city: towers, spires, a stadium, flying cars, a sky train
const TOWERC=['#dfe9f2','#9cc7e6','#7fb6dc','#f4ead2','#cfd8e0','#5f8fb8','#e9f0f5','#b8d8c8'].map(c=>new THREE.Color(c));
function megaIsland(cx,cz,R,n,{stadium=false,cars=0,train=false,seed=1}={}){const g=new THREE.Group();g.position.set(cx,0,cz);scene.add(g);
 const sand=cyl(R,R*1.06,8,M.sand,0,-4.5,0,64);sand.castShadow=false;g.add(sand);const gr=cyl(R*.95,R*.97,2,std('#5ea544'),0,-.4,0,64);gr.castShadow=false;g.add(gr);
 const geo=new THREE.BoxGeometry(1,1,1);geo.translate(0,.5,0);const mat=new THREE.MeshStandardMaterial({map:winTex,roughness:.35,metalness:.25,emissive:'#22303c',emissiveIntensity:.25});
 const im=new THREE.InstancedMesh(geo,mat,n);const dm=new THREE.Object3D();const TALL=[];let rnd=seed*9301;const r1=()=>{rnd=(rnd*9301+49297)%233280;return rnd/233280;};
 for(let i=0;i<n;i++){let a=r1()*Math.PI*2,d=Math.sqrt(r1())*R*.86;if(stadium){const sx=R*.42,sz=R*.18;if(Math.hypot(d*Math.cos(a)-sx,d*Math.sin(a)-sz)<R*.26){a+=Math.PI;}}
  const x=Math.cos(a)*d,z=Math.sin(a)*d,cen=1-d/(R*.86);const h=40+Math.pow(cen,1.6)*R*.42*(.5+r1())+r1()*60;const w=18+r1()*R*.03;
  dm.position.set(x,0,z);dm.scale.set(w,h,w*(.7+r1()*.6));dm.rotation.y=r1()*1.5;dm.updateMatrix();im.setMatrixAt(i,dm.matrix);im.setColorAt(i,TOWERC[Math.floor(r1()*TOWERC.length)]);if(h>R*.3)TALL.push([x,h,z,w]);}
 g.add(im);
 TALL.slice(0,30).forEach(([x,h,z,w])=>{const s=new THREE.Mesh(new THREE.ConeGeometry(w*.35,h*.25,6),std('#e9f0f5',{metalness:.6,roughness:.25}));s.position.set(x,h+h*.125,z);g.add(s);
  const b=sph(w*.12,new THREE.MeshBasicMaterial({color:'#ff4d4d'}),x,h+h*.25,z,6);g.add(b);});
 const out={g,R,cars:[],train:null,stad:null};
 if(stadium){const S=new THREE.Group();S.position.set(R*.42,0,R*.18);g.add(S);const SR=R*.15;
  {const w=new THREE.Mesh(new THREE.CylinderGeometry(SR,SR*1.04,SR*.42,48,1,true),std('#f4f6f8',{roughness:.4,side:THREE.DoubleSide}));w.position.y=SR*.21;S.add(w);}const bowl=new THREE.Mesh(new THREE.CylinderGeometry(SR*.94,SR*.62,SR*.4,48,1,true),std('#d63a3a',{side:THREE.DoubleSide}));bowl.position.y=SR*.23;S.add(bowl);
  const pitch=new THREE.Mesh(new THREE.CircleGeometry(SR*.6,40),std('#4fb043'));pitch.rotation.x=-Math.PI/2;pitch.position.y=SR*.04;S.add(pitch);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(SR*1.02,SR*.05,8,64),new THREE.MeshStandardMaterial({color:'#7fe6ff',emissive:'#7fe6ff',emissiveIntensity:1.4}));ring.rotation.x=Math.PI/2;ring.position.y=SR*.44;S.add(ring);
  for(let k=0;k<6;k++){const a=k/6*Math.PI*2;const m=cyl(2,2,SR*.7,M.metal,Math.cos(a)*SR*1.06,SR*.35,Math.sin(a)*SR*1.06,6);S.add(m);S.add(box(12,7,3,new THREE.MeshStandardMaterial({color:'#fffbe0',emissive:'#fff2a0',emissiveIntensity:1.5}),Math.cos(a)*SR*1.06,SR*.72,Math.sin(a)*SR*1.06));}
  const sg=sign2('100,000 SEATS','#1d232b','#7fe6ff',SR*.9,SR*.14);sg.position.set(0,SR*.3,SR*1.05);S.add(sg);out.stad=S;}
 for(let i=0;i<cars;i++){const c=new THREE.Group();const col=['#ff4d6d','#ffd23f','#3ddc97','#7fe6ff','#b07bff','#ffffff'][i%6];c.add(box(9,3,4.4,std(col,{roughness:.3,metalness:.4}),0,0,0));c.add(box(5,2,4,std('#bfe3f7',{roughness:.1}),-.5,2.2,0));
  c.add(box(1,1,4.6,new THREE.MeshBasicMaterial({color:'#fff6b0'}),4.6,0,0));c.add(box(.6,.6,5,new THREE.MeshBasicMaterial({color:'#7fe6ff'}),0,-1.8,0));c.scale.setScalar(1.6);
  c.userData={r:R*(.2+((i*37)%60)/100),h:120+((i*53)%260),sp:(.08+((i*7)%10)/60)*(i%2?1:-1),ph:i*1.7};g.add(c);out.cars.push(c);}
 if(train){const TR=R*.55,TH=150;const tr=new THREE.Mesh(new THREE.TorusGeometry(TR,3,6,128),std('#cfd8e0',{metalness:.5,roughness:.3}));tr.rotation.x=Math.PI/2;tr.position.y=TH;g.add(tr);
  for(let k=0;k<16;k++){const a=k/16*Math.PI*2;g.add(cyl(3,3,TH,std('#cfd8e0'),Math.cos(a)*TR,TH/2,Math.sin(a)*TR,6));}
  const cars2=[...Array(6)].map((_,k)=>{const b=box(30,9,10,std(k?'#ffffff':'#1c4f9c',{roughness:.3,metalness:.3}),0,0,0);b.add(box(26,3,10.2,std('#1d232b',{roughness:.1}),0,1.5,0));g.add(b);return b;});out.train={TR,TH,cars:cars2};}
 g.traverse(o=>{if(o.isMesh){o.castShadow=false;o.receiveShadow=false;}});return out;}
const MEGA=megaIsland(0,-9200,1500,620,{stadium:true,cars:70,train:true,seed:3});
const OTHERS=[[-5200,-14500,1300,260,7],[5600,-15500,1600,300,11],[-9800,-8600,1100,200,5],[9400,-9800,1200,220,13],[0,-20500,1800,320,17]].map(([x,z,R,n,s])=>megaIsland(x,z,R,n,{cars:14,seed:s}));
