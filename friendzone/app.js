{
/* ---------- helpers ---------- */
const $ = (s, el = document) => el.querySelector(s);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money = n => n > 0 ? new Intl.NumberFormat('fr-FR').format(n) + ' FCFA' : 'Free';
const fmtDate = s => new Date(s).toLocaleDateString('en-GB', {weekday:'short', day:'numeric', month:'short'});
const fmtTime = s => new Date(s).toLocaleTimeString('en-GB', {hour:'2-digit', minute:'2-digit'});
const fmtLong = s => new Date(s).toLocaleDateString('en-GB', {weekday:'long', day:'numeric', month:'long', year:'numeric'});
const pad = n => String(n).padStart(2, '0');
const localISO = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
const inDays = (n, hm) => { const d = new Date(); d.setDate(d.getDate() + n); const [h, m] = hm.split(':'); d.setHours(+h, +m, 0, 0); return localISO(d); };
const isPast = e => new Date(e.date) < new Date();
const uid = () => Math.random().toString(36).slice(2, 9);
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const newCode = () => 'FZ-' + Array.from({length: 6}, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('');

const CATS = [
  {id:'cinema', label:'Cinema'},
  {id:'sport', label:'Sport'},
  {id:'party', label:'Birthday & party'},
  {id:'food', label:'Food & deals'},
  {id:'music', label:'Music & nightlife'},
  {id:'games', label:'Games & hangouts'},
  {id:'outdoor', label:'Trips & outdoor'},
];
const catLabel = id => (CATS.find(c => c.id === id) || {}).label || id;
const AV_COLORS = ['#ffd23f','#ff9f80','#8ee3c8','#b9a7ff','#7fd1ff','#ffb3c7'];

/* ---------- illustrated covers (SVG) ---------- */
const people = (y, fill, n = 9, arms = false) => Array.from({length: n}, (_, i) => {
  const x = 20 + i * (380 / n) + (i % 2) * 8, r = 15 + (i % 3) * 3;
  return `<circle cx="${x}" cy="${y - r * 2.3}" r="${r * .72}" fill="${fill}"/><rect x="${x - r}" y="${y - r * 1.6}" width="${r * 2}" height="${r * 3}" rx="${r}" fill="${fill}"/>` +
    (arms && i % 3 === 1 ? `<path d="M${x + r * .6} ${y - r * 1.2} L${x + r * 1.4} ${y - r * 3.8}" stroke="${fill}" stroke-width="7" stroke-linecap="round"/>` : '');
}).join('');
const SCENES = {
  cinema: () => `<rect width="400" height="250" fill="#1b1530"/>
    <polygon points="70,40 330,40 400,250 0,250" fill="#fff4d6" opacity=".09"/>
    <rect x="70" y="22" width="260" height="110" rx="6" fill="#fff4d6"/>
    <rect x="80" y="32" width="240" height="90" rx="3" fill="#ff5a1f"/>
    <circle cx="250" cy="70" r="22" fill="#ffd23f"/><path d="M80 122 L150 70 L200 105 L240 80 L320 122Z" fill="#0e3b37"/>
    ${people(270, '#0d0a18', 8)}
    <g transform="translate(318 150)"><path d="M0 0 h50 l-7 70 h-36z" fill="#fff"/><path d="M5 0 v70 M20 0 v70 M35 0 v70" stroke="#d6363b" stroke-width="7"/>
    <circle cx="10" cy="-4" r="9" fill="#fff4d6"/><circle cx="25" cy="-9" r="10" fill="#fff4d6"/><circle cx="40" cy="-4" r="9" fill="#fff4d6"/></g>`,
  sport: () => `<rect width="400" height="250" fill="#7fd1ff"/><rect y="90" width="400" height="160" fill="#2f9e4f"/>
    ${[0,1,2,3,4].map(i => `<rect x="${i*80}" y="90" width="40" height="160" fill="#36ad59"/>`).join('')}
    <path d="M0 200 Q200 150 400 200" stroke="#fff" stroke-width="4" fill="none"/><ellipse cx="200" cy="175" rx="60" ry="18" stroke="#fff" stroke-width="4" fill="none"/>
    <path d="M140 110 v-65 h120 v65" stroke="#fff" stroke-width="7" fill="none"/>
    <path d="M140 45 L160 110 M260 45 L240 110 M150 70 h100" stroke="#ffffff88" stroke-width="2"/>
    <circle cx="290" cy="205" r="24" fill="#fff"/><polygon points="290,195 299,201 296,212 284,212 281,201" fill="#17131f"/>
    <circle cx="80" cy="40" r="20" fill="#ffd23f"/>`,
  food: () => `<rect width="400" height="250" fill="#ffb07a"/><rect y="150" width="400" height="100" fill="#8a4b2a"/>
    <ellipse cx="200" cy="165" rx="110" ry="42" fill="#fff"/><ellipse cx="200" cy="160" rx="82" ry="30" fill="#f4f1ec"/>
    <ellipse cx="178" cy="152" rx="34" ry="13" fill="#c2532b"/><circle cx="222" cy="150" r="13" fill="#2f9e4f"/><circle cx="236" cy="160" r="10" fill="#ffd23f"/><circle cx="210" cy="166" r="9" fill="#d6363b"/>
    <rect x="60" y="120" width="10" height="90" rx="5" fill="#e4dfd8"/><rect x="330" y="120" width="10" height="90" rx="5" fill="#e4dfd8"/>
    <rect x="300" y="60" width="26" height="70" rx="6" fill="#ffffffaa"/><rect x="303" y="90" width="20" height="38" rx="4" fill="#d6363b"/><rect x="290" y="128" width="46" height="8" rx="4" fill="#ffffffaa"/>
    <path d="M40 40 q10 -20 0 -35 M60 50 q10 -20 0 -35" stroke="#ffffff99" stroke-width="5" fill="none" stroke-linecap="round"/>`,
  party: () => `<rect width="400" height="250" fill="#ffb3c7"/>
    ${[[70,70,'#ff5a1f'],[115,50,'#ffd23f'],[300,60,'#b9a7ff'],[345,85,'#7fd1ff']].map(([x,y,c]) => `<path d="M${x} ${y+34} q-6 40 6 80" stroke="#17131f55" stroke-width="2" fill="none"/><ellipse cx="${x}" cy="${y}" rx="26" ry="33" fill="${c}"/>`).join('')}
    <rect x="130" y="150" width="140" height="70" rx="8" fill="#fff"/><rect x="130" y="150" width="140" height="18" fill="#ff5a1f"/>
    <rect x="150" y="105" width="100" height="45" rx="6" fill="#fff4d6"/><path d="M150 118 q12 10 25 0 t25 0 t25 0 t25 0" stroke="#ff5a1f" stroke-width="5" fill="none"/>
    ${[170,200,230].map(x => `<rect x="${x-3}" y="82" width="6" height="24" fill="#7fd1ff"/><ellipse cx="${x}" cy="76" rx="5" ry="8" fill="#ffd23f"/>`).join('')}
    ${Array.from({length: 22}, (_, i) => `<rect x="${(i*53)%400}" y="${(i*37)%140}" width="7" height="12" rx="2" fill="${AV_COLORS[i%6]}" transform="rotate(${i*31} ${(i*53)%400} ${(i*37)%140})"/>`).join('')}
    <rect y="220" width="400" height="30" fill="#17131f"/>`,
  music: () => `<rect width="400" height="250" fill="#10061f"/>
    <polygon points="60,0 90,0 200,200 120,200" fill="#ff5a1f" opacity=".45"/><polygon points="310,0 340,0 280,200 200,200" fill="#7fd1ff" opacity=".35"/><polygon points="185,0 215,0 260,200 140,200" fill="#ffd23f" opacity=".3"/>
    <rect x="40" y="150" width="320" height="16" fill="#2e2940"/>
    <rect x="186" y="100" width="28" height="52" rx="12" fill="#ffd23f"/><circle cx="200" cy="92" r="14" fill="#ffd23f"/>
    ${people(268, '#000', 10, true)}`,
  games: () => `<rect width="400" height="250" fill="#0e3b37"/>
    <g transform="rotate(-12 120 120)"><rect x="60" y="60" width="90" height="125" rx="10" fill="#fff"/><text x="80" y="95" font-family="Unbounded,Arial Black" font-weight="800" font-size="26" fill="#d6363b">A</text><path d="M105 130 l15 -22 l15 22 l-15 22z" fill="#d6363b"/></g>
    <g transform="rotate(8 190 120)"><rect x="150" y="55" width="90" height="125" rx="10" fill="#ffd23f"/><circle cx="195" cy="118" r="22" fill="#ff5a1f"/></g>
    <rect x="265" y="120" width="62" height="62" rx="12" fill="#fff"/>${[[280,135],[311,135],[296,151],[280,167],[311,167]].map(([x,y]) => `<circle cx="${x}" cy="${y}" r="5" fill="#17131f"/>`).join('')}
    <rect x="300" y="40" width="22" height="50" rx="11" fill="#b9a7ff"/><rect x="308" y="88" width="6" height="30" fill="#b9a7ff"/>
    <path d="M0 215 h400 v35 h-400z" fill="#082a27"/>`,
  outdoor: () => `<rect width="400" height="250" fill="#ffd9a0"/><circle cx="300" cy="80" r="40" fill="#ff5a1f"/>
    <path d="M0 140 Q100 120 200 140 T400 140 V250 H0Z" fill="#1aa0b8"/><path d="M0 165 Q100 150 200 165 T400 165 V250 H0Z" fill="#127f94"/>
    <path d="M0 205 Q200 185 400 210 V250 H0Z" fill="#f2d29b"/>
    <path d="M90 210 q-6 -70 18 -120" stroke="#6b4423" stroke-width="9" fill="none"/>
    <path d="M108 90 q-40 -10 -60 20 M108 90 q-10 -35 -45 -40 M108 90 q30 -30 60 -15 M108 90 q40 5 50 40" stroke="#2f9e4f" stroke-width="12" fill="none" stroke-linecap="round"/>`,
};
const art = (cat, v = 0) => `<svg viewBox="0 0 400 250" preserveAspectRatio="xMidYMid slice" role="img" aria-label="${esc(catLabel(cat))} illustration"${v ? ` style="filter:hue-rotate(${v * 55}deg)"` : ''}>${(SCENES[cat] || SCENES.party)()}</svg>`;
const coverOf = (e, v) => e.cover ? `<img src="${esc(e.cover)}" alt="">` : art(e.cat, v);

/* ---------- data ---------- */
const KEY = 'fz-data-1';
let mem = null;
function load() {
  try { const raw = localStorage.getItem(KEY); if (raw) return JSON.parse(raw); } catch (e) {}
  return mem || seed();
}
function save() {
  mem = db;
  try { localStorage.setItem(KEY, JSON.stringify(db)); return true; }
  catch (e) { toast('Could not save in this browser (storage full?). Try smaller photos.'); return false; }
}
const NAMES = ['Aïcha','Brice','Carine','Dimitri','Estelle','Franck','Grâce','Hervé','Inès','Junior','Kelly','Loïc','Mireille','Nadège','Olivier','Paule','Rodrigue','Sandrine','Thierry','Ulrich','Vanessa','Willy','Yannick','Zita'];
function seed() {
  const ev = [
    {id:'movie-night', title:'Friday movie night: the big premiere', cat:'cinema', date:inDays(5,'19:30'), venue:'Cinema hall, Bonapriso', city:'Douala', price:5000, cap:15, deal:0, org:'You', mine:true, sold:9,
      desc:'We booked a private session at the cinema for the premiere of the week’s big blockbuster. Popcorn and a soft drink are included with your ticket. Only 15 seats, first come first served. Show your ticket QR code at the door.'},
    {id:'five-a-side', title:'Sunday five-a-side football', cat:'sport', date:inDays(7,'16:00'), venue:'Stade annexe, Bastos', city:'Yaoundé', price:2000, cap:20, deal:0, org:'Yaoundé Kickers', sold:14, galleryArt:3,
      desc:'Friendly five-a-side tournament, all levels welcome. Four teams of five, 20-minute matches, a cold drink for everyone after the final. Bring your boots and a light and a dark shirt.'},
    {id:'grill-deal', title:'Grill night: 30% off for Friend Zone members', cat:'food', date:inDays(3,'18:00'), venue:'Le Jardin Grill, Akwa', city:'Douala', price:0, cap:40, deal:30, org:'Le Jardin Grill', sold:22,
      desc:'Reserve your free place and get 30% off the whole menu on the night: grilled fish, soya, plantains and drinks. Show your Friend Zone ticket to the waiter when you order.'},
    {id:'rooftop-birthday', title:'Kelly’s 25th rooftop birthday', cat:'party', date:inDays(12,'20:00'), venue:'Rooftop terrace, Bonanjo', city:'Douala', price:10000, cap:40, deal:0, org:'You', mine:true, sold:17,
      desc:'Dress code: all white. Your ticket covers the buffet, two drinks and the DJ until 2 am. Cake at midnight! Money collected goes to the venue and catering.'},
    {id:'afro-live', title:'Afrobeats live night', cat:'music', date:inDays(19,'21:00'), venue:'Club 237, Omnisports', city:'Yaoundé', price:7500, cap:150, deal:0, org:'Nightshift Events', sold:61, galleryArt:4,
      desc:'Three live acts and a DJ set until late. Early tickets at 7,500 FCFA, then 10,000 at the door if any places are left.'},
    {id:'games-karaoke', title:'Board games & karaoke evening', cat:'games', date:inDays(9,'18:30'), venue:'The Lounge, Mvan', city:'Yaoundé', price:3000, cap:25, deal:0, org:'Game Crew', sold:19,
      desc:'Ludo, cards, Monopoly and a karaoke corner. Snacks included. Come alone or with friends: we mix the tables so everyone meets new people.'},
    {id:'kribi-trip', title:'Beach day trip to Kribi', cat:'outdoor', date:inDays(-20,'06:30'), venue:'Departure: Total station, Bonamoussadi', city:'Douala', price:15000, cap:30, deal:0, org:'Weekend Escapes', sold:30, galleryArt:5,
      desc:'Return bus, lunch on the beach and a visit to the Lobé falls. This trip is over: look at the photos and follow the organizer for the next one.'},
  ];
  const tickets = [];
  let n = 0;
  for (const e of ev) {
    let left = e.sold;
    while (left > 0) {
      const qty = left > 3 && n % 4 === 0 ? 2 : 1;
      tickets.push({code:newCode(), eventId:e.id, name:NAMES[n % NAMES.length], phone:'6' + String(70000000 + n * 1234567).slice(0, 8), qty, method:e.price ? (n % 2 ? 'mtn' : 'orange') : 'free', paid:e.price * qty, at:Date.now() - n * 3600e3, used:false, me:false});
      left -= qty; n++;
    }
    delete e.sold;
    e.gallery = []; e.cover = null;
  }
  return {events: ev, tickets};
}
let db = load();
save();

const taken = id => db.tickets.filter(t => t.eventId === id).reduce((s, t) => s + t.qty, 0);
const left = e => e.cap ? Math.max(0, e.cap - taken(e.id)) : Infinity;
const getEv = id => db.events.find(e => e.id === id);

/* ---------- ui bits ---------- */
let toastT;
function toast(msg) { const t = $('#toast'); t.textContent = msg; t.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('show'), 2800); }
function qr(text) { const q = qrcode(0, 'M'); q.addData(text); q.make(); return q.createSvgTag({cellSize: 4, margin: 2, scalable: true}); }
const spotsLine = e => {
  if (!e.cap) return `<span class="spots">${taken(e.id)} going</span>`;
  const l = left(e);
  return `<span class="spots${l <= 5 ? ' low' : ''}">${l ? `${l} of ${e.cap} spots left` : 'Sold out'}</span>`;
};
const meter = e => e.cap ? `<div class="meter"><i style="width:${Math.min(100, taken(e.id) / e.cap * 100)}%"></i></div>` : '';
function card(e) {
  return `<a class="card" href="#event-${esc(e.id)}">
    <div class="cover">${coverOf(e)}<span class="tag">${esc(catLabel(e.cat))}</span>${e.deal ? `<span class="deal">-${+e.deal}%</span>` : ''}${isPast(e) ? '<span class="past">Past event</span>' : ''}</div>
    <div class="body"><h3>${esc(e.title)}</h3>
      <div class="meta"><span>${fmtDate(e.date)} · ${fmtTime(e.date)}</span><span>${esc(e.venue)}, ${esc(e.city)}</span></div>
      <div class="foot"><span class="price">${money(e.price)}${e.price ? ' <small>/ person</small>' : ''}</span>${isPast(e) ? '' : spotsLine(e)}</div>
      ${isPast(e) ? '' : meter(e)}
    </div></a>`;
}

/* ---------- views ---------- */
const state = {q: '', cat: 'all', city: 'all'};
function viewHome() {
  const cities = [...new Set(db.events.map(e => e.city))].sort();
  const hero = db.events.find(e => e.id === 'movie-night') || db.events[0];
  return `<section class="hero"><div class="wrap">
      <div><h1>Make plans. Fill the room.</h1>
        <p>Create an event, let people pay for their place, and scan their ticket at the door. Movie nights, matches, birthdays, restaurant deals.</p>
        <div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn" href="#create">Create an event</a><a class="btn ghost" href="#list">Find something to do</a></div>
        <div class="steps"><span>1 · Create</span><span>2 · People pay & reserve</span><span>3 · Ticket at the door</span></div>
      </div>
      <a class="hero-art" href="#event-${esc(hero.id)}" aria-label="Open ${esc(hero.title)}">${art('cinema')}</a>
    </div></section>
    <div class="wrap" id="list">
      <div class="filters">
        <input id="q" type="search" placeholder="Search events, places, organizers" value="${esc(state.q)}" aria-label="Search">
        <select id="city" aria-label="City" style="width:auto"><option value="all">All cities</option>${cities.map(c => `<option${state.city === c ? ' selected' : ''}>${esc(c)}</option>`).join('')}</select>
      </div>
      <div class="chips" role="group" aria-label="Category">${[{id:'all', label:'All'}, ...CATS].map(c => `<button class="chip${state.cat === c.id ? ' on' : ''}" data-cat="${c.id}">${c.label}</button>`).join('')}</div>
      <div id="results"></div>
    </div>
    <section class="band"><div class="wrap">
      <h2>How Friend Zone works</h2>
      <div class="how">
        <div><b>Create your event</b><p>Title, date, place, price per person and how many people you want. Add photos of past editions to make people want to come.</p></div>
        <div><b>People pay to reserve</b><p>Guests pay with Mobile Money or card. Each payment adds them to your guest list until the event is full.</p></div>
        <div><b>Tickets with a QR code</b><p>Every guest gets a ticket with a unique code. They show it at the entrance on the day.</p></div>
        <div><b>Check in at the door</b><p>From your organizer page, enter the code to let each guest in. A ticket only works once.</p></div>
      </div>
    </div></section>`;
}
function renderResults() {
  const q = state.q.trim().toLowerCase();
  const match = e => (state.cat === 'all' || e.cat === state.cat) && (state.city === 'all' || e.city === state.city) &&
    (!q || [e.title, e.venue, e.city, e.org, e.desc].join(' ').toLowerCase().includes(q));
  const list = db.events.filter(match);
  const up = list.filter(e => !isPast(e)).sort((a, b) => a.date.localeCompare(b.date));
  const past = list.filter(isPast).sort((a, b) => b.date.localeCompare(a.date));
  $('#results').innerHTML = `
    <div class="section-head"><h2>Upcoming events</h2><span class="mute">${up.length} event${up.length === 1 ? '' : 's'} · sample events for the demo</span></div>
    ${up.length ? `<div class="grid">${up.map(card).join('')}</div>` : `<div class="empty">No upcoming event matches. <a href="#create">Create one?</a></div>`}
    ${past.length ? `<div class="section-head"><h2>Past events</h2><span class="mute">See the photos and catch the next one</span></div><div class="grid">${past.map(card).join('')}</div>` : ''}`;
}

function viewEvent(id) {
  const e = getEv(id);
  if (!e) return `<div class="wrap page"><div class="empty">This event doesn’t exist any more. <a href="#home">See all events</a></div></div>`;
  const guests = db.tickets.filter(t => t.eventId === e.id);
  const l = left(e), past = isPast(e);
  const photos = [...(e.gallery || []).map(src => `<img src="${esc(src)}" alt="Photo from a past edition">`),
    ...Array.from({length: e.galleryArt || 0}, (_, i) => art(e.cat, i + 1))];
  const action = past ? `<button class="btn wide" disabled>This event is over</button>`
    : l === 0 ? `<button class="btn wide" disabled>Sold out</button>`
    : `<button class="btn wide" id="reserve">${e.price ? 'Pay & reserve my place' : 'Reserve my place for free'}</button>`;
  return `<section class="ev-hero"><div class="wrap">
      <div class="cover">${coverOf(e)}${e.deal ? `<span class="deal">-${+e.deal}% on the night</span>` : ''}</div>
      <div>
        <span class="pill" style="background:var(--main);color:#fff">${esc(catLabel(e.cat))}</span>
        <h1 style="margin-top:12px">${esc(e.title)}</h1>
        <div class="facts">
          <div><span>When</span><b>${fmtLong(e.date)} · ${fmtTime(e.date)}</b></div>
          <div><span>Where</span><b>${esc(e.venue)}, ${esc(e.city)}</b></div>
          <div><span>Organizer</span><b>${esc(e.org)}</b></div>
        </div>
        <button class="btn ghost small" id="share" style="color:inherit">Copy event link</button>
      </div>
    </div></section>
    <div class="wrap"><a class="back" href="#home">← All events</a></div>
    <div class="wrap ev-body">
      <div>
        <h2>About this event</h2>
        <p style="white-space:pre-line;font-size:17px">${esc(e.desc)}</p>
        ${e.deal ? `<p class="box"><b>Deal:</b> show your Friend Zone ticket on the day to get <b>${+e.deal}% off</b>.</p>` : ''}
        ${photos.length ? `<div class="section-head"><h2>${past ? 'Photos from the event' : 'Photos from past editions'}</h2>
            <div class="gal-nav"><button data-g="-1" aria-label="Previous photo">←</button><button data-g="1" aria-label="Next photo">→</button></div></div>
          <div class="gallery" id="gal" tabindex="0">${photos.map(p => `<figure>${p}</figure>`).join('')}</div>` : ''}
        <div class="section-head"><h2>Who’s going</h2><span class="mute">${taken(e.id)} ${e.cap ? `of ${e.cap} places taken` : 'people'}</span></div>
        <div class="ppl">${guests.slice(0, 24).map((t, i) => `<span class="av" title="${esc(t.name)}" style="background:${AV_COLORS[i % 6]}">${esc(t.name.slice(0, 1).toUpperCase())}</span>`).join('') || '<span class="mute">Be the first to join.</span>'}
          ${guests.length > 24 ? `<span class="av" style="background:var(--soft);color:var(--ink)">+${guests.length - 24}</span>` : ''}</div>
      </div>
      <aside><div class="box sticky">
        <p class="big-price">${money(e.price)}</p><p class="mute" style="margin:0 0 12px">${e.price ? 'per person, paid on Friend Zone' : 'reservation needed'}</p>
        ${past ? '' : `<p style="margin:0 0 6px">${spotsLine(e)}</p>${meter(e)}`}
        <div style="margin-top:16px">${action}</div>
        <p class="hint" style="margin:12px 0 0">You get a ticket with a QR code. Show it at the entrance.</p>
      </div></aside>
    </div>`;
}

function viewCreate() {
  const d = inDays(7, '19:00');
  return `<div class="wrap page"><div class="two">
    <form id="createForm" class="fields" novalidate>
      <div><h1>Create an event</h1><p class="mute">Fill in the details, publish, and share the link. People pay and reserve their place on Friend Zone.</p></div>
      <label>Event name<input name="title" required maxlength="80" placeholder="Saturday movie night"></label>
      <div class="row">
        <label>Category<select name="cat">${CATS.map(c => `<option value="${c.id}">${c.label}</option>`).join('')}</select></label>
        <label>Date and time<input name="date" type="datetime-local" required value="${d}"></label>
      </div>
      <div class="row">
        <label>Place<input name="venue" required placeholder="Cinema hall, Bonapriso"></label>
        <label>City<input name="city" required placeholder="Douala" list="cities"></label>
        <datalist id="cities"><option>Douala</option><option>Yaoundé</option><option>Bafoussam</option><option>Kribi</option><option>Limbe</option></datalist>
      </div>
      <div class="row">
        <label>Price per person (FCFA)<input name="price" type="number" min="0" step="500" value="5000" inputmode="numeric"><span class="hint">Put 0 for a free reservation.</span></label>
        <label>Number of places<input name="cap" type="number" min="1" placeholder="15" inputmode="numeric"><span class="hint">Leave empty for no limit.</span></label>
        <label>Discount on the night (%)<input name="deal" type="number" min="0" max="100" placeholder="e.g. 30" inputmode="numeric"><span class="hint">For restaurant or shop deals.</span></label>
      </div>
      <label>Description<textarea name="desc" required placeholder="What will happen, what the ticket includes, what to bring…"></textarea></label>
      <label>Organizer name<input name="org" value="You" required></label>
      <label>Cover picture<input name="cover" type="file" accept="image/*"><span class="hint">Optional. Without one, we draw a cover for your category.</span></label>
      <label>Photos from past editions<input name="gallery" type="file" accept="image/*" multiple><span class="hint">Optional. Up to 6 photos that make people want to come.</span></label>
      <div class="thumbs" id="thumbs"></div>
      <p id="formErr" class="result bad" hidden></p>
      <div><button class="btn" type="submit">Publish event</button></div>
    </form>
    <aside class="sticky" style="display:grid;gap:10px"><h3>Preview</h3><div id="preview"></div></aside>
  </div></div>`;
}

function ticketHTML(t) {
  const e = getEv(t.eventId) || {title:'Deleted event', date:new Date().toISOString(), venue:'', city:''};
  return `<article class="ticket${t.used ? ' used' : ''}">
    <div class="info">
      <span style="opacity:.8;font-weight:700;font-size:13px">FRIEND ZONE TICKET</span>
      <h3>${esc(e.title)}</h3>
      <span>${fmtLong(e.date)} · ${fmtTime(e.date)}</span>
      <span>${esc(e.venue)}${e.city ? ', ' + esc(e.city) : ''}</span>
      <span>${esc(t.name)} · ${t.qty} place${t.qty > 1 ? 's' : ''} · ${t.paid ? money(t.paid) + ' paid' : 'Free'}</span>
      <span class="state">${t.used ? 'Checked in' : 'Valid · show at the entrance'}</span>
    </div>
    <div class="stub">${qr('FRIENDZONE|' + t.code)}<span class="code">${esc(t.code)}</span></div>
  </article>`;
}
function viewTickets() {
  const mine = db.tickets.filter(t => t.me).sort((a, b) => b.at - a.at);
  return `<div class="wrap page"><h1>My tickets</h1><p class="mute">Show the QR code or the ticket code at the entrance.</p>
    ${mine.length ? `<div class="tlist">${mine.map(t => `<div>${ticketHTML(t)}<p style="margin:8px 4px 0"><a href="#event-${esc(t.eventId)}">See event page</a></p></div>`).join('')}</div>`
      : `<div class="empty">No tickets yet. <a href="#home">Find an event</a> and reserve your place.</div>`}
  </div>`;
}

function viewOrganizer() {
  const evs = db.events.filter(e => e.mine).sort((a, b) => a.date.localeCompare(b.date));
  const ids = new Set(evs.map(e => e.id));
  const ts = db.tickets.filter(t => ids.has(t.eventId));
  const places = ts.reduce((s, t) => s + t.qty, 0), revenue = ts.reduce((s, t) => s + t.paid, 0), inside = ts.filter(t => t.used).length;
  return `<div class="wrap page">
    <div class="section-head" style="margin-top:0"><div><h1>Organizer</h1><p class="mute" style="margin:0">Your events, your guests, and check-in at the door.</p></div><a class="btn" href="#create">Create an event</a></div>
    <div class="kpis">
      <div class="kpi hot"><b>${money(revenue)}</b><span>Collected</span></div>
      <div class="kpi"><b>${places}</b><span>Places sold</span></div>
      <div class="kpi"><b>${evs.length}</b><span>Your events</span></div>
      <div class="kpi"><b>${inside} / ${ts.length}</b><span>Tickets checked in</span></div>
    </div>
    <div class="two">
      <div class="org-ev">
        ${evs.length ? evs.map(e => {
          const g = db.tickets.filter(t => t.eventId === e.id);
          return `<details${e === evs[0] ? ' open' : ''}><summary><span>${esc(e.title)}<br><small class="mute">${fmtDate(e.date)} · ${fmtTime(e.date)} · ${esc(e.city)}</small></span>
              <span>${taken(e.id)}${e.cap ? ' / ' + e.cap : ''} places · ${money(g.reduce((s, t) => s + t.paid, 0))}</span></summary>
            ${meter(e)}
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin:14px 0"><a class="btn small ghost" href="#event-${esc(e.id)}">Open event page</a><button class="btn small ghost" data-copy="${esc(e.id)}">Copy guest list</button><button class="btn small ghost" data-del="${esc(e.id)}">Delete event</button></div>
            ${g.length ? `<div class="scroll"><table><thead><tr><th>Guest</th><th>Ticket code</th><th>Places</th><th>Paid</th><th>Status</th></tr></thead><tbody>
              ${g.map(t => `<tr><td>${esc(t.name)}</td><td><code>${esc(t.code)}</code></td><td>${t.qty}</td><td>${t.paid ? money(t.paid) : 'Free'}</td><td><span class="pill${t.used ? ' in' : ''}">${t.used ? 'Checked in' : 'Not arrived'}</span></td></tr>`).join('')}
            </tbody></table></div>` : '<p class="mute">No guests yet. Share your event link.</p>'}
          </details>`;
        }).join('') : `<div class="empty">You haven’t created an event yet. <a href="#create">Create your first one</a></div>`}
      </div>
      <aside class="checkin sticky">
        <h3>Check in at the door</h3>
        <p style="margin:0;color:#cfe4df">Type the code printed under the guest’s QR code, like ${esc(ts[0]?.code || 'FZ-ABC234')}.</p>
        <form id="checkForm"><input id="codeIn" placeholder="FZ-XXXXXX" autocomplete="off" aria-label="Ticket code"><button class="btn" type="submit">Check in</button></form>
        <div id="checkOut" aria-live="polite"></div>
      </aside>
    </div>
  </div>`;
}

/* ---------- dialogs ---------- */
const dlg = $('#dlg');
function openDlg(html) { $('#dlgBody').innerHTML = html; if (!dlg.open) dlg.showModal(); }
dlg.addEventListener('click', ev => { if (ev.target === dlg || ev.target.closest('[data-close]')) dlg.close(); });

function checkout(e) {
  const max = Math.min(6, left(e));
  openDlg(`<form class="dlg" id="payForm" novalidate>
    <div class="dlg-head"><div><h2 style="font-size:22px;margin:0">${e.price ? 'Pay & reserve' : 'Reserve your place'}</h2><p class="mute" style="margin:4px 0 0">${esc(e.title)}</p></div><button type="button" class="x" data-close aria-label="Close">×</button></div>
    <label>Your name<input name="name" required autocomplete="name"></label>
    <div class="row">
      <label>Phone number<input name="phone" type="tel" required placeholder="6XX XX XX XX" autocomplete="tel"></label>
      <label>Places<select name="qty">${Array.from({length: max}, (_, i) => `<option>${i + 1}</option>`).join('')}</select></label>
    </div>
    ${e.price ? `<div><b style="font-size:14px">Pay with</b><div class="pay" style="margin-top:6px">
      <label><input type="radio" name="method" value="mtn" checked><i style="background:#ffcc00"></i>MTN MoMo</label>
      <label><input type="radio" name="method" value="orange"><i style="background:#ff7900"></i>Orange Money</label>
      <label><input type="radio" name="method" value="card"><i style="background:#17131f"></i>Card</label>
    </div></div>` : ''}
    <div class="total"><span>Total</span><b id="tot">${money(e.price)}</b></div>
    <p id="payErr" class="result bad" hidden></p>
    <button class="btn wide" type="submit">${e.price ? 'Pay now' : 'Confirm reservation'}</button>
    <p class="hint" style="margin:0">Demo: no real money is taken.</p>
  </form>`);
  const f = $('#payForm');
  f.qty.addEventListener('change', () => { $('#tot').textContent = money(e.price * +f.qty.value); });
  f.addEventListener('submit', ev => {
    ev.preventDefault();
    const name = f.name.value.trim(), phone = f.phone.value.replace(/\s/g, ''), qty = +f.qty.value;
    const err = !name ? 'Please enter your name.' : !/^\+?\d{8,13}$/.test(phone) ? 'Please enter a valid phone number.' : qty > left(e) ? 'Not enough places left.' : '';
    if (err) { const p = $('#payErr'); p.textContent = err; p.hidden = false; return; }
    const method = e.price ? f.method.value : 'free';
    openDlg(`<div class="dlg" style="text-align:center"><div class="spinner"></div><h3>${e.price ? (method === 'card' ? 'Processing your card…' : 'Confirm the payment on your phone…') : 'Reserving your place…'}</h3><p class="mute">Simulated payment for the demo.</p></div>`);
    setTimeout(() => {
      const t = {code:newCode(), eventId:e.id, name, phone, qty, method, paid:e.price * qty, at:Date.now(), used:false, me:true};
      db.tickets.push(t); save(); updateCount();
      openDlg(`<div class="dlg"><div class="dlg-head"><div><h2 style="font-size:22px;margin:0">You’re in!</h2><p class="mute" style="margin:4px 0 0">Your ticket is saved in My tickets.</p></div><button type="button" class="x" data-close aria-label="Close">×</button></div>
        ${ticketHTML(t)}<a class="btn wide" href="#tickets" data-close>See my tickets</a></div>`);
      if (location.hash === '#event-' + e.id) render();
    }, 1600);
  });
}

/* ---------- image handling ---------- */
function shrink(file, max = 1100) {
  return new Promise((res, rej) => {
    const img = new Image(), url = URL.createObjectURL(file);
    img.onload = () => {
      const k = Math.min(1, max / Math.max(img.width, img.height)), c = document.createElement('canvas');
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url); res(c.toDataURL('image/jpeg', .78));
    };
    img.onerror = () => { URL.revokeObjectURL(url); rej(new Error('bad image')); };
    img.src = url;
  });
}

/* ---------- binding ---------- */
function bindHome() {
  renderResults();
  $('#q').addEventListener('input', ev => { state.q = ev.target.value; renderResults(); });
  $('#city').addEventListener('change', ev => { state.city = ev.target.value; renderResults(); });
  document.querySelectorAll('[data-cat]').forEach(b => b.addEventListener('click', () => {
    state.cat = b.dataset.cat; document.querySelectorAll('[data-cat]').forEach(x => x.classList.toggle('on', x === b)); renderResults();
  }));
}
function bindEvent(id) {
  const e = getEv(id); if (!e) return;
  $('#reserve')?.addEventListener('click', () => checkout(e));
  $('#share')?.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(location.href.split('#')[0] + '#event-' + e.id); toast('Event link copied'); }
    catch (err) { toast('Copy failed. Copy the address from your browser.'); }
  });
  const gal = $('#gal');
  const step = dir => { const w = gal.firstElementChild?.offsetWidth + 12 || 300; gal.scrollBy({left: dir * w, behavior: 'smooth'}); };
  document.querySelectorAll('[data-g]').forEach(b => b.addEventListener('click', () => step(+b.dataset.g)));
  gal?.addEventListener('keydown', ev => { if (ev.key === 'ArrowLeft') step(-1); if (ev.key === 'ArrowRight') step(1); });
}
function bindCreate() {
  const f = $('#createForm');
  let cover = null, gallery = [];
  const draft = () => ({id:'preview', title:f.title.value || 'Your event name', cat:f.cat.value, date:f.date.value || inDays(7, '19:00'), venue:f.venue.value || 'Place', city:f.city.value || 'City',
    price:Math.max(0, +f.price.value || 0), cap:Math.max(0, +f.cap.value || 0), deal:Math.min(100, Math.max(0, +f.deal.value || 0)), org:f.org.value, cover, gallery});
  const preview = () => { $('#preview').innerHTML = card(draft()).replace('<a class="card" href="#event-preview"', '<div class="card"').replace(/<\/a>$/, '</div>'); };
  f.addEventListener('input', preview);
  f.cover.addEventListener('change', async () => { const file = f.cover.files[0]; try { cover = file ? await shrink(file) : null; } catch (e) { toast('That file is not an image we can read.'); } preview(); });
  f.gallery.addEventListener('change', async () => {
    gallery = [];
    for (const file of [...f.gallery.files].slice(0, 6)) { try { gallery.push(await shrink(file, 900)); } catch (e) {} }
    $('#thumbs').innerHTML = gallery.map(src => `<img src="${esc(src)}" alt="">`).join('');
  });
  preview();
  f.addEventListener('submit', ev => {
    ev.preventDefault();
    const d = draft(), missing = [['title','an event name'],['venue','a place'],['city','a city'],['desc','a description'],['date','a date']].find(([k]) => !f[k].value.trim());
    const err = missing ? `Please add ${missing[1]}.` : new Date(d.date) < new Date() ? 'The date must be in the future.' : '';
    if (err) { const p = $('#formErr'); p.textContent = err; p.hidden = false; return; }
    const e = {...d, id:(d.title.toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'event') + '-' + uid(),
      desc:f.desc.value.trim(), org:f.org.value.trim() || 'You', mine:true};
    db.events.push(e);
    if (!save()) { db.events.pop(); return; }
    toast('Event published! Share the link so people can reserve.');
    location.hash = 'event-' + e.id;
  });
}
function bindOrganizer() {
  const f = $('#checkForm');
  f.addEventListener('submit', ev => {
    ev.preventDefault();
    let code = $('#codeIn').value.trim().toUpperCase().replace(/^FRIENDZONE\|/, '');
    if (code && !code.startsWith('FZ-')) code = 'FZ-' + code.replace(/^FZ/, '');
    const t = db.tickets.find(x => x.code === code), e = t && getEv(t.eventId), out = $('#checkOut');
    if (!t) out.innerHTML = `<div class="result bad">No ticket with code ${esc(code || '(empty)')}. Do not let in.</div>`;
    else if (!e?.mine) out.innerHTML = `<div class="result bad">This ticket is for another organizer’s event.</div>`;
    else if (t.used) out.innerHTML = `<div class="result warn">Already used: ${esc(t.name)} checked in at ${new Date(t.usedAt).toLocaleTimeString('en-GB', {hour:'2-digit', minute:'2-digit'})}.</div>`;
    else {
      t.used = true; t.usedAt = Date.now(); save();
      const keep = `<div class="result ok">Welcome ${esc(t.name)}! ${t.qty} place${t.qty > 1 ? 's' : ''} · ${esc(e.title)}</div>`;
      render(); $('#checkOut').innerHTML = keep; return;
    }
  });
  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const e = getEv(b.dataset.copy), g = db.tickets.filter(t => t.eventId === e.id);
    const text = [e.title, ...g.map(t => `${t.name}\t${t.code}\t${t.qty}\t${t.used ? 'in' : ''}`)].join('\n');
    try { await navigator.clipboard.writeText(text); toast('Guest list copied'); } catch (err) { toast('Copy failed in this browser.'); }
  }));
  document.querySelectorAll('[data-del]').forEach(b => b.addEventListener('click', () => {
    const e = getEv(b.dataset.del);
    openDlg(`<div class="dlg"><h2 style="font-size:22px">Delete “${esc(e.title)}”?</h2><p class="mute">Its page and guest list will be removed. Guests’ tickets stop working.</p>
      <div style="display:flex;gap:8px;justify-content:flex-end"><button class="btn ghost" data-close>Keep it</button><button class="btn" id="yesDel">Delete</button></div></div>`);
    $('#yesDel').addEventListener('click', () => {
      db.events = db.events.filter(x => x.id !== e.id); db.tickets = db.tickets.filter(t => t.eventId !== e.id);
      save(); dlg.close(); updateCount(); render(); toast('Event deleted');
    });
  }));
}

/* ---------- router ---------- */
function updateCount() { const n = db.tickets.filter(t => t.me).length; $('#tcount').textContent = n || ''; }
function render() {
  const h = location.hash.slice(1) || 'home';
  const app = $('#app');
  let nav = h;
  if (h.startsWith('event-')) { app.innerHTML = viewEvent(h.slice(6)); bindEvent(h.slice(6)); nav = 'home'; }
  else if (h === 'create') { app.innerHTML = viewCreate(); bindCreate(); }
  else if (h === 'tickets') app.innerHTML = viewTickets();
  else if (h === 'organizer') { app.innerHTML = viewOrganizer(); bindOrganizer(); }
  else { app.innerHTML = viewHome(); bindHome(); nav = 'home'; if (h === 'list') $('#list').scrollIntoView(); }
  document.querySelectorAll('[data-nav]').forEach(a => a.classList.toggle('on', a.dataset.nav === nav));
  if (h !== 'list') window.scrollTo(0, 0);
}
let lastHash = location.hash;
window.addEventListener('hashchange', () => { if (dlg.open) dlg.close(); lastHash = location.hash; render(); });
updateCount();
render();
}
