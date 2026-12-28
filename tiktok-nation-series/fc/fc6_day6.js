// ===== HERBERG FC, DAY 6: 99 real coins (15 likes + 2 saves x2 + 16 shares x5), a ball-stop net behind each goal (50),
// a one-meter skyscraper (1 coin, for neck hurts), ItsMax CB #15, Jericho on security, Noob the cameraman, a taco burger for
// Online_Stranger, and the first AWAY match: Alex flies the team to Cookie Island (won 2-1). Built on Days 2-5 + the plane. =====
// ---------- home: ball-stop nets behind both goals
const BACKNET=[-1,1].map(s=>{const g=new THREE.Group();g.position.set(s*(PL/2+7),0,0);scene.add(g);g.visible=false;
 const n=new THREE.Mesh(new THREE.PlaneGeometry(28,12),new THREE.MeshStandardMaterial({map:netTex(28,12),transparent:true,alphaTest:.3,side:THREE.DoubleSide,roughness:.9}));n.position.y=6;n.rotation.y=Math.PI/2;g.add(n);
 for(const z of [-14,0,14])g.add(cyl(.25,.25,12.4,M.metal,0,6.2,z,6));g.add(cyl(.15,.15,28,M.metal,0,12.2,0,6).rotateX(Math.PI/2));return g;});
// ---------- the one-meter skyscraper (for neck hurts)
const MINI=new THREE.Group();MINI.position.set(9,0,-15);scene.add(MINI);MINI.visible=false;
{const m=new THREE.MeshStandardMaterial({map:winTex,roughness:.35,metalness:.2});m.map=winTex.clone();m.map.repeat.set(1,3);m.map.needsUpdate=true;
 MINI.add(box(.9,2.2,.9,m,0,1.1,0));MINI.add(new THREE.Mesh(new THREE.ConeGeometry(.3,.7,6),std('#e9f0f5',{metalness:.6})).translateY(2.55));
 const pl=sign2('HERBERG TOWER · 1m','#1d232b','#ffcc2e',2.4,.45);pl.position.set(0,.3,-.8);pl.rotation.y=Math.PI;MINI.add(pl);MINI.add(box(2.4,.55,.1,std('#1d232b'),0,.3,-.74));}
MINI.traverse(o=>{if(o.isMesh)o.castShadow=true;});
// ---------- new people
const maxx=person({num:'15',hair:'#111',skin:M.skin2});maxx.visible=false;scene.add(maxx);
const jeri=person({shirt:'#1d232b',shorts:'#1d232b',socks:'#1d232b',hair:'#3b2a1c',skin:M.skin3});{jeri.add(box(1.26,1.4,1.96,std('#f2e030'),0,4.0,0));const sg=sign2('SECURITY','#f2e030','#1d232b',1.9,.5);sg.position.set(-.66,4.3,0);sg.rotation.y=-Math.PI/2;jeri.add(sg);const s2=sg.clone();s2.position.x=.66;s2.rotation.y=Math.PI/2;jeri.add(s2);}
jeri.visible=false;scene.add(jeri);
const noob=person({shirt:'#5f646b',hair:'#1d232b',skin:M.skin});{const cam=new THREE.Group();cam.add(box(1.8,1.1,.9,M.dark,0,0,0));const lens=cyl(.38,.42,.8,std('#111'),1.2,0,0,12);lens.rotation.z=Math.PI/2;cam.add(lens);cam.add(sph(.12,new THREE.MeshBasicMaterial({color:'#ff3b3b'}),.2,.62,0,6));
 cam.position.set(.2,6.1,1.25);noob.add(cam);noob.userData.cam=cam;noob.userData.arms[1].rotation.x=-2.2;}noob.visible=false;scene.add(noob);
// ---------- the taco burger
const tacoBurger=(()=>{const g=new THREE.Group();g.add(cyl(.5,.55,.25,std('#e0a34a'),0,0,0,12));g.add(cyl(.55,.55,.14,std('#6b3a1e'),0,.2,0,12));g.add(cyl(.58,.58,.06,std('#3fa34a'),0,.3,0,12));
 const sh=new THREE.Mesh(new THREE.CylinderGeometry(.6,.6,1.1,14,1,false,0,Math.PI),std('#f2c230'));sh.rotation.x=Math.PI/2;sh.rotation.z=Math.PI;sh.position.y=.42;g.add(sh);g.scale.setScalar(1.3);g.visible=false;scene.add(g);return g;})();
// ---------- COOKIE ISLAND (away ground), out at sea
const CI=v3(0,0,-1400);const COOK=new THREE.Group();COOK.position.copy(CI);scene.add(COOK);
const DOUGH=std('#d9a066'),DOUGH2=std('#c98b4a'),CHIP=std('#4a2a14');
COOK.add(cyl(150,160,4,M.sand,0,-2.6,0,48));COOK.add(cyl(140,146,1.4,DOUGH,0,-.7,0,48));
for(let i=0;i<70;i++){const a=i*2.39,d=58+((i*37)%75);const c=new THREE.Mesh(new THREE.CircleGeometry(1.2+(i%3)*.6,8),CHIP);c.rotation.x=-Math.PI/2;c.position.set(Math.cos(a)*d,.02,Math.sin(a)*d);COOK.add(c);}
COOK.add(box(PL+10,.3,PW+10,std('#6fbf4a'),0,-.05,0));for(let i=0;i<8;i++)COOK.add(box(PL/8,.31,PW,i%2?std('#6fbf4a'):std('#7bc957'),-PL/2+PL/16+i*PL/8,-.04,0));
{const L=(w,d,x,z)=>COOK.add(box(w,.34,d,M.line,x,0,z));L(PL,.5,0,-PW/2);L(PL,.5,0,PW/2);L(.5,PW,-PL/2,0);L(.5,PW,PL/2,0);L(.5,PW,0,0);for(const s of [-1,1]){L(.5,22,s*(PL/2-12),0);L(12,.5,s*(PL/2-6),-11);L(12,.5,s*(PL/2-6),11);}
 const r=new THREE.Mesh(new THREE.RingGeometry(6.6,7.1,40),M.line);r.rotation.x=-Math.PI/2;r.position.y=.19;COOK.add(r);}
function cookie(r,th=1){const g=new THREE.Group();const d=cyl(r,r,th,DOUGH2,0,0,0,20);d.rotation.x=Math.PI/2;g.add(d);for(let k=0;k<Math.round(r*2.2);k++){const a=k*2.4,dd=(k*.37%1)*r*.8;for(const z of [-th/2,th/2])g.add(sph(r*.09,CHIP,Math.cos(a)*dd,Math.sin(a)*dd,z,6));}return g;}
// cookie goals: posts are stacks of cookies, the crossbar is a long biscuit
function cookieGoal(s){const g=new THREE.Group();for(const z of [-6,6])for(let k=0;k<12;k++){const c=cyl(.6,.6,.55,k%2?DOUGH2:DOUGH,0,.3+k*.62,z,12);g.add(c);}const bar=box(1,1,13.4,DOUGH2,0,7.7,0);g.add(bar);
 for(let k=0;k<10;k++)g.add(sph(.14,CHIP,.5,7.7+((k%3)-1)*.25,-6+k*1.3,6));g.position.set(s*PL/2,0,0);COOK.add(g);const n=addNet(g,s);n.visible=true;return g;}
const CGOALS=[cookieGoal(-1),cookieGoal(1)];
for(const [x,z,r] of [[-60,-50,9],[62,-48,10],[-70,40,8],[74,44,9],[0,-62,12],[-34,-60,7],[36,-62,8]]){const c=cookie(r,1.6);c.position.set(x,r,z);c.rotation.y=Math.atan2(x,z)+Math.PI;COOK.add(c);}
const wel=sign2('WELCOME TO COOKIE ISLAND','#4a2a14','#ffd9a0',30,3.4);wel.position.set(0,26,-62);COOK.add(wel);
// the Cookie Island stand and fans
const CST=new THREE.Group();CST.position.set(0,0,PW/2+9);COOK.add(CST);const CFANS=[];
for(let r=0;r<3;r++){CST.add(box(40,1.2,2.6,DOUGH2,0,.6+r*1.4,r*2.6));for(let c=0;c<12;c++){const f=person({shirt:['#8a5a33','#c98b4a','#f2d9a6'][(c+r)%3],hair:['#3b2a1c','#111','#c98b45'][c%3],skin:[M.skin,M.skin2,M.skin3][(c*2+r)%3]});
 f.scale.setScalar(.38);f.userData.legs.forEach(l=>l.rotation.z=1.45);f.rotation.y=-Math.PI/2;f.position.set(-17+c*3.1,.7+r*1.4,r*2.6);CST.add(f);CFANS.push(f);}}
// the Cookie Island team
const CK=[['1',[33,0]],['2',[24,-8]],['4',[24,8]],['6',[14,0]],['7',[8,-12]],['8',[8,12]],['9',[3,-3]]].map(([n,h],i)=>{
 const p=person({num:n,shirt:i?'#8a5a33':'#4a2a14',shorts:'#f2d9a6',socks:i?'#8a5a33':'#4a2a14',hair:['#1d232b','#3b2a1c','#c98b45','#111','#7a4f2a','#2b1a10','#e8c35a'][i],skin:[M.skin,M.skin2,M.skin3][i%3]});
 if(!i)p.userData.arms.forEach(a=>a.add(box(.8,.8,.8,std('#ffffff'),0,-2.2,0)));p.userData.home=h;p.visible=false;scene.add(p);return p;});
COOK.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
