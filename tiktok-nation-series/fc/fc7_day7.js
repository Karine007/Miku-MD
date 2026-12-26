// ===== HERBERG FC, DAY 7: 77 real coins (16 likes + 8 saves x2 + 9 shares x5), Team Bus 2.0 (a trailer behind the King's
// mower, 25 coins, for goku master who asked again), eren yeager as linesman, QARDO joins IDC as ball boy, and the Kola Motors
// decider at home: 1-1, then penalties (Raphael saves, Milan scores). Built on Days 2-6. =====
const TRAILER=new THREE.Group();{const m=std('#f2c230');TRAILER.add(box(6,1.2,3.2,m,0,1.2,0));TRAILER.add(box(6,.9,.2,m,0,2.2,1.5));TRAILER.add(box(6,.9,.2,m,0,2.2,-1.5));TRAILER.add(box(.2,.9,3.2,m,-3,2.2,0));
 for(const z of [-1.6,1.6]){const w=cyl(.6,.6,.4,M.blk,-1,.6,z,12);w.rotation.x=Math.PI/2;TRAILER.add(w);}TRAILER.add(box(2.6,.2,.2,M.dark,4.1,1,0));
 const s=sign2('TEAM BUS 2.0','#1d232b','#f2c230',5,1);s.position.set(0,2.4,1.62);TRAILER.add(s);const s2=s.clone();s2.position.z=-1.62;s2.rotation.y=Math.PI;TRAILER.add(s2);
 TRAILER.position.set(-6.2,0,0);TRAILER.visible=false;mower.add(TRAILER);TRAILER.traverse(o=>{if(o.isMesh)o.castShadow=true;});}
const TPASS=[0,1,2].map(i=>{const p=person({num:['7','3','10'][i],hair:['#3b2a1c','#e8c35a','#111'][i],skin:[M.skin3,M.skin,M.skin2][i]});p.scale.setScalar(.42);p.userData.legs.forEach(l=>l.rotation.z=1.45);p.position.set(-1.6+i*1.4,1.3,0);p.rotation.y=Math.PI/2;TRAILER.add(p);return p;});
const eren=person({shirt:'#f2e030',shorts:'#1d232b',socks:'#1d232b',hair:'#3b2a1c',skin:M.skin});{const f=new THREE.Group();f.add(cyl(.06,.06,2.2,M.dark,0,1.1,0,6));f.add(box(.05,.9,1.2,std('#ff8a2a'),0,1.9,.6));f.position.set(0,-2.2,0);eren.userData.arms[1].add(f);}eren.visible=false;scene.add(eren);
const qardo=person({shirt:'#ff8a2a',hair:'#111',skin:M.skin3,s:.7});qardo.visible=false;scene.add(qardo);
