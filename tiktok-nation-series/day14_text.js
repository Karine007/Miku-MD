const TXT = {
  d0:'Day 14: the <b>giant islands</b><br>made us jealous 😤',
  d0b:'Neck Hurts<br>has a <b>plan...</b>',
  d1:'<b>78 skyscrapers</b> 🏙️',
  d1b:'Over <b>1000 m</b><br>tall! 🤯',
  d2:'Nobody gets in<br>without <b>security</b> 🦺',
  d3:'<b>Transfer</b><br><b>Island</b> 🔁',
  d3b:'Signed <b>in</b>...<br>sold <b>out</b> ✈️',
  d4:'<b>City buses</b><br>on every bridge 🚌',
  d5:"Online Stranger's<br><b>taco truck!</b> 🌮",
  d6:"<b>Mixo's Burgers</b><br>next to Jack's 🍔",
  d6b:'The <b>BURGER WAR</b><br>has begun! ⚔️',
  d7:"<b>\"Where's my house?\"</b> 🏠",
  d7b:"D... it's <b>right here</b> ⬇️",
  d8:'The vote is <b>still open:</b><br><b>flying cars</b> or a <b>giant robot?</b>',
  d8b:'Share for<br><b>your own island!</b> 🔁',
  vA:'FLYING CARS', vB:'GIANT ROBOT',
  goals:[],
  laws:[['💬','COMMENT A OR B','#2f7de1'],['🔁','SHARE = NEW ISLAND','#f08a24']],
};
const $ = id => document.getElementById(id);
$('t_day').textContent='DAY'; $('t_pop').textContent='POPULATION'; $('t_nation').textContent='HERBERG'; $('tag').textContent='';
$('t_vA').textContent=TXT.vA; $('t_vB').textContent=TXT.vB;
$('laws').innerHTML=TXT.laws.map((l,i)=>`<div class="law"><div class="lt" style="background:${l[2]}">${i+1}</div><span class="em">${l[0]}</span>${l[1]}</div>`).join('');
$('goals').innerHTML='';
