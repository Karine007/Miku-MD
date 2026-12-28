// ===== HERBERG FC, DAY 4: the first REAL coins (31 likes + 14 saves x2 + 22 shares x5 = 169), two holes fixed (400 each),
// a subs bench (300), Raphael in goal (the scared keeper goes to the bench), RDA #33, frinz #99, kenny on security,
// D gets a seat, the rematch vs Kola Motors (won 2-1, the fixed hole saves us), Day 5 vote. Built on the Day 2 + Day 3 assets. =====
// ---------- new signings
const raph=person({num:'1',shirt:'#7b4fd6',socks:'#7b4fd6',shorts:'#1d232b',hair:'#111',skin:M.skin2});raph.userData.arms.forEach(a=>a.add(box(.8,.8,.8,std('#ffffff'),0,-2.2,0)));raph.visible=false;scene.add(raph);
const rda=person({num:'33',hair:'#3b2a1c',skin:M.skin3});rda.visible=false;scene.add(rda);
const frinz=person({num:'99',hair:'#e8c35a',skin:M.skin});{const h=frinz.userData.head;h.add(cyl(.72,.78,.5,M.gold,0,1.15,0,10));for(let k=0;k<5;k++){const a=k/5*Math.PI*2;const p=new THREE.Mesh(new THREE.ConeGeometry(.15,.45,4),M.gold);p.position.set(Math.cos(a)*.66,1.55,Math.sin(a)*.66);h.add(p);}}
frinz.visible=false;scene.add(frinz);
// ---------- kenny: security guard (yellow vest, SECURITY on the back)
const kenny=person({shirt:'#1d232b',shorts:'#1d232b',socks:'#1d232b',hair:'#e8a33a',skin:M.skin});{kenny.add(box(1.26,1.4,1.96,std('#f2e030'),0,4.0,0));const sg=sign2('SECURITY','#f2e030','#1d232b',1.9,.5);sg.position.set(-.66,4.3,0);sg.rotation.y=-Math.PI/2;kenny.add(sg);
 const sg2=sg.clone();sg2.position.x=.66;sg2.rotation.y=Math.PI/2;kenny.add(sg2);}kenny.position.set(-31,0,PW/2+5);kenny.rotation.y=Math.PI/2;kenny.visible=false;scene.add(kenny);
// ---------- the subs bench (asked by Online_Stranger)
const BENCH=new THREE.Group();BENCH.position.set(18,0,PW/2+4.5);scene.add(BENCH);BENCH.visible=false;
BENCH.add(box(12,.5,3.2,std('#cfd3d6'),0,.25,0));BENCH.add(box(11,.4,1.4,std('#2f5fb5'),0,1.5,-.2));BENCH.add(box(11,1.6,.3,std('#2f5fb5'),0,2.4,.6));
for(const x of [-5,-1.7,1.7,5])BENCH.add(box(.3,1.3,1.2,M.metal,x,.9,-.2));
BENCH.add(box(12.4,.25,4,std('#bfe3f7',{roughness:.1,transparent:true,opacity:.6}),0,6.2,-.6));for(const x of [-6,6])BENCH.add(box(.3,6,.3,M.metal,x,3.2,1.2));
BENCH.add(box(.25,5.6,3.4,std('#bfe3f7',{roughness:.1,transparent:true,opacity:.5}),-6.1,3.2,-.4));BENCH.add(box(.25,5.6,3.4,std('#bfe3f7',{roughness:.1,transparent:true,opacity:.5}),6.1,3.2,-.4));
const bsg=sign2('SUBS BENCH','#1f8a4c','#ffffff',6,1.1);bsg.position.set(0,5.5,1.3);BENCH.add(bsg);
const bsg2=bsg.clone();bsg2.position.z=-2.6;bsg2.rotation.y=Math.PI;BENCH.add(bsg2);
BENCH.traverse(o=>{if(o.isMesh)o.castShadow=true;});
// ---------- D's seat
const DSEAT={i:11,p:plate(SEATS[11],'D'),f:seatFan(11,'#ff8a2a','#111')};
// ---------- fixed holes: fresh grass patches
const FIXED=[0,2].map(i=>{const [x,z,r]=HOLES[i];const d=disc(r*1.6,std('#86d65c'),x,z,.26);d.visible=false;return d;});
