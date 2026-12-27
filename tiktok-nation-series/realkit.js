// realkit.js: realistic environments for the doll-style documentaries.
// Physical sky + reflective ocean + HDR/sky image lighting + CC0 PBR textures (assets/, from Poly Haven via mirrors)
// and procedural props (palms, rocks, shrubs, tents, containers, luggage, lamps, buildings, aircraft).
import {THREE,scene,renderer,sun,bloom,gtao,SKY,CLOUDS,camera} from './xcore.js';
import {Sky} from 'three/addons/objects/Sky.js';
import {Water} from 'three/addons/objects/Water.js';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
export {RoundedBoxGeometry};
export const MGR=new THREE.LoadingManager();
const TL=new THREE.TextureLoader(MGR);
const TC={};
function tload(f,srgb,rep=[1,1]){const k=f+rep.join('x');if(!TC[k]){const t=TL.load('assets/'+f);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;t.repeat.set(...rep);if(srgb)t.colorSpace=THREE.SRGBColorSpace;TC[k]=t;}return TC[k];}
// identical simple materials are shared (fewer shader switches); materials with textures are always new
const memo=f=>{const C={};return (c,o={})=>{if(!Object.values(o).every(v=>v===null||typeof v!=='object'))return f(c,o);const k=c+JSON.stringify(o);return C[k]||(C[k]=f(c,o));};};
export const std=memo((c,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.8,metalness:0},o)));
export const phys=memo((c,o={})=>new THREE.MeshPhysicalMaterial(Object.assign({color:c,roughness:.3,metalness:0},o)));
// bake: merge every static mesh under a group into one mesh per material (thousands of draw calls -> a handful)
export function bake(g){g.updateMatrixWorld(true);const inv=new THREE.Matrix4().copy(g.matrixWorld).invert();const by=new Map();const rm=[];
 g.traverse(o=>{if(!o.isMesh||o.isInstancedMesh||Array.isArray(o.material)||o.children.length)return;
  const m=new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld);const geo=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();geo.applyMatrix4(m);
  for(const k of Object.keys(geo.attributes))if(!['position','normal','uv'].includes(k))geo.deleteAttribute(k);if(!geo.attributes.uv)geo.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.count*2),2));geo.morphAttributes={};geo.clearGroups();
  const k=o.material.uuid+'|'+o.castShadow;if(!by.has(k))by.set(k,{mat:o.material,geos:[],cast:o.castShadow,noOcc:true});const e=by.get(k);e.geos.push(geo);if(!o.userData.noOcc)e.noOcc=false;rm.push(o);});
 rm.forEach(o=>o.parent.remove(o));
 for(const e of by.values()){const me=new THREE.Mesh(mergeGeometries(e.geos,false),e.mat);me.castShadow=e.cast;me.receiveShadow=true;me.userData.noOcc=e.noOcc;g.add(me);}return g;}
// PBR material from a CC0 texture set: assets/<name>_diff.jpg + <name>_nor_gl.jpg
export function pbr(name,{rep=[1,1],color='#ffffff',rough=.85,metal=0,ns=1,o={}}={}){
 return new THREE.MeshStandardMaterial(Object.assign({map:tload(`${name}_diff.jpg`,true,rep),normalMap:tload(`${name}_nor_gl.jpg`,false,rep),normalScale:new THREE.Vector2(ns,ns),color,roughness:rough,metalness:metal},o));}
export function cvs(w,h,f,rep){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep);}return t;}
export function mesh(geo,mat,pos=[0,0,0],par=scene,shadow=true){const m=new THREE.Mesh(geo,mat);m.position.set(...pos);m.castShadow=shadow;m.receiveShadow=true;par.add(m);return m;}
export const box=(w,h,d,mat,pos,par)=>mesh(new THREE.BoxGeometry(w,h,d),mat,pos,par);
export const rbox=(w,h,d,r,mat,pos,par)=>mesh(new RoundedBoxGeometry(w,h,d,3,r),mat,pos,par);
export const cyl=(r1,r2,h,mat,pos,par,seg=24)=>mesh(new THREE.CylinderGeometry(r1,r2,h,seg),mat,pos,par);
export const grp=(pos=[0,0,0],par=scene)=>{const g=new THREE.Group();g.position.set(...pos);par.add(g);return g;};
let seed=7;export const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
// ---------------------------------------------------------------- look, sky, environments
export const sky=new Sky();sky.userData.noOcc=true;sky.scale.setScalar(1300);sky.material.depthWrite=false;scene.add(sky);
const SU=sky.material.uniforms;SU.turbidity.value=1.6;SU.rayleigh.value=3.0;SU.mieCoefficient.value=.0015;SU.mieDirectionalG.value=.8;
const pm=new THREE.PMREMGenerator(renderer);
export const ENV={};
export const sunDir=new THREE.Vector3();
function skyEnv(elev,az){const s=new Sky();s.scale.setScalar(100);const u=s.material.uniforms;['turbidity','rayleigh','mieCoefficient','mieDirectionalG'].forEach(k=>u[k].value=SU[k].value);
 const d=new THREE.Vector3().setFromSphericalCoords(1,THREE.MathUtils.degToRad(90-elev),THREE.MathUtils.degToRad(az));u.sunPosition.value.copy(d);
 const sc=new THREE.Scene();sc.add(s);const veil=new THREE.Mesh(new THREE.SphereGeometry(40,32,16),new THREE.MeshBasicMaterial({color:'#000',transparent:true,opacity:.42,side:THREE.BackSide,depthWrite:false}));sc.add(veil);return pm.fromScene(sc).texture;}
export function realLook(){renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=.62;SKY.visible=false;CLOUDS.visible=false;
 bloom.strength=.08;bloom.threshold=.95;bloom.radius=.4;gtao.blendIntensity=.85;gtao.updateGtaoMaterial({radius:.5,distanceExponent:1.4,thickness:1,scale:1,samples:8});
 sun.shadow.mapSize.set(2048,2048);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null;}sun.shadow.bias=-.0002;sun.shadow.normalBias=.03;sun.shadow.radius=3;Object.assign(sun.shadow.camera,{left:-16,right:16,top:16,bottom:-16,near:1,far:220});sun.shadow.camera.updateProjectionMatrix();
 ENV.day=skyEnv(38,25);ENV.gold=skyEnv(12,70);ENV.room=pm.fromScene(new RoomEnvironment(renderer),.03).texture;
 {const sc=new THREE.Scene();const g=new THREE.SphereGeometry(10,32,16);const c=[];const p=g.attributes.position;for(let i=0;i<p.count;i++){const k=(p.getY(i)/10+1)/2;const a=new THREE.Color('#06080d').lerp(new THREE.Color('#2a3a5e'),Math.pow(k,1.5));c.push(a.r,a.g,a.b);}g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));
  sc.add(new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.BackSide})));ENV.night=pm.fromScene(sc).texture;}
 scene.children.filter(o=>o.isHemisphereLight).forEach(h=>h.intensity=.25);}
export function loadHDR(key,file){return new Promise(r=>new RGBELoader(MGR).load('assets/'+file,t=>{t.mapping=THREE.EquirectangularReflectionMapping;ENV[key]=pm.fromEquirectangular(t).texture;ENV[key+'_bg']=t;r();}));}
// mood presets: where the sun sits, what lights the scene, what is behind it
const HEMI=()=>scene.children.find(o=>o.isHemisphereLight);
export function mood(kind,center){const c=center||new THREE.Vector3();sky.position.copy(camera.position);
 const set=(elev,az,col,int,env,expo,skyOn=true,fog=null)=>{sunDir.setFromSphericalCoords(1,THREE.MathUtils.degToRad(90-elev),THREE.MathUtils.degToRad(az));SU.sunPosition.value.copy(sunDir);
  sun.position.copy(c).addScaledVector(sunDir,90);sun.target.position.copy(c);sun.color.set(col);sun.intensity=int;scene.environment=env;sky.visible=skyOn;renderer.toneMappingExposure=expo;scene.fog=fog;};
 if(kind==='day')set(40,25,'#fff1dc',3.2,ENV.day,.6,true,new THREE.Fog('#a6cbe6',160,900));
 else if(kind==='gold')set(12,70,'#ffb46b',2.6,ENV.gold,.7,true,new THREE.Fog('#e8b98e',80,600));
 else if(kind==='night'){set(55,120,'#9fb4ff',.35,ENV.night,1.0,false,new THREE.FogExp2('#0b1020',.018));scene.background=ENV.nightBg||new THREE.Color('#05070d');}
 else if(kind==='room')set(42,25,'#fff0dc',2.2,ENV.room,.75,true,null);
 else if(kind==='stage'){set(60,180,'#ffffff',0,ENV.room,.9,false,null);scene.background=new THREE.Color('#05060a');}
 if(kind!=='night'&&kind!=='stage')scene.background=null;
 const h=HEMI();if(h)h.intensity=kind==='night'?.08:kind==='stage'?.05:.22;}
// ---------------------------------------------------------------- ocean
export function ocean(pos,size=1600,color='#0a6f86'){const n=tload('waternormals.jpg',false,[size/9,size/9]);const n2=n.clone();n2.needsUpdate=true;n2.repeat.set(size/23,size/23);
 // environment-lit sea: reflects the sky env (blue zenith), no mirror pass, see-through over the shallows
 const m=new THREE.MeshPhysicalMaterial({color,roughness:.06,metalness:0,normalMap:n,normalScale:new THREE.Vector2(.32,.32),clearcoat:1,clearcoatRoughness:.12,clearcoatNormalMap:n2,clearcoatNormalScale:new THREE.Vector2(.25,.25),transparent:true,opacity:.8,envMapIntensity:1.1});
 const w=new THREE.Mesh(new THREE.PlaneGeometry(size,size),m);w.rotation.x=-Math.PI/2;w.position.set(...pos);w.receiveShadow=true;w.userData.noOcc=true;scene.add(w);
 w.tick=t=>{n.offset.set(t*.004,t*.006);n2.offset.set(-t*.003,t*.002);};return w;}
// ---------------------------------------------------------------- terrain: subdivided ground with a height function and a wetness tint
export function terrain(w,d,seg,mat,hf,pos=[0,0,0],tint=null){const g=new THREE.PlaneGeometry(w,d,seg[0],seg[1]);g.rotateX(-Math.PI/2);const p=g.attributes.position;const col=[];
 for(let i=0;i<p.count;i++){const x=p.getX(i)+pos[0],z=p.getZ(i)+pos[2];p.setY(i,hf(x,z));const c=tint?tint(x,z):1;if(Array.isArray(c))col.push(...c);else col.push(c,c,c);}
 g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.computeVertexNormals();mat.vertexColors=true;const m=mesh(g,mat,pos,scene,false);return m;}
// ---------------------------------------------------------------- palm tree
const LEAF=cvs(256,1024,(x,w,h)=>{x.clearRect(0,0,w,h);x.strokeStyle='#6b5a2a';x.lineWidth=7;x.beginPath();x.moveTo(w/2,h);x.lineTo(w/2,0);x.stroke();
 for(let i=0;i<70;i++){const y=h*.03+i*(h*.95/70),L=(w*.47)*Math.sin(Math.PI*(.12+.88*i/70))**.6;for(const s of [-1,1]){const g=x.createLinearGradient(w/2,y,w/2+s*L,y-30);g.addColorStop(0,'#3d6b22');g.addColorStop(1,i%3?'#5f9a35':'#4f8a2c');
  x.strokeStyle=g;x.lineWidth=5+Math.random()*2;x.beginPath();x.moveTo(w/2,y);x.quadraticCurveTo(w/2+s*L*.5,y-18,w/2+s*L,y-40-Math.random()*20);x.stroke();}}});
const DEAD=cvs(256,1024,(x,w,h)=>{x.drawImage(LEAF.image,0,0);x.globalCompositeOperation='source-atop';x.fillStyle='rgba(150,110,50,.85)';x.fillRect(0,0,w,h);});
const ringM=new THREE.MeshStandardMaterial({color:'#7d6a50',roughness:1}),nutM=new THREE.MeshStandardMaterial({color:'#5b4a1f',roughness:.6});
const leafM=new THREE.MeshStandardMaterial({map:LEAF,alphaTest:.45,side:THREE.DoubleSide,roughness:.62,metalness:0});
const deadM=new THREE.MeshStandardMaterial({map:DEAD,alphaTest:.45,side:THREE.DoubleSide,roughness:.9});
function frondGeo(len,droop,fold){const g=new THREE.PlaneGeometry(1.25,len,4,22);g.translate(0,len/2,0);const p=g.attributes.position;
 for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),k=y/len;p.setZ(i,-droop*k*k*len*.55+Math.abs(x)*fold);p.setY(i,y*(1-.15*k*k));}g.computeVertexNormals();return g;}
let barkM;
export function palm(par,pos,s=1,lean=.25,dir=0){if(!barkM)barkM=pbr('bark_willow_02',{rep:[1,3],color:'#b9a58a',rough:.95,ns:1.6});
 const g=grp(pos,par);g.rotation.y=dir;const H=(6+rnd()*2.5)*s;const pts=[];for(let i=0;i<=12;i++){const k=i/12;pts.push(new THREE.Vector3(Math.sin(k*1.4)*lean*H*.45,k*H,0));}
 const cur=new THREE.CatmullRomCurve3(pts);for(let i=0;i<12;i++){const a=cur.getPoint(i/12),b=cur.getPoint((i+1)/12);const r0=(.2-.07*i/12)*s;
  const seg=cyl(r0*1.08,r0,a.distanceTo(b)+.02,barkM,[0,0,0],g,14);seg.position.copy(a).add(b).multiplyScalar(.5);seg.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.clone().sub(a).normalize());
  const ring=cyl(r0*1.12,r0*1.12,.04*s,ringM,[0,0,0],g,14);ring.position.copy(b);ring.quaternion.copy(seg.quaternion);}
 const top=cur.getPoint(1);const crown=grp([top.x,top.y,top.z],g);
 for(let i=0;i<16;i++){const dead=i>=13;const f=new THREE.Mesh(frondGeo((dead?2.4:3.2+rnd()*.8)*s,dead?2.2:.7+rnd()*.6,.35),dead?deadM:leafM);f.castShadow=true;
  const a=i*2.39996;f.rotation.order='YXZ';f.rotation.y=a;f.rotation.x=dead?2.6:(.55+rnd()*.7+(i%3)*.12);crown.add(f);}
 for(let i=0;i<5;i++){const c=mesh(new THREE.SphereGeometry(.12*s,14,10),nutM,[Math.cos(i*1.3)*.2*s,-.15*s,Math.sin(i*1.3)*.2*s],crown);}
 return g;}
// ---------------------------------------------------------------- rocks, shrubs, grass
export function rock(par,pos,s=1,mat){const g=new THREE.IcosahedronGeometry(1,3);const p=g.attributes.position;const o=rnd()*10;
 for(let i=0;i<p.count;i++){const v=new THREE.Vector3(p.getX(i),p.getY(i),p.getZ(i));const n=1+.22*Math.sin(v.x*3+o)*Math.cos(v.z*2.6+o)+.12*Math.sin(v.y*5+o*2);v.multiplyScalar(n);p.setXYZ(i,v.x,v.y*.62,v.z);}
 g.computeVertexNormals();const m=mesh(g,mat,pos,par);m.scale.setScalar(s);m.rotation.y=rnd()*6;return m;}
const SHRUBT=cvs(128,128,(x,w,h)=>{x.clearRect(0,0,w,h);for(let i=0;i<9;i++){x.fillStyle=['#2f5f1f','#3f7a2a','#4c8a30','#2a5219'][i%4];x.beginPath();const a=i/9*6.28;x.ellipse(64+Math.cos(a)*24,64+Math.sin(a)*24,26,12,a,0,7);x.fill();}});
const shrubM=new THREE.MeshStandardMaterial({map:SHRUBT,alphaTest:.5,side:THREE.DoubleSide,roughness:.8});
export function shrub(par,pos,s=1){const n=70,im=new THREE.InstancedMesh(new THREE.PlaneGeometry(.5,.5),shrubM,n);const d=new THREE.Object3D();
 for(let i=0;i<n;i++){const u=rnd()*6.28,v=Math.acos(2*rnd()-1)*.5,r=.55+rnd()*.25;d.position.set(Math.sin(v)*Math.cos(u)*r,Math.cos(v)*r*.8,Math.sin(v)*Math.sin(u)*r);d.rotation.set(rnd()*3,rnd()*3,rnd()*3);d.scale.setScalar(.8+rnd()*.6);d.updateMatrix();im.setMatrixAt(i,d.matrix);}
 im.castShadow=true;im.receiveShadow=true;im.position.set(...pos);im.scale.setScalar(s);im.userData.noOcc=true;par.add(im);return im;}
export function grassTufts(N,x0,x1,z0,z1,hf,skip=()=>false,col=['#7a8f3a','#8fa048','#6b7d33']){const bl=new THREE.PlaneGeometry(.05,.45,1,3);bl.translate(0,.22,0);const p=bl.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);p.setX(i,p.getX(i)*(1-y/.47));p.setZ(i,y*y*.5);}
 const im=new THREE.InstancedMesh(bl,new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.85}),N);const d=new THREE.Object3D(),c=new THREE.Color();let i=0,tries=0;
 while(i<N&&tries<N*5){tries++;const cx=x0+(x1-x0)*rnd(),cz=z0+(z1-z0)*rnd();if(skip(cx,cz))continue;for(let k=0;k<9&&i<N;k++,i++){const x=cx+(rnd()-.5)*.35,z=cz+(rnd()-.5)*.35;d.position.set(x,hf(x,z),z);d.rotation.set(0,rnd()*6.28,(rnd()-.5)*.5);d.scale.setScalar(.6+rnd()*.8);d.updateMatrix();im.setMatrixAt(i,d.matrix);im.setColorAt(i,c.set(col[i%col.length]));}}
 im.count=i;im.receiveShadow=true;im.userData.noOcc=true;scene.add(im);return im;}
// ---------------------------------------------------------------- canvas fabric + tents + mattresses
const FAB=cvs(256,256,(x,w,h)=>{x.fillStyle='#808080';x.fillRect(0,0,w,h);for(let i=0;i<w;i+=4){x.fillStyle=i%8?'#8a8a8a':'#767676';x.fillRect(i,0,2,h);x.fillRect(0,i,w,2);}},[6,6]);
export function canvasMat(color='#efece4',wet=false){return std(color,{roughness:wet?.35:.92,bumpMap:FAB,bumpScale:.6,side:THREE.DoubleSide});}
// disaster-relief tent: a white canvas box with a sagging gable roof, a door and guy ropes
const TDOOR=new THREE.MeshStandardMaterial({color:'#d9d5cb',roughness:.95}),TZIP=new THREE.MeshStandardMaterial({color:'#555'}),TROPE=new THREE.MeshStandardMaterial({color:'#cfc8b8',roughness:.9});
export function tent(par,pos,ry=0,mat){const g=grp(pos,par);g.rotation.y=ry;const W=2.6,D=3.2,Hw=1.55,Hr=2.35;mat=mat||canvasMat();
 const wall=(w,h,p,r)=>{const m=mesh(new THREE.PlaneGeometry(w,h,6,4),mat,p,g);m.rotation.y=r;const a=m.geometry.attributes.position;for(let i=0;i<a.count;i++)a.setZ(i,Math.sin((a.getX(i)/w+.5)*Math.PI)*-.04*(1-Math.abs(a.getY(i))/h*2));m.geometry.computeVertexNormals();return m;};
 wall(D,Hw,[-W/2,Hw/2,0],-Math.PI/2);wall(D,Hw,[W/2,Hw/2,0],Math.PI/2);wall(W,Hw,[0,Hw/2,-D/2],Math.PI);
 const gable=new THREE.Shape();gable.moveTo(-W/2,0);gable.lineTo(W/2,0);gable.lineTo(W/2,Hw);gable.lineTo(0,Hr);gable.lineTo(-W/2,Hw);gable.closePath();
 const fr=mesh(new THREE.ShapeGeometry(gable),mat,[0,0,D/2],g);const bk=mesh(new THREE.ShapeGeometry(gable),mat,[0,0,-D/2],g);bk.rotation.y=Math.PI;
 const sl=Math.hypot(W/2,Hr-Hw);for(const s of [-1,1]){const r=mesh(new THREE.PlaneGeometry(sl,D+.15,6,8),mat,[s*W/4,(Hw+Hr)/2,0],g);r.rotation.order='YXZ';r.rotation.x=-Math.PI/2;r.rotation.y=s>0?0:Math.PI;r.rotateY(0);
  r.rotation.set(-Math.PI/2,s*Math.atan2(Hr-Hw,W/2)*-1,0,'ZYX');r.rotation.set(0,0,0);r.lookAt(r.position.x+s*Math.sin(Math.atan2(W/2,Hr-Hw))*0,0,0);
  r.rotation.set(-Math.PI/2+0,0,0);r.rotateOnWorldAxis(new THREE.Vector3(0,0,1),s*-Math.atan2(Hr-Hw,W/2));r.position.set(s*W/4,(Hw+Hr)/2+.01,0);
  const a=r.geometry.attributes.position;for(let i=0;i<a.count;i++){const u=a.getX(i)/sl+.5,v=a.getY(i)/(D+.15)+.5;a.setZ(i,-.06*Math.sin(u*Math.PI)*Math.sin(v*Math.PI));}r.geometry.computeVertexNormals();}
 const door=mesh(new THREE.PlaneGeometry(.9,1.45),TDOOR,[0,.73,D/2+.012],g,false);
 const zip=box(.015,1.4,.01,TZIP,[0,.72,D/2+.016],g);
 const rope=TROPE;for(const s of [-1,1])for(const z of [-D/2+.3,D/2-.3]){const len=1.5;const r=cyl(.008,.008,len,rope,[s*(W/2+.55),Hw*.55,z],g,5);r.rotation.z=s*.95;}
 return g;}
const QUILT=cvs(256,256,(x,w,h)=>{x.fillStyle='#808080';x.fillRect(0,0,w,h);x.strokeStyle='#5a5a5a';x.lineWidth=5;for(let i=0;i<=w;i+=64){x.beginPath();x.moveTo(i,0);x.lineTo(i,h);x.stroke();x.beginPath();x.moveTo(0,i);x.lineTo(w,i);x.stroke();}},[2,4]);
export function mattress(par,pos,ry=0,wet=false){const m=rbox(1.9,.2,.92,.06,std(wet?'#aebdcc':'#e9eef3',{roughness:wet?.38:.85,bumpMap:QUILT,bumpScale:1.2}),pos,par);m.rotation.y=ry;return m;}
// ---------------------------------------------------------------- shipping container, suitcases, lamps, cones
export function container(par,pos,ry=0,color='#2f5f8c'){const g=grp(pos,par);g.rotation.y=ry;const L=6.06,W=2.44,H=2.59;const m=pbr('corrugated_iron_02',{rep:[4,1],color,rough:.6,metal:.1,ns:1.5});
 const side=(w,h,p,r)=>{const s=mesh(new THREE.PlaneGeometry(w,h),m,p,g);s.rotation.y=r;return s;};side(L,H,[0,H/2,W/2],0);side(L,H,[0,H/2,-W/2],Math.PI);side(W,H,[-L/2,H/2,0],-Math.PI/2);
 const roofM=pbr('corrugated_iron_02',{rep:[4,1],color,rough:.6,metal:.45});const rf=mesh(new THREE.PlaneGeometry(L,W),roofM,[0,H,0],g);rf.rotation.x=-Math.PI/2;
 const inside=std('#2a2d30',{roughness:.9});const fl=mesh(new THREE.PlaneGeometry(L,W),inside,[0,.02,0],g);fl.rotation.x=-Math.PI/2;
 const fm=std('#1f3550',{roughness:.6,metalness:.5});for(const [x,y,z,w,h,d] of [[0,.05,W/2,L,.1,.12],[0,H-.05,W/2,L,.1,.12],[0,.05,-W/2,L,.1,.12],[0,H-.05,-W/2,L,.1,.12]])box(w,h,d,fm,[x,y,z],g);
 for(const s of [-1,1]){const dr=mesh(new THREE.PlaneGeometry(W/2,H),m,[0,0,0],g);dr.material=m;dr.geometry.translate(W/4,0,0);dr.position.set(L/2,H/2,s*W/2);dr.rotation.y=s>0?.5*Math.PI+1.1:-.5*Math.PI-1.1+Math.PI;dr.rotation.y=s>0?Math.PI/2-1.25:Math.PI/2+1.25-Math.PI*0;dr.material.side=THREE.DoubleSide;
  if(s<0)dr.rotation.y=Math.PI/2+1.25+Math.PI;}
 return g;}
export function suitcase(par,pos,color,ry=0,lying=false){const g=grp(pos,par);g.rotation.y=ry;const m=phys(color,{roughness:.35,clearcoat:.6});
 rbox(.42,.62,.24,.05,m,[0,.36,0],g);for(const x of [-.12,.12])cyl(.025,.025,.05,std('#111'),[x,.03,.08],g,10);box(.02,.28,.02,std('#222',{metalness:.7,roughness:.3}),[0,.8,-.08],g);box(.18,.03,.03,std('#222'),[0,.94,-.08],g);
 box(.43,.012,.25,std('#2b2b2b'),[0,.5,0],g);if(lying){g.rotation.x=-Math.PI/2;g.position.y=.13;}return g;}
const GLOWT=cvs(64,64,x=>{const g=x.createRadialGradient(32,32,1,32,32,31);g.addColorStop(0,'rgba(255,248,225,1)');g.addColorStop(.25,'rgba(255,230,170,.6)');g.addColorStop(1,'rgba(255,220,150,0)');x.fillStyle=g;x.fillRect(0,0,64,64);});
export function glow(s=.5,col='#ffffff'){const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:GLOWT,color:col,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));sp.scale.setScalar(s);sp.userData.noOcc=true;return sp;}
export function lampPost(par,pos,on=true){const g=grp(pos,par);const m=std('#2b2e33',{metalness:.6,roughness:.45});cyl(.06,.08,4.2,m,[0,2.1,0],g,10);box(.7,.06,.08,m,[.3,4.15,0],g);
 const head=box(.32,.1,.2,m,[.62,4.08,0],g);const bulb=mesh(new THREE.BoxGeometry(.26,.02,.14),new THREE.MeshStandardMaterial({color:'#fff5d6',emissive:'#ffdf9e',emissiveIntensity:on?6:0}),[.62,4.02,0],g,false);
 const L=new THREE.PointLight('#ffd89a',on?22:0,16,1.8);L.position.set(.62,3.9,0);g.add(L);const gl=glow(1.1);gl.position.set(.62,3.95,0);g.add(gl);g.userData={L,gl,bulb};return g;}
export function cone(par,pos){const g=grp(pos,par);mesh(new THREE.ConeGeometry(.17,.62,20),std('#ff5a1f',{roughness:.5}),[0,.33,0],g);cyl(.18,.18,.06,std('#ff5a1f'),[0,.48,0],g).scale.set(.75,1,.75);box(.4,.03,.4,std('#222'),[0,.015,0],g);return g;}
// ---------------------------------------------------------------- buildings
const WIN=(lit)=>cvs(256,256,(x,w,h)=>{x.fillStyle='#e9dcc6';x.fillRect(0,0,w,h);for(let j=0;j<4;j++)for(let i=0;i<4;i++){const g=x.createLinearGradient(0,0,0,48);const on=lit&&Math.random()<.45;
 g.addColorStop(0,on?'#ffd58a':'#4d6f8f');g.addColorStop(1,on?'#f3b45c':'#22394f');x.fillStyle=g;x.fillRect(14+i*62,14+j*62,40,46);x.fillStyle='rgba(255,255,255,.18)';x.fillRect(14+i*62,14+j*62,40,4);}});
const LITW=cvs(256,256,(x,w,h)=>{x.fillStyle='#000';x.fillRect(0,0,w,h);for(let j=0;j<4;j++)for(let i=0;i<4;i++)if(Math.random()<.3){x.fillStyle=['#ffd58a','#ffe7b8','#f3b45c'][(i+j)%3];x.fillRect(14+i*62,14+j*62,40,46);}});
export const RESORTMATS=[];
export function resortBlock(par,pos,w,floors,d,lit=false){const g=grp(pos,par);const H=floors*3.1;const tex=WIN(false);tex.wrapS=tex.wrapT=THREE.RepeatWrapping;tex.repeat.set(w/3,floors/1.33);const em=LITW.clone();em.needsUpdate=true;em.wrapS=em.wrapT=THREE.RepeatWrapping;em.repeat.copy(tex.repeat);
 const wall=new THREE.MeshStandardMaterial({map:tex,roughness:.75,emissiveMap:em,emissive:'#ffffff',emissiveIntensity:0});RESORTMATS.push(wall);box(w,H,d,wall,[0,H/2,0],g);
 const tile=std('#b5562f',{roughness:.8});box(w+.6,.35,d+.6,tile,[0,H+.17,0],g);const rail=std('#f4efe6',{roughness:.6});
 for(let f=1;f<floors;f++)box(w+.15,.12,.9,rail,[0,f*3.1,d/2+.42],g);return g;}
export function cityTower(par,pos,w,h,d,lit=.5,col='#9aa7b4'){const t=cvs(128,256,(x,W,H)=>{x.fillStyle='#2a3440';x.fillRect(0,0,W,H);for(let j=0;j<32;j++)for(let i=0;i<8;i++){x.fillStyle=Math.random()<lit?['#ffd9a0','#ffe9c4','#f9c780'][i%3]:'#33414f';x.fillRect(3+i*16,3+j*8,11,5);}});
 t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(Math.max(1,w/6),Math.max(1,h/24));const m=new THREE.MeshStandardMaterial({map:t,emissiveMap:t,emissive:'#ffffff',emissiveIntensity:.35,roughness:.4,metalness:.3,color:col});return box(w,h,d,m,[pos[0],h/2,pos[2]],par);}
// ---------------------------------------------------------------- aircraft (regional jet)
export function jet(par,pos,ry=0){const g=grp(pos,par);g.rotation.y=ry;const body=phys('#f6f7f8',{roughness:.25,clearcoat:1,clearcoatRoughness:.1});const blue=phys('#1d4f8a',{roughness:.3,clearcoat:1});
 const prof=[[0,-7.2],[.5,-7],[.95,-6.3],[1.25,-5],[1.3,-3],[1.3,4.5],[1.1,6.2],[.55,7.6],[.2,8.2],[0,8.3]].map(([r,y])=>new THREE.Vector2(r,y));
 const f=mesh(new THREE.LatheGeometry(prof,40),body,[0,2.1,0],g);f.rotation.z=-Math.PI/2;f.scale.set(1,1,.95);
 const stripe=mesh(new THREE.CylinderGeometry(1.312,1.312,10.5,40,1,true,Math.PI*.55,Math.PI*.9),blue,[.3,2.1,0],g);stripe.rotation.z=-Math.PI/2;stripe.scale.set(1,1,.95);
 const wm=new THREE.MeshStandardMaterial({color:'#111820',roughness:.1,metalness:.6});for(let i=0;i<16;i++)for(const s of [-1,1]){const w=mesh(new THREE.CircleGeometry(.11,14),wm,[-4.8+i*.62,2.45,s*1.255],g,false);w.rotation.y=s>0?0:Math.PI;w.scale.y=1.3;}
 const ck=mesh(new THREE.SphereGeometry(.6,20,12,0,Math.PI*2,0,Math.PI/2),wm,[-6.4,2.55,0],g,false);ck.scale.set(1.3,.45,1.3);
 const wing=new THREE.Shape();wing.moveTo(0,0);wing.lineTo(2.6,0);wing.lineTo(1.2,8);wing.lineTo(.4,8);wing.closePath();
 for(const s of [-1,1]){const wg=mesh(new THREE.ExtrudeGeometry(wing,{depth:.16,bevelEnabled:true,bevelSize:.05,bevelThickness:.05,bevelSegments:2}),body,[-1,1.55,0],g);wg.rotation.x=s*Math.PI/2;if(s<0)wg.scale.z=-1;
  const eng=cyl(.5,.45,2.2,std('#d9dde1',{metalness:.5,roughness:.3}),[-1.6,1.25,s*3.2],g,28);eng.rotation.z=Math.PI/2;mesh(new THREE.CircleGeometry(.43,24),std('#15181b',{roughness:.4,metalness:.7}),[-2.71,1.25,s*3.2],g,false).rotation.y=-Math.PI/2;}
 const fin=new THREE.Shape();fin.moveTo(0,0);fin.lineTo(2.8,0);fin.lineTo(3.4,3.6);fin.lineTo(2.3,3.6);fin.closePath();const fn=mesh(new THREE.ExtrudeGeometry(fin,{depth:.14,bevelEnabled:false}),blue,[5.2,2.9,-.07],g);
 const tp=new THREE.Shape();tp.moveTo(0,0);tp.lineTo(1.6,0);tp.lineTo(1.2,3);tp.lineTo(.7,3);tp.closePath();for(const s of [-1,1]){const t=mesh(new THREE.ExtrudeGeometry(tp,{depth:.08,bevelEnabled:false}),body,[6.4,2.6,0],g);t.rotation.x=s*Math.PI/2;if(s<0)t.scale.z=-1;}
 const gear=std('#222',{roughness:.5});for(const [x,z] of [[-5.6,0],[.2,1.3],[.2,-1.3]]){cyl(.06,.06,1,std('#9aa0a6',{metalness:.8,roughness:.3}),[x,.95,z],g,8);const tire=cyl(.36,.36,.28,gear,[x,.36,z],g,20);tire.rotation.x=Math.PI/2;}
 const door=box(.04,1.7,.85,std('#e1e4e8',{roughness:.3}),[-4.9,2.1,1.24],g);door.rotation.y=Math.PI/2;
 g.userData.door=new THREE.Vector3(-4.9,1.3,1.3);return g;}
// ---------------------------------------------------------------- rain
export function rain(N=2600,area=[26,10,18]){const geo=new THREE.BoxGeometry(.008,.55,.008);const im=new THREE.InstancedMesh(geo,new THREE.MeshBasicMaterial({color:'#c9d8ee',transparent:true,opacity:.42,depthWrite:false}),N);im.userData.noOcc=true;im.frustumCulled=false;scene.add(im);
 const P=[...Array(N)].map(()=>[(rnd()-.5)*area[0],rnd()*area[1],(rnd()-.5)*area[2],.75+rnd()*.5]);const d=new THREE.Object3D();
 im.at=(t,c)=>{P.forEach(([x,y,z,s],i)=>{d.position.set(c.x+x,((y-t*12*s)%area[1]+area[1])%area[1],c.z+z);d.rotation.set(0,0,.1);d.updateMatrix();im.setMatrixAt(i,d.matrix);});im.instanceMatrix.needsUpdate=true;};return im;}
