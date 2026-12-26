// ===== HERBERG FC, DAY 5: 75 real coins (10 likes + 5 saves x2 + 11 shares x5), the nets-vs-roof tie (nets win on budget, 150),
// Milan tests the nets, Gabriel LW #29, Dotoswirl LB #22, Goku Master drives the "team bus" (the King's mower), zero tacos sold,
// Just Mixo's very small hamburger stand (18 coins), mort waves, footballplayer gets a seat, Day 6 vote. Built on Days 2-4. =====
const gab=person({num:'29',hair:'#1d232b',skin:M.skin});gab.visible=false;scene.add(gab);
const doto=person({num:'22',hair:'#c98b45',skin:M.skin3});doto.visible=false;scene.add(doto);
// Goku Master: the bus driver (of the King's lawn mower)
const goku=person({shirt:'#2f5fb5',hair:'#111',skin:M.skin});{const h=goku.userData.head;h.add(cyl(1.12,1.12,.45,std('#f2c230'),0,.6,0,14));h.add(box(1.1,.14,1.6,std('#f2c230'),.9,.45,0));}
goku.position.set(-.6,1.4,0);goku.userData.legs.forEach(l=>l.rotation.z=1.3);goku.visible=false;mower.add(goku);
const busSign=sign2('TEAM BUS 🚌','#f2c230','#1d232b',3.6,1);busSign.position.set(0,3.6,1.45);mower.add(busSign);const busSign2=busSign.clone();busSign2.position.z=-1.45;busSign2.rotation.y=Math.PI;mower.add(busSign2);busSign.visible=busSign2.visible=false;
// Just Mixo's very small hamburger stand
const BURG=new THREE.Group();BURG.position.set(40,0,27);scene.add(BURG);BURG.visible=false;
BURG.add(box(2.6,1.6,1.6,std('#f4ead2'),0,.8,0));BURG.add(box(2.8,.2,1.8,std('#d63a3a'),0,1.7,0));
{const w=cyl(.45,.45,.25,M.blk,-.9,.45,.85,10);w.rotation.x=Math.PI/2;BURG.add(w);const w2=w.clone();w2.position.x=.9;BURG.add(w2);}
BURG.add(cyl(.06,.06,2.2,M.metal,0,2.8,0,6));{const u=new THREE.Mesh(new THREE.ConeGeometry(1.8,.8,8),std('#f2c230'));u.position.y=4.1;BURG.add(u);}
const bsign=sign2("MIXO'S BURGERS",'#d63a3a','#ffffff',2.6,.5);bsign.position.set(0,1.25,-.82);bsign.rotation.y=Math.PI;BURG.add(bsign);
const burger=(()=>{const g=new THREE.Group();g.add(cyl(.5,.55,.25,std('#e0a34a'),0,0,0,12));g.add(cyl(.55,.55,.14,std('#6b3a1e'),0,.2,0,12));g.add(cyl(.58,.58,.06,std('#3fa34a'),0,.3,0,12));g.position.set(0,2.2,-.3);return g;})();
{const top=new THREE.Mesh(new THREE.SphereGeometry(.52,12,8,0,Math.PI*2,0,Math.PI/2),std('#e0a34a'));top.position.y=.33;burger.add(top);}BURG.add(burger);
const mixo=person({shirt:'#ffffff',shorts:'#d63a3a',socks:'#d63a3a',hair:'#3b2a1c',skin:M.skin,s:.62});mixo.position.set(0,0,1.6);mixo.rotation.y=Math.PI/2;BURG.add(mixo);
{const h=mixo.userData.head;h.add(cyl(.9,.9,.7,std('#ffffff'),0,1,0,12));}
BURG.traverse(o=>{if(o.isMesh)o.castShadow=true;});
// footballplayer's seat
const FPSEAT={i:12,p:plate(SEATS[12],'FOOTBALLPLAYER'),f:seatFan(12,'#2fa36b','#c98b45')};
