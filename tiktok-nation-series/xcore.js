// Shared 3D engine for the backyard-engineering explainers (extracted from deeppool.html).
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const $=id=>document.getElementById(id);
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2,easeOut=x=>1-Math.pow(1-x,3),lerp=(a,b,k)=>a+(b-a)*k;
const v3=(x,y,z)=>new THREE.Vector3(x,y,z);
const PR=1.35; // supersampling: rendered at 1458x2592, shown at 1080x1920
const renderer=new THREE.WebGLRenderer({canvas:$('c'),antialias:true,preserveDrawingBuffer:true});renderer.setPixelRatio(PR);renderer.setSize(1080,1920,true);
renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=.85;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
const scene=new THREE.Scene();
const pm=new THREE.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(renderer),.04).texture;
const SKYTEX=(()=>{const c=document.createElement('canvas');c.width=4;c.height=512;const x=c.getContext('2d');const g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,'#2f7fd0');g.addColorStop(.55,'#8cc8f0');g.addColorStop(1,'#e6f3fb');x.fillStyle=g;x.fillRect(0,0,4,512);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;})();
const SKY=new THREE.Mesh(new THREE.SphereGeometry(900,32,16),new THREE.MeshBasicMaterial({map:SKYTEX,side:THREE.BackSide,fog:false}));scene.add(SKY);const CLOUDS=new THREE.Group();scene.add(CLOUDS);
scene.background=new THREE.Color('#8cc8f0');scene.fog=new THREE.Fog('#d6ebf7',150,520);
for(let i=0;i<9;i++){const g=new THREE.Group();const m=new THREE.MeshStandardMaterial({color:'#ffffff',roughness:1,emissive:'#ffffff',emissiveIntensity:.25,fog:false});for(let k=0;k<6;k++){const s=new THREE.Mesh(new THREE.SphereGeometry(8+Math.random()*7,16,10),m);s.position.set((k-3)*9,Math.random()*4,Math.random()*6);s.scale.y=.6;g.add(s);}
 g.position.set(-300+i*80,140+(i%3)*30,-500-(i%2)*120);CLOUDS.add(g);}
const camera=new THREE.PerspectiveCamera(42,1080/1920,.1,1500);
scene.add(new THREE.HemisphereLight('#e2f2ff','#6b5a3a',.6));
const sun=new THREE.DirectionalLight('#fff1dc',2.8);sun.position.set(40,70,45);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);
Object.assign(sun.shadow.camera,{left:-42,right:42,top:42,bottom:-42,near:5,far:200});sun.shadow.bias=-.00025;sun.shadow.normalBias=.025;sun.shadow.radius=3;scene.add(sun);scene.add(sun.target);
const composer=new EffectComposer(renderer);composer.setPixelRatio(PR);composer.setSize(1080,1920);composer.addPass(new RenderPass(scene,camera));
const gtao=new GTAOPass(scene,camera,1080*PR,1920*PR);gtao.updateGtaoMaterial({radius:.6,distanceExponent:1.5,thickness:1.2,scale:1.2,samples:12});gtao.blendIntensity=.85;composer.addPass(gtao);
const bloom=new UnrealBloomPass(new THREE.Vector2(1080*PR,1920*PR),.5,.35,2.0);composer.addPass(bloom);
composer.addPass(new OutputPass());
const grade=new ShaderPass({uniforms:{tDiffuse:{value:null},amt:{value:.32}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'uniform sampler2D tDiffuse;uniform float amt;varying vec2 vUv;void main(){vec4 c=texture2D(tDiffuse,vUv);vec2 d=vUv-.5;float v=1.-dot(d,d)*amt*2.;c.rgb=mix(vec3(dot(c.rgb,vec3(.299,.587,.114))),c.rgb,1.08);c.rgb=(c.rgb-.5)*1.05+.5;gl_FragColor=vec4(c.rgb*v,c.a);}'});composer.addPass(grade);
const std=(c,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.8,envMapIntensity:.45},o));
const phys=(c,o={})=>new THREE.MeshPhysicalMaterial(Object.assign({color:c,roughness:.4,envMapIntensity:.6},o));
const mesh=(g,m,x=0,y=0,z=0)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;return o;};
const box=(w,h,d,m,x,y,z)=>mesh(new THREE.BoxGeometry(w,h,d),m,x,y,z);
const rbox=(w,h,d,r,m,x,y,z)=>mesh(new RoundedBoxGeometry(w,h,d,3,r),m,x,y,z);
const cyl=(r1,r2,h,m,x,y,z,s=20)=>mesh(new THREE.CylinderGeometry(r1,r2,h,s),m,x,y,z);
const sph=(r,m,x,y,z,s=20)=>mesh(new THREE.SphereGeometry(r,s,Math.max(8,s*.7|0)),m,x,y,z);
const tube=(pts,r,m,seg=40,rs=8)=>mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),seg,r,rs),m,0,0,0);
const rnd=(()=>{let s=1234567;return()=>{s=(s*16807)%2147483647;return s/2147483647;};})();
function texSet(size,draw,rx=1,ry=1,strength=2.2){const c=document.createElement('canvas');c.width=c.height=size;const x=c.getContext('2d');draw(x,size,size);
 const map=new THREE.CanvasTexture(c);map.colorSpace=THREE.SRGBColorSpace;
 const d=x.getImageData(0,0,size,size).data,n=document.createElement('canvas');n.width=n.height=size;const nx=n.getContext('2d'),o=nx.createImageData(size,size);
 const L=(i,j)=>{i=(i+size)%size;j=(j+size)%size;const k=(j*size+i)*4;return (d[k]*.3+d[k+1]*.59+d[k+2]*.11)/255;};
 for(let j=0;j<size;j++)for(let i=0;i<size;i++){const dx=(L(i+1,j)-L(i-1,j))*strength,dy=(L(i,j+1)-L(i,j-1))*strength;const l=Math.hypot(dx,dy,1);const k=(j*size+i)*4;o.data[k]=(-dx/l*.5+.5)*255;o.data[k+1]=(dy/l*.5+.5)*255;o.data[k+2]=(1/l*.5+.5)*255;o.data[k+3]=255;}
 nx.putImageData(o,0,0);const normal=new THREE.CanvasTexture(n);for(const t of [map,normal]){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;}return {map,normal};}
function speckle(x,w,h,base,spots,n,rmin,rmax,stones=0){x.fillStyle=base;x.fillRect(0,0,w,h);for(let i=0;i<n;i++){x.fillStyle=spots[i%spots.length];x.globalAlpha=.2+rnd()*.65;x.beginPath();x.ellipse(rnd()*w,rnd()*h,rmin+rnd()*(rmax-rmin),rmin+rnd()*(rmax-rmin)*.7,rnd()*3,0,7);x.fill();}
 for(let i=0;i<stones;i++){const sx=rnd()*w,sy=rnd()*h,r=4+rnd()*14;const g=x.createRadialGradient(sx-r*.3,sy-r*.3,1,sx,sy,r);g.addColorStop(0,'#d8d2c6');g.addColorStop(.6,'#8f877b');g.addColorStop(1,'rgba(40,35,30,.9)');x.globalAlpha=.95;x.fillStyle=g;x.beginPath();x.ellipse(sx,sy,r,r*(.6+rnd()*.4),rnd()*3,0,7);x.fill();}x.globalAlpha=1;}
const TX={
 top:texSet(1024,(x,w,h)=>{speckle(x,w,h,'#4a3524',['#3a2a1c','#5a412b','#2e2116','#6b5236'],14000,1,4,30);for(let i=0;i<70;i++){x.strokeStyle=`rgba(${110+rnd()*40|0},${80+rnd()*30|0},50,.7)`;x.lineWidth=1+rnd()*3;x.beginPath();let px=rnd()*w,py=rnd()*h*.4;x.moveTo(px,py);for(let k=0;k<6;k++){px+=rnd()*40-20;py+=rnd()*30;x.lineTo(px,py);}x.stroke();}}),
 clay:texSet(1024,(x,w,h)=>{speckle(x,w,h,'#b06a3a',['#9a5a2f','#c27b46','#8a4f28','#d08c55','#7a7066'],16000,1,5,40);for(let y=0;y<h;y+=40+rnd()*60){x.fillStyle=`rgba(${rnd()>.5?255:60},120,60,.08)`;x.fillRect(0,y,w,6+rnd()*14);}}),
 sand:texSet(1024,(x,w,h)=>{speckle(x,w,h,'#c8a873',['#b89764','#d6b985','#a88a5a','#8a7a66','#e0c99a'],22000,.8,3.5,60);}),
 rock:texSet(1024,(x,w,h)=>{speckle(x,w,h,'#7d7a74',['#6a6761','#8f8b84','#55524d','#a29e96','#4a4743'],9000,2,9,140);for(let i=0;i<40;i++){x.strokeStyle='rgba(30,28,25,.55)';x.lineWidth=1+rnd()*2;x.beginPath();let px=rnd()*w,py=rnd()*h;x.moveTo(px,py);for(let k=0;k<5;k++){px+=rnd()*60-30;py+=rnd()*60-30;x.lineTo(px,py);}x.stroke();}},1,1,3),
 conc:texSet(1024,(x,w,h)=>{speckle(x,w,h,'#bab7af',['#a9a69e','#c6c3bb','#9d9a92','#d2cfc8','#8f8c85'],26000,.5,2.2);for(let i=0;i<30;i++){x.fillStyle='rgba(60,60,60,.35)';x.beginPath();x.arc(rnd()*w,rnd()*h,1+rnd()*2.5,0,7);x.fill();}
  for(let i=0;i<5;i++){x.strokeStyle='rgba(70,70,70,.25)';x.lineWidth=1;x.beginPath();let px=rnd()*w,py=rnd()*h;x.moveTo(px,py);for(let k=0;k<8;k++){px+=rnd()*30-15;py+=rnd()*30-10;x.lineTo(px,py);}x.stroke();}},1,1,1.6),
 grass:texSet(1024,(x,w,h)=>{speckle(x,w,h,'#4f8d31',['#437c29','#62a83f','#73b84b','#356a1f','#86c45a','#5b9a37'],60000,.6,2.4);}),
 road:texSet(1024,(x,w,h)=>{speckle(x,w,h,'#3b3e43',['#2f3236','#4a4d53','#26292c','#5b5e63'],50000,.4,1.6);}),
 wood:texSet(512,(x,w,h)=>{x.fillStyle='#a8754a';x.fillRect(0,0,w,h);for(let i=0;i<110;i++){x.strokeStyle=`rgba(80,45,20,${.12+rnd()*.3})`;x.lineWidth=1+rnd()*2;x.beginPath();const xx=rnd()*w;x.moveTo(xx,0);x.bezierCurveTo(xx+rnd()*14-7,h*.3,xx+rnd()*14-7,h*.6,xx,h);x.stroke();}for(let i=0;i<6;i++){x.fillStyle='rgba(70,40,18,.5)';x.beginPath();x.ellipse(rnd()*w,rnd()*h,4+rnd()*6,8+rnd()*10,0,0,7);x.fill();}}),
 siding:texSet(512,(x,w,h)=>{x.fillStyle='#f3f1ea';x.fillRect(0,0,w,h);for(let y=0;y<h;y+=32){const g=x.createLinearGradient(0,y,0,y+32);g.addColorStop(0,'#fbfaf6');g.addColorStop(.85,'#e6e3da');g.addColorStop(1,'#bdb9ae');x.fillStyle=g;x.fillRect(0,y,w,32);}},3,3,3),
 roof:texSet(512,(x,w,h)=>{x.fillStyle='#33373d';x.fillRect(0,0,w,h);for(let y=0;y<h;y+=24)for(let xx=(y/24%2)*20;xx<w;xx+=40){const v=30+rnd()*35|0;x.fillStyle=`rgb(${v},${v+3},${v+8})`;x.fillRect(xx+1,y+1,38,21);x.fillStyle='rgba(0,0,0,.45)';x.fillRect(xx,y+20,40,4);}},4,4,3),
 brick:texSet(512,(x,w,h)=>{x.fillStyle='#cfc8bb';x.fillRect(0,0,w,h);for(let y=0;y<h;y+=26)for(let xx=(y/26%2)*30;xx<w;xx+=60){x.fillStyle=`rgb(${150+rnd()*40|0},${70+rnd()*25|0},${50+rnd()*20|0})`;x.fillRect(xx+2,y+2,56,22);}}),
 tile:texSet(512,(x,w,h)=>{x.fillStyle='#eaf5f8';x.fillRect(0,0,w,h);for(let j=0;j<16;j++)for(let i=0;i<16;i++){x.fillStyle=`rgb(${220+rnd()*20|0},${238+rnd()*12|0},244)`;x.fillRect(i*32+2,j*32+2,28,28);}},6,6),
 paver:texSet(512,(x,w,h)=>{x.fillStyle='#8f8a82';x.fillRect(0,0,w,h);for(let j=0;j<8;j++)for(let i=0;i<8;i++){const v=170+rnd()*35|0;x.fillStyle=`rgb(${v},${v-6},${v-14})`;x.fillRect(i*64+3,j*64+3,58,58);}},2,2),
};
const tset=(T,rx,ry,o={})=>{const m=T.map.clone(),n=T.normal.clone();m.needsUpdate=n.needsUpdate=true;m.repeat.set(rx,ry);n.repeat.set(rx,ry);return std('#ffffff',Object.assign({map:m,normalMap:n,normalScale:new THREE.Vector2(1,1)},o));};
const ripple=texSet(512,(x,w,h)=>{x.fillStyle='#808080';x.fillRect(0,0,w,h);for(let i=0;i<900;i++){const sx=rnd()*w,sy=rnd()*h,r=10+rnd()*30;const g=x.createRadialGradient(sx,sy,0,sx,sy,r);g.addColorStop(0,'rgba(255,255,255,.35)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.beginPath();x.ellipse(sx,sy,r,r*(.5+rnd()*.5),0,0,7);x.fill();}},2,2,5);
// ---------- people: complete, jointed bodies, hands, feet, faces, hair
function limbSeg(r1,r2,l,m){const g=new THREE.Group();g.add(mesh(new THREE.CylinderGeometry(r2,r1,l,14),m,0,-l/2,0));g.add(sph(r1,m,0,0,0,14));return g;}
function human({skin='#e8b48f',top='#2d6cdf',bottom='#1d2a3a',hair='#3b2a1c',suit=null,bare=false,sun=false}={}){const g=new THREE.Group();const sk=std(skin,{roughness:.55});
 const tp=bare?sk:std(top,{roughness:.7}),bt=std(bottom,{roughness:.75});const body=suit?std(suit,{roughness:.45}):null;
 const prof=[[0,0],[.15,0],[.165,.12],[.15,.28],[.17,.45],[.2,.6],[.19,.66],[.08,.72],[0,.72]].map(([x,y])=>new THREE.Vector2(x,y));
 const torso=mesh(new THREE.LatheGeometry(prof,22),body||tp,0,.92,0);torso.scale.set(1,1,.68);g.add(torso);
 const pelvis=mesh(new THREE.SphereGeometry(.165,18,12),body||bt,0,.95,0);pelvis.scale.set(1,.75,.72);g.add(pelvis);
 g.add(cyl(.05,.055,.1,sk,0,1.68,0,12));
 const head=new THREE.Group();head.position.set(0,1.79,0);g.add(head);const hd=sph(.12,sk,0,0,0,28);hd.scale.set(.92,1.08,1);head.add(hd);
 const hr=mesh(new THREE.SphereGeometry(.127,28,18,0,Math.PI*2,0,Math.PI/1.8),std(hair,{roughness:.9}),0,.025,-.012);hr.scale.set(.95,1.05,1.05);hr.rotation.x=-.28;head.add(hr);
 for(const x of [-.042,.042]){head.add(sph(.019,std('#ffffff',{roughness:.2}),x,.02,.104,12));head.add(sph(.01,std('#3b2a1c'),x,.02,.12,10));head.add(box(.035,.008,.01,std(hair),x,.05,.108));head.add(sph(.025,sk,x*2.65,0,0,10));}
 const nose=mesh(new THREE.ConeGeometry(.016,.045,8),sk,0,-.01,.12);nose.rotation.x=Math.PI/2;head.add(nose);head.add(box(.045,.01,.01,std('#a0524a'),0,-.055,.108));
 if(sun)head.add(box(.13,.035,.02,std('#111',{roughness:.1,metalness:.5}),0,.02,.125));
 const arms=[-1,1].map(sd=>{const up=limbSeg(.052,.045,.3,body||tp);up.position.set(sd*.215,1.56,0);g.add(up);const lo=limbSeg(.043,.036,.27,body||sk);lo.position.set(0,-.3,0);up.add(lo);
  const hand=sph(.045,sk,0,-.3,0,12);hand.scale.set(.8,1.2,.5);lo.add(hand);return {up,lo};});
 const legs=[-1,1].map(sd=>{const up=limbSeg(.085,.065,.44,body||bt);up.position.set(sd*.095,.92,0);g.add(up);const lo=limbSeg(.062,.045,.42,body||sk);lo.position.set(0,-.44,0);up.add(lo);
  lo.add(rbox(.09,.06,.24,.025,body?std('#111'):sk,0,-.44,.06));return {up,lo};});
 g.userData={arms,legs,head,torso};g.traverse(o=>{if(o.isMesh)o.castShadow=true;});return g;}
function diver(){const h=human({skin:'#f0c8a8',suit:'#15191f',hair:'#c9a86a'});const U=h.userData;
 h.add(rbox(.34,.46,.3,.06,std('#2b2f36',{roughness:.6}),0,1.3,0));
 const tank=new THREE.Group();const tm=std('#f2c230',{metalness:.55,roughness:.3});tank.add(cyl(.095,.095,.62,tm,0,0,0,22));tank.add(sph(.095,tm,0,.31,0,16));tank.add(cyl(.035,.035,.08,std('#aab',{metalness:.9,roughness:.2}),0,.42,0,10));
 tank.position.set(0,1.32,-.22);h.add(tank);h.add(box(.36,.06,.32,std('#222'),0,.97,0));for(const x of [-.12,0,.12])h.add(box(.07,.07,.08,std('#555',{metalness:.6}),x,.97,.17));
 h.add(tube([v3(0,1.74,-.22),v3(.14,1.72,-.06),v3(.1,1.74,.1),v3(.02,1.76,.14)],.018,std('#111'),20,6));
 U.head.add(rbox(.2,.085,.07,.025,phys('#9fe3ff',{transparent:true,opacity:.55,roughness:.03}),0,.025,.1));U.head.add(box(.24,.025,.2,std('#111'),0,.025,0));U.head.add(cyl(.025,.025,.04,std('#111'),0,-.06,.12,10).rotateX(Math.PI/2));
 U.legs.forEach(l=>l.lo.add(rbox(.17,.025,.48,.01,std('#1e3a8a',{roughness:.5}),0,-.48,.25)));return h;}
function swim(D,t,x,y,z,dir=1,ph=0){D.visible=true;D.position.set(x,y,z);D.rotation.set(0,dir>0?0:Math.PI,-Math.PI/2+Math.sin(t*1.3+ph)*.08);
 const U=D.userData;U.legs.forEach((l,j)=>{const s=Math.sin(t*6+ph+j*Math.PI);l.up.rotation.x=s*.32;l.lo.rotation.x=Math.max(0,-s)*.5+.1;});
 U.arms.forEach((a,j)=>{a.up.rotation.x=0;a.up.rotation.z=(j?-1:1)*.15;a.lo.rotation.x=-.2;});U.head.rotation.x=-.45;}
function house(w,d,h,x,z,trim='#ffffff',garage=false){const g=new THREE.Group();const sid=tset(TX.siding,w/3,h/3,{roughness:.8});
 g.add(box(w,h,d,sid,0,h/2,0));g.add(box(w+.1,.6,d+.1,tset(TX.brick,w/2,.3),0,.3,0));
 const sh=new THREE.Shape();sh.moveTo(-w/2-.6,0);sh.lineTo(w/2+.6,0);sh.lineTo(0,h*.38);sh.closePath();const rg=new THREE.ExtrudeGeometry(sh,{depth:d+1.2,bevelEnabled:false});rg.translate(0,0,-(d+1.2)/2);
 g.add(mesh(rg,tset(TX.roof,4,4,{roughness:.85}),0,h,0));const tr=std(trim,{roughness:.5});
 const gut=std('#e9e9e4',{metalness:.3,roughness:.4});g.add(box(w+1.3,.18,.2,gut,0,h-.05,d/2+.65));for(const s of [-1,1])g.add(cyl(.07,.07,h,gut,s*(w/2+.45),h/2,d/2+.62,10));
 const glass=phys('#8fbcd4',{roughness:.04,metalness:.15,clearcoat:1,envMapIntensity:1.5});
 for(const fy of [h*.27,h*.72])for(let i=0;i<4;i++){const wx=-w/2+w*(i+.5)/4;if(fy<h/2&&(i===1||(garage&&i>=2)))continue;g.add(box(1.3,1.6,.12,tr,wx,fy,d/2+.04));g.add(box(1.08,1.38,.14,glass,wx,fy,d/2+.05));g.add(box(.05,1.38,.16,tr,wx,fy,d/2+.06));g.add(box(1.08,.05,.16,tr,wx,fy,d/2+.06));
  g.add(box(1.5,.1,.3,tr,wx,fy-.85,d/2+.14));for(const s of [-1,1]){g.add(box(.36,1.6,.07,std('#2b3a4a',{roughness:.6}),wx+s*.86,fy,d/2+.05));for(let k=0;k<6;k++)g.add(box(.3,.03,.08,std('#22303e'),wx+s*.86,fy-.6+k*.24,d/2+.08));}}
 const dx=-w/2+w*1.5/4;g.add(box(1.25,2.35,.14,std('#7a2e2e',{roughness:.45}),dx,1.17,d/2+.06));for(let k=0;k<2;k++)for(let j=0;j<2;j++)g.add(box(.42,.75,.03,std('#6c2626'),dx-.23+j*.46,.7+k*.95,d/2+.14));
 g.add(sph(.05,std('#d4af37',{metalness:1,roughness:.2}),dx+.42,1.12,d/2+.17,10));g.add(box(2,.2,1.3,std('#c9c5bd'),dx,.1,d/2+.65));g.add(box(2,.2,.9,std('#c9c5bd'),dx,.3,d/2+.4));
 g.add(box(.2,.3,.15,std('#222'),dx+.9,2.1,d/2+.12));g.add(sph(.08,new THREE.MeshStandardMaterial({color:'#fff4c8',emissive:'#ffe9a3',emissiveIntensity:.6}),dx+.9,2.05,d/2+.22,10));
 if(garage){const gx=w/2-2.4;g.add(box(3.6,2.6,.14,std('#f7f5ef',{roughness:.5}),gx,1.3,d/2+.06));for(let k=0;k<4;k++)g.add(box(3.5,.04,.16,std('#d9d6cc'),gx,.4+k*.62,d/2+.08));g.add(box(4,.12,3,std('#a9a49a'),gx,.06,d/2+1.6));}
 g.add(box(.8,2.5,.8,tset(TX.brick,1,2),w*.3,h+h*.2,-d*.15));g.add(box(w+.1,.25,d+.1,tr,0,h,0));
 const ac=new THREE.Group();ac.add(rbox(.9,.8,.9,.04,std('#d8dad6',{metalness:.3,roughness:.5}),0,.4,0));ac.add(cyl(.33,.33,.02,std('#333'),0,.81,0,20));ac.position.set(w/2+.9,0,d/2-1);g.add(ac);
 g.position.set(x,.2,z);g.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;});scene.add(g);return g;}
function tree(x,z,s=1){const g=new THREE.Group();const bark=std('#5a3d26',{roughness:1});g.add(cyl(.16*s,.28*s,3*s,bark,0,1.5*s,0,10));for(let k=0;k<4;k++){const b=cyl(.05*s,.09*s,1.4*s,bark,0,0,0,6);b.position.set(Math.cos(k*1.6)*.35*s,2.6*s,Math.sin(k*1.6)*.35*s);b.rotation.set(Math.sin(k*1.6)*.7,0,-Math.cos(k*1.6)*.7);g.add(b);}
 const lm=[std('#3c7a2c',{roughness:.9}),std('#4b8a33',{roughness:.9}),std('#2f6a24',{roughness:.9})];for(let i=0;i<12;i++)g.add(mesh(new THREE.IcosahedronGeometry((.7+rnd()*.6)*s,2),lm[i%3],(rnd()-.5)*2*s,(3+rnd()*1.8)*s,(rnd()-.5)*2*s));
 g.position.set(x,.2,z);g.traverse(o=>{if(o.isMesh)o.castShadow=true;});scene.add(g);}
function shrub(x,z,s=1){const g=mesh(new THREE.IcosahedronGeometry(.7*s,2),std('#46852f',{roughness:.95}),x,.6*s,z);g.scale.y=.75;scene.add(g);for(let k=0;k<9;k++)scene.add(sph(.07,std(['#f06292','#ffd54f','#ffffff','#ba68c8'][k%4]),x+(rnd()-.5)*s*1.1,(.8+rnd()*.3)*s,z+(rnd()-.5)*s*1.1,8));}
function lounger(x,z,ry,parent=scene,y=.32){const g=new THREE.Group();const fr=std('#f4f4f4',{metalness:.4,roughness:.35});const cu=std('#1f6fb5',{roughness:.8});g.add(rbox(.7,.1,1.6,.04,cu,0,.35,0));const back=rbox(.7,.1,.7,.04,cu,0,.6,-.95);back.rotation.x=.9;g.add(back);
 for(const xx of [-.32,.32])for(const zz of [-.7,.7])g.add(cyl(.025,.025,.35,fr,xx,.17,zz,8));g.position.set(x,y,z);g.rotation.y=ry;g.traverse(o=>{if(o.isMesh)o.castShadow=true;});parent.add(g);return g;}
// ---------- extra textures
TX.steel=texSet(512,(x,w,h)=>{speckle(x,w,h,'#8d949b',['#7f868d','#9aa1a8','#737a81','#a7aeb5'],9000,.5,2);for(let i=0;i<160;i++){x.strokeStyle=`rgba(255,255,255,${.04+rnd()*.06})`;x.beginPath();const y=rnd()*h;x.moveTo(0,y);x.lineTo(w,y+rnd()*4-2);x.stroke();}},1,1,1.2);
TX.rust=texSet(512,(x,w,h)=>{speckle(x,w,h,'#7a4a2a',['#8f5530','#5e3520','#a3683c','#4a2a18','#6b3f25'],14000,1,6,0);});
TX.magma=texSet(512,(x,w,h)=>{speckle(x,w,h,'#c2410c',['#ea580c','#f59e0b','#9a3412','#fbbf24','#7c2d12'],12000,2,10);},1,1,2);
// ---------- grass field (instanced blades); skip(x,z) returns true where no grass should grow
function grassField(N,x0,x1,z0,z1,skip=()=>false,y=.2){const bl=new THREE.PlaneGeometry(.05,.32,1,3);bl.translate(0,.16,0);const pos=bl.attributes.position;for(let i=0;i<pos.count;i++){const yy=pos.getY(i);pos.setX(i,pos.getX(i)*(1-yy/.34));pos.setZ(i,yy*yy*.6);}bl.computeVertexNormals();
 const im=new THREE.InstancedMesh(bl,std('#ffffff',{roughness:.9,side:THREE.DoubleSide}),N);const d=new THREE.Object3D();const col=new THREE.Color();let i=0,tries=0;
 while(i<N&&tries<N*4){tries++;const x=lerp(x0,x1,rnd()),z=lerp(z0,z1,rnd());if(skip(x,z))continue;d.position.set(x,y,z);d.rotation.set(0,rnd()*6.28,0);d.scale.setScalar(.6+rnd()*.9);d.updateMatrix();im.setMatrixAt(i,d.matrix);col.setHSL(.24+rnd()*.06,.45+rnd()*.2,.26+rnd()*.14);im.setColorAt(i,col);i++;}
 im.count=i;im.receiveShadow=true;scene.add(im);return im;}
function fenceRun(x0,z0,x1,z1){const g=new THREE.Group();const fm=tset(TX.wood,.4,1,{roughness:.85}),pm2=tset(TX.wood,.3,1,{roughness:.9,color:'#8a6a4a'});const L=Math.hypot(x1-x0,z1-z0),n=Math.floor(L/.42);
 for(let i=0;i<n;i++)g.add(box(.38,2.1,.07,fm,-L/2+.21+i*.42,1.25,0));for(let x=-L/2;x<=L/2;x+=2.4)g.add(box(.18,2.4,.18,pm2,x,1.4,-.1));g.add(box(L,.12,.1,pm2,0,1.9,-.1));g.add(box(L,.12,.1,pm2,0,.7,-.1));
 g.position.set((x0+x1)/2,0,(z0+z1)/2);g.rotation.y=-Math.atan2(z1-z0,x1-x0);g.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;});scene.add(g);return g;}
function floatie(){const g=new THREE.Group();const fm=phys('#ff5fa8',{roughness:.25,clearcoat:.8});g.add(rbox(1.2,.2,2.3,.1,fm,0,0,0));g.add(rbox(1.1,.3,.5,.14,fm,0,.12,-.95));for(let k=0;k<5;k++)g.add(box(1.18,.012,.02,std('#e0418a'),0,.11,-.6+k*.32));return g;}
// a small backyard pool (neighbor's), returns {g, float, neigh}
function neighborPool(x,z){const NP=new THREE.Group();NP.position.set(x,0,z);scene.add(NP);
 NP.add(box(9.6,.16,6.4,tset(TX.paver,4,3,{color:'#efe9dc'}),0,.24,0));NP.add(box(8.6,.05,5.4,std('#ffffff',{map:TX.tile.map,normalMap:TX.tile.normal}),0,.25,0));
 NP.add(box(8.6,.12,.06,std('#1f6fa8'),0,.3,2.68));NP.add(box(8.6,.12,.06,std('#1f6fa8'),0,.3,-2.68));
 NP.add(box(8.6,.04,5.4,std('#2fb8e2',{transparent:true,opacity:.85,roughness:.04,metalness:.1,envMapIntensity:1.2,normalMap:ripple.normal,normalScale:new THREE.Vector2(.5,.5)}),0,.31,0));
 {const st=std('#d7dbde',{metalness:.95,roughness:.18});for(const zz of [-.3,.3])NP.add(tube([v3(4,.3,zz),v3(4.3,.8,zz),v3(4.5,.8,zz),v3(4.5,.25,zz)],.025,st,16,6));}
 lounger(-3.5,-3.9,0,NP,.32);lounger(-2.3,-3.9,0,NP,.32);const F=floatie();F.position.set(-1,.4,0);NP.add(F);
 const neigh=human({skin:'#f0c8a8',hair:'#c9a86a',bare:true,bottom:'#ff9f1c',sun:true});neigh.rotation.x=-Math.PI/2;neigh.position.set(0,.12,.95);F.add(neigh);return {g:NP,float:F,neigh};}
// ---------- shots, captions, labels, cards
const proj=p=>{const q=p.clone().project(camera);return [(q.x+1)/2*1080,(1-q.y)/2*1920,q.z];};
function popAt(el,t,a,b,inD=.25,outD=.15){if(t<a||t>b){el.style.opacity=0;return 0;}const k=clamp((t-a)/inD),ko=clamp((b-t)/outD);el.style.opacity=Math.min(k,ko);return 1;}
function makeCaps(WORDS){const out=[];let cur=[];const flush=()=>{if(cur.length){out.push([cur[0][1],cur[cur.length-1][2],cur.map(w=>w[0]).join(' ')]);cur=[];}};
 WORDS.forEach(w=>{cur.push(w);const end=/[.,?!:]$/.test(w[0]);if((end&&cur.length>=2)||cur.length>=5)flush();});flush();
 for(let i=0;i<out.length;i++){out[i][1]=i<out.length-1?Math.max(out[i][1],out[i+1][0]-.02):out[i][1]+.6;}return out;}
// SH: [{t0,t1,p:[a,b],l:[a,b],fov?}], LBL: [[Vector3|fn(t), html, a, b]], CARDS: [[id,a,b]]
function stage({SH,WORDS,LBL=[],CARDS=[],BOOMS=[]}){const CAPS=makeCaps(WORDS);
 window.CAPTION_TIMES=[...new Set(CAPS.map(c=>c[0]))];window.CUTS=SH.map(s=>s.t0);window.BOOMS=BOOMS;window.MOOD=null;
 $('lbls').innerHTML=LBL.map(l=>`<div class="lbl">${l[1]}</div>`).join('');
 return {shot(t){const sh=SH.find(s=>t>=s.t0&&t<s.t1)||SH[SH.length-1];const k=(sh.ease||ease)(clamp((t-sh.t0)/(sh.t1-sh.t0)));
   if(sh.fn){const [p,l]=sh.fn(t,k);camera.position.copy(p);camera.lookAt(l);camera.fov=sh.fov||42;camera.updateProjectionMatrix();return {sh,k};}
   camera.position.lerpVectors(sh.p[0],sh.p[1],k);camera.lookAt(new THREE.Vector3().lerpVectors(sh.l[0],sh.l[1],k));camera.fov=sh.fov||42;camera.updateProjectionMatrix();return {sh,k};},
  ui(t){const c=CAPS.find(c=>t>=c[0]&&t<c[1]);const ce=$('cap');if(c){if(ce.dataset.t!==c[2]){ce.textContent=c[2];ce.dataset.t=c[2];}ce.style.opacity=1;}else ce.style.opacity=0;
   [...$('lbls').children].forEach((el,i)=>{const [p,_,a,b]=LBL[i];const q=proj(typeof p==='function'?p(t):p);el.style.left=q[0]+'px';el.style.top=q[1]+'px';if(!popAt(el,t,a,b)||q[2]>1)el.style.opacity=0;});
   CARDS.forEach(([id,a,b])=>popAt($(id),t,a,b,.35));
   let fl=0;for(const ct of window.CUTS){if(ct>0&&t>=ct&&t<ct+.1)fl=.3*(1-(t-ct)/.1);}$('flash').style.opacity=fl;}};}
function finish(){window.__T2={camera,renderer,scene};document.fonts.ready.then(()=>{window.setTime(0);window.READY=true;});}
export {SKY,CLOUDS,THREE,$,clamp,ease,easeOut,lerp,v3,PR,renderer,scene,camera,sun,composer,bloom,gtao,std,phys,mesh,box,rbox,cyl,sph,tube,rnd,texSet,speckle,TX,tset,ripple,
 limbSeg,human,diver,swim,house,tree,shrub,lounger,grassField,fenceRun,floatie,neighborPool,proj,popAt,makeCaps,stage,finish,RoundedBoxGeometry};
