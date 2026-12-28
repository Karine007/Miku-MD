// storykit.js: shared machinery for the long-form true-story videos (fyre2 pattern, factored out)
// word-anchored shots, cast placement, per-shot light, chapters, overlays, frame loop.
import {THREE,$,clamp,lerp,v3,scene,camera,sun,composer,stage,finish} from './xcore.js';
import {person} from './dollkit.js';
import {pose,setArm,inHand,walkCycle} from './doll.js';
import {std,cvs,mesh,box,rbox,glow,mood,MGR,ENV,sky} from './realkit.js';

export const sst=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t);};
export const op=(t,a,b,i=.3,o=.25)=>t<a||t>b?0:Math.min(clamp((t-a)/i),clamp((b-t)/o));
export const EMI=(map,i=1)=>new THREE.MeshStandardMaterial({map,emissive:'#ffffff',emissiveMap:map,emissiveIntensity:i,roughness:.4});
export const darkMet=std('#2a2d33',{metalness:.7,roughness:.4});

// open-front room at x0 (back wall at z=-D/2, front open toward +z)
export function room(x0,W,D,H,{wall,floor,left,right,ceil}){
 const back=mesh(new THREE.PlaneGeometry(W,H),wall,[x0,H/2,-D/2],scene,false);
 const fl=mesh(new THREE.PlaneGeometry(W,D),floor,[x0,0,0],scene,false);fl.rotation.x=-Math.PI/2;
 const l=mesh(new THREE.PlaneGeometry(D,H),left||wall,[x0-W/2,H/2,0],scene,false);l.rotation.y=Math.PI/2;
 const r=mesh(new THREE.PlaneGeometry(D,H),right||wall,[x0+W/2,H/2,0],scene,false);r.rotation.y=-Math.PI/2;
 if(ceil){const c=mesh(new THREE.PlaneGeometry(W,D),ceil,[x0,H,0],scene,false);c.rotation.x=Math.PI/2;}
 box(W,.12,.03,std('#e8e2d6'),[x0,.06,-D/2+.015]);return {back,fl,l,r};}

export function phoneProp(){const g=new THREE.Group();rbox(.08,.16,.012,.01,std('#15171c',{roughness:.3,metalness:.4}),[0,0,0],g);
 mesh(new THREE.PlaneGeometry(.07,.14),new THREE.MeshStandardMaterial({color:'#000',emissive:'#9fd0ff',emissiveIntensity:1.2}),[0,0,.007],g,false);return g;}
export function paperProp(c='#f4f1e8'){const g=new THREE.Group();box(.22,.3,.004,std(c,{roughness:.9}),[0,0,0],g);return g;}

export function story({TS,VEND,DUR,X,GROUND={}}){
 const WD=window.WORDS||[];const nm=s=>s.toLowerCase().replace(/[^a-z0-9]/g,'');window.MISS=[];
 // time of the n-th occurrence of a word inside line i: every cut lands on the spoken word
 const W=(i,word,n=1)=>{const a=TS[i]-.05,b=(TS[i+1]??VEND+1)-.01;const L=WD.filter(x=>x[1]>=a&&x[1]<b);
  for(const f of [(x)=>nm(x)===nm(word),(x)=>nm(x).startsWith(nm(word))]){let c=0;for(const x of L)if(f(x[0])&&++c===n)return x[1];}
  window.MISS.push(i+':'+word);return TS[i];};
 const C=(i,word,n)=>W(i,word,n)-.1;
 const ALL=[],PROPS=[];
 const P=(o)=>{const d=person(o);ALL.push(d);return d;};
 const extra=(o)=>{const d=P(o);d.userData.noQA=true;return d;};
 const holdProp=(d,obj,i=1,o)=>{pose(d,'hold');const g=inHand(d,i,obj,o);pose(d,'stand');g.visible=false;PROPS.push(g);return g;};
 const gy=(set,wx,z)=>GROUND[set]?GROUND[set](wx,z):0;
 function put(d,set,x,z,ry=0,ps='stand',ex){d.visible=true;const wx=X[set]+x;d.position.set(wx,gy(set,wx,z),z);d.rotation.set(0,ry,0);pose(d,ps);if(ex)d.userData.expr(ex);return d;}
 function walkTo(d,set,x0,z0,x1,z1,k,ph,amp){put(d,set,lerp(x0,x1,k),lerp(z0,z1,k),Math.atan2(x1-x0,z1-z0));walkCycle(d,ph,amp);return d;}
 function talk(d,t,ex={}){d.userData.expr(Object.assign({},ex,{mouth:(Math.sin(t*14)>0?'open':(ex.mouth||'neutral'))}));}
 const SH=[];const v=(set,a)=>v3(X[set]+a[0],a[1],a[2]);
 const sh=(t0,t1,set,p0,p1,l0,l1,fov,o={})=>SH.push(Object.assign({t0,t1,set,p:[v(set,p0),v(set,p1)],l:[v(set,l0),v(set,l1)],fov:fov||40},o));
 const CENTER=(s)=>{const c=new THREE.Vector3().lerpVectors(s.l[0],s.p[0],.35);c.y=0;return c;};
 let SHB=0;
 function baseLight(s){const m=s.mood||'day';const big=camera.position.y>6?70:16;
  if(big!==SHB){SHB=big;Object.assign(sun.shadow.camera,{left:-big,right:big,top:big,bottom:-big});sun.shadow.camera.updateProjectionMatrix();}
  const k={cell:'room',tv:'room',dusk:'gold',dawn:'gold',dim:'room'}[m]||m;mood(k,CENTER(s));
  if(m==='dusk'){sun.intensity=1.2;sun.color.set('#ff9c5a');}
  if(m==='dawn'){sun.intensity=1.8;sun.color.set('#ffc48a');}
  if(m==='cell'){sun.intensity=1.2;sun.color.set('#cfdcff');}
  if(m==='dim'){sun.intensity=.9;sun.color.set('#ffe2b8');}
  if(m==='tv'){sun.intensity=.35;sun.color.set('#9fb4ff');}}
 function run({LBL=[],CARDS=[],BOOMS=[],CH=[],before,after,light}){
  const ST=stage({SH,WORDS:WD,LBL,CARDS,BOOMS});
  window.CUTS=SH.map(s=>s.t0);window.__SH=SH.map(s=>[s.t0,s.t1]);
  window.setTime=function(t){window.__t=t;ALL.forEach(d=>{d.visible=false;d.userData.expr({});});PROPS.forEach(p=>p.visible=false);
   const s=SH.find(q=>t>=q.t0&&t<q.t1)||SH[SH.length-1];const k=clamp((t-s.t0)/(s.t1-s.t0));
   if(before)before(t,s,k);if(s.act)s.act(t,k);
   const ch=CH.find(c=>t>=c[0]&&t<c[0]+3.2);$('chap').style.opacity=ch?op(t,ch[0]+.1,ch[0]+3.2):0;if(ch)$('chap').textContent=ch[1];
   ST.shot(t);baseLight(s);if(light)light(s,t);sky.position.copy(camera.position);if(after)after(t,s,k);
   composer.render();ST.ui(t);};
  window.DUR=DUR;window.__dbg={sky,scene,camera,THREE};
  new Promise(r=>{MGR.onLoad=r;}).then(()=>finish());}
 return {W,C,P,extra,holdProp,put,walkTo,talk,sh,SH,run,ALL,PROPS,v};
}
export {pose,setArm,inHand,walkCycle};
