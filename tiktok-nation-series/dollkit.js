// dollkit.js: flat indoor look + set helpers for doll-style episodes
import {THREE,scene,renderer,sun,bloom,gtao,SKY,CLOUDS} from './xcore.js';
import {HUMANS} from './xcore.js';
import {doll} from './doll.js';
export function flatLook({hemi=1.55,sunI=1.25,sky='#d9dde3'}={}){renderer.toneMapping=THREE.NoToneMapping;bloom.strength=.1;gtao.blendIntensity=.4;
 sun.intensity=sunI;sun.color.set('#ffffff');sun.position.set(-18,40,60);scene.add(new THREE.HemisphereLight('#ffffff','#a19a90',hemi));
 SKY.visible=false;CLOUDS.visible=false;scene.background=new THREE.Color(sky);scene.fog=null;}
export const lam=(c,o={})=>new THREE.MeshLambertMaterial(Object.assign({color:c},o));
export function cvs(w,h,f,rep){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep);}return t;}
export function plane(w,h,mat,pos,rot=[0,0,0],shadow=true){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(...pos);m.rotation.set(...rot);m.receiveShadow=shadow;scene.add(m);return m;}
// open-front "stage set" room: floor, back wall, left/right walls, optional ceiling. Front is open for the camera.
export function room(W,D,H,{wall,floor,left,right,ceil,cx=0,cz=0}){const g={};const x0=cx,z0=cz;
 g.floor=plane(W,D,floor,[x0,0,z0],[-Math.PI/2,0,0]);g.back=plane(W,H,wall,[x0,H/2,z0-D/2]);
 g.left=plane(D,H,left||wall,[x0-W/2,H/2,z0],[0,Math.PI/2,0]);g.right=plane(D,H,right||wall,[x0+W/2,H/2,z0],[0,-Math.PI/2,0]);
 if(ceil)g.ceil=plane(W,D,ceil,[x0,H,z0],[Math.PI/2,0,0],false);return g;}
export function person(o){const d=doll(o);d.userData.name=o.name||'person';d.traverse(m=>{if(m.isMesh)m.castShadow=true;});scene.add(d);HUMANS.push(d);return d;}
export function boxM(w,h,d,mat,pos,parent=scene){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.position.set(...pos);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
