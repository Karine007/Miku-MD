// HTML templates. Every value from users goes through esc() so it can't inject HTML.
const cfg = require('./config');

const esc = (v) =>
  String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const platformBadge = (p) => {
  const pl = cfg.platforms[p] || { label: p, color: '#555' };
  return `<span class="badge" style="background:${pl.color}">${esc(pl.label)}</span>`;
};

const options = (list, selected) =>
  list.map(([v, l]) => `<option value="${esc(v)}"${v === selected ? ' selected' : ''}>${esc(l)}</option>`).join('');
const platformOptions = (sel, withAll) =>
  (withAll ? '<option value="">All platforms</option>' : '') + options(Object.entries(cfg.platforms).map(([k, v]) => [k, v.label]), sel);
const nicheOptions = (sel, withAll) =>
  (withAll ? '<option value="">All niches</option>' : '') + options(cfg.niches.map((n) => [n, n]), sel);

// AdSense unit, or a labelled placeholder until AdSense is configured.
function adSlot(name) {
  const slot = cfg.adsenseSlots[name];
  if (cfg.adsenseClient && slot) {
    return `<div class="ad"><ins class="adsbygoogle" style="display:block" data-ad-client="${esc(cfg.adsenseClient)}" data-ad-slot="${esc(slot)}" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>`;
  }
  return `<div class="ad ad-placeholder">Ad space (${esc(name)})</div>`;
}

function layout({ title, user, csrf, unread = 0, flash, body, description }) {
  const adsHead = cfg.adsenseClient
    ? `<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${esc(cfg.adsenseClient)}" crossorigin="anonymous"></script>`
    : '';
  const nav = user
    ? `<a href="/discover">Discover</a>
       <a href="/dashboard">My accounts</a>
       <a href="/supporters">Supporters</a>
       <a href="/notifications">Notifications${unread ? ` <span class="pill">${unread}</span>` : ''}</a>
       <a href="/boost" class="nav-cta">Boost</a>
       ${user.is_admin ? '<a href="/admin">Admin</a>' : ''}
       <form method="post" action="/logout" class="inline"><input type="hidden" name="_csrf" value="${esc(csrf)}"><button class="link">Log out</button></form>`
    : `<a href="/discover">Discover</a><a href="/boost">Boost</a><a href="/login">Log in</a><a href="/signup" class="nav-cta">Sign up free</a>`;
  return `<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(title ? `${title} · ${cfg.siteName}` : cfg.siteName)}</title>
<meta name="description" content="${esc(description || cfg.tagline)}">
<link rel="stylesheet" href="/style.css">
${adsHead}
</head><body>
<header class="topbar"><div class="wrap">
  <a href="/" class="logo">🐝 ${esc(cfg.siteName)}</a>
  <input type="checkbox" id="menu" class="menu-toggle"><label for="menu" class="menu-btn">☰</label>
  <nav>${nav}</nav>
</div></header>
<main class="wrap">
${flash ? `<div class="flash ${esc(flash.type)}">${esc(flash.msg)}</div>` : ''}
${body}
</main>
<footer><div class="wrap">
  <span>© ${new Date().getFullYear()} ${esc(cfg.siteName)}</span>
  <a href="/about">About</a><a href="/guidelines">Community guidelines</a><a href="/privacy">Privacy policy</a><a href="/terms">Terms</a><a href="/contact">Contact</a>
</div></footer>
</body></html>`;
}

function accountCard(a, { user, csrf, followed }) {
  const pl = cfg.platforms[a.platform] || { verb: 'Followed' };
  const own = user && a.user_id === user.id;
  let action = '';
  if (!user) action = `<a class="btn small" href="/signup">Join to connect</a>`;
  else if (own) action = `<span class="muted small">Your account</span>`;
  else if (followed) action = `<span class="done">✓ ${esc(pl.verb)}</span>`;
  else
    action = `<form method="post" action="/follow/${a.id}" class="inline"><input type="hidden" name="_csrf" value="${esc(csrf)}"><button class="btn small">I ${esc(pl.verb.toLowerCase())} ✓</button></form>`;
  return `<div class="card account">
  <div class="row">${platformBadge(a.platform)}<span class="niche">${esc(a.niche)}</span><span class="muted small">${esc(a.language)}</span></div>
  <h3><a href="${esc(a.url)}" target="_blank" rel="noopener nofollow ugc">${esc(a.handle)}</a></h3>
  <p class="small">by <a href="/u/${a.user_id}">${esc(a.owner_name)}</a>${a.followers_here ? ` · ${a.followers_here} supporter${a.followers_here > 1 ? 's' : ''} here` : ''}</p>
  ${a.description ? `<p>${esc(a.description)}</p>` : ''}
  <div class="row actions"><a class="btn small ghost" href="${esc(a.url)}" target="_blank" rel="noopener nofollow ugc">Visit ↗</a>${action}</div>
</div>`;
}

const pages = {
  home: ({ stats, latest, user, csrf }) => `
<section class="hero">
  <h1>Grow with creators who actually watch.</h1>
  <p class="lead">${esc(cfg.tagline)} List your YouTube, TikTok, Instagram or Facebook, find creators in your niche, support each other, and boost your best content with real ad campaigns.</p>
  <div class="row center">
    ${user ? '<a class="btn" href="/dashboard">Add your account</a>' : '<a class="btn" href="/signup">Create free account</a>'}
    <a class="btn ghost" href="/discover">Explore creators</a>
  </div>
  <p class="muted small">${stats.users} creators · ${stats.accounts} accounts listed · ${stats.follows} connections made</p>
</section>
${adSlot('top')}
<section class="grid3">
  <div class="card"><h3>1. List your accounts</h3><p>Add your channels with your niche and language so the right people find you.</p></div>
  <div class="card"><h3>2. Discover & support</h3><p>Browse creators by platform and niche. When you follow someone, they get notified that you support them.</p></div>
  <div class="card"><h3>3. Boost what works</h3><p>Want faster growth? Order a professionally managed Facebook / Instagram ad campaign.</p></div>
</section>
<h2>Newest creators</h2>
<div class="grid3">${latest.map((a) => accountCard(a, { user, csrf, followed: a.followed })).join('') || '<p class="muted">No accounts yet. Be the first!</p>'}</div>
<p class="center"><a href="/discover">See all creators →</a></p>`,

  auth: ({ mode, csrf, values = {} }) => `
<div class="narrow card">
<h1>${mode === 'signup' ? 'Create your account' : 'Log in'}</h1>
<form method="post" action="/${mode}">
<input type="hidden" name="_csrf" value="${esc(csrf)}">
${mode === 'signup' ? `<label>Name or brand<input name="name" required maxlength="60" value="${esc(values.name)}"></label>` : ''}
<label>Email<input type="email" name="email" required maxlength="120" value="${esc(values.email)}"></label>
<label>Password<input type="password" name="password" required minlength="8" maxlength="200"></label>
${mode === 'signup' ? '<label class="check"><input type="checkbox" name="agree" required> I agree to the <a href="/terms" target="_blank">terms</a> and <a href="/guidelines" target="_blank">community guidelines</a></label>' : ''}
<button class="btn full">${mode === 'signup' ? 'Sign up' : 'Log in'}</button>
</form>
<p class="small center">${mode === 'signup' ? 'Already have an account? <a href="/login">Log in</a>' : 'New here? <a href="/signup">Create an account</a>'}</p>
</div>`,

  discover: ({ accounts, q, user, csrf, page, hasMore }) => {
    const qs = (p) => `?platform=${encodeURIComponent(q.platform)}&niche=${encodeURIComponent(q.niche)}&search=${encodeURIComponent(q.search)}&hide=${q.hide ? 1 : ''}&page=${p}`;
    return `
<h1>Discover creators</h1>
<form class="filters card" method="get" action="/discover">
  <select name="platform">${platformOptions(q.platform, true)}</select>
  <select name="niche">${nicheOptions(q.niche, true)}</select>
  <input name="search" placeholder="Search name or handle" value="${esc(q.search)}" maxlength="60">
  ${user ? `<label class="check"><input type="checkbox" name="hide" value="1"${q.hide ? ' checked' : ''}> Hide ones I follow</label>` : ''}
  <button class="btn small">Filter</button>
</form>
<div class="layout-side">
  <div>
    <div class="grid2">${accounts.map((a, i) => accountCard(a, { user, csrf, followed: a.followed }) + (i === 5 ? `<div class="card">${adSlot('inFeed')}</div>` : '')).join('') || '<p class="muted">No creators match these filters yet.</p>'}</div>
    <div class="row center pager">${page > 1 ? `<a class="btn ghost small" href="/discover${qs(page - 1)}">← Previous</a>` : ''}${hasMore ? `<a class="btn ghost small" href="/discover${qs(page + 1)}">Next →</a>` : ''}</div>
  </div>
  <aside>${adSlot('sidebar')}
    <div class="card small"><b>Tip:</b> Follow creators whose content you'd genuinely watch. Engaged followers help your account in the algorithm; inactive ones can hurt it.</div>
  </aside>
</div>`;
  },

  dashboard: ({ user, csrf, accounts, values = {} }) => `
<h1>My accounts</h1>
<div class="layout-side">
<div>
${accounts.length ? accounts.map((a) => `
  <div class="card account">
    <div class="row">${platformBadge(a.platform)}<span class="niche">${esc(a.niche)}</span></div>
    <h3><a href="${esc(a.url)}" target="_blank" rel="noopener">${esc(a.handle)}</a></h3>
    <p class="small">${a.supporters} supporter${a.supporters === 1 ? '' : 's'} on ${esc(cfg.siteName)}</p>
    <form method="post" action="/accounts/${a.id}/delete" class="inline" onsubmit="return confirm('Remove this account?')"><input type="hidden" name="_csrf" value="${esc(csrf)}"><button class="link danger">Remove</button></form>
  </div>`).join('') : '<p class="muted">You haven\'t listed any accounts yet. Add one to start getting discovered.</p>'}
</div>
<aside class="card">
<h2>Add an account</h2>
<form method="post" action="/accounts">
<input type="hidden" name="_csrf" value="${esc(csrf)}">
<label>Platform<select name="platform" required>${platformOptions(values.platform)}</select></label>
<label>Link to your profile / channel<input type="url" name="url" required maxlength="300" placeholder="https://www.youtube.com/@yourchannel" value="${esc(values.url)}"></label>
<label>Handle / channel name<input name="handle" required maxlength="60" placeholder="@yourname" value="${esc(values.handle)}"></label>
<label>Niche<select name="niche" required>${nicheOptions(values.niche)}</select></label>
<label>Main language<input name="language" maxlength="30" value="${esc(values.language || 'English')}"></label>
<label>Short description<textarea name="description" maxlength="280" rows="3" placeholder="What is your content about?">${esc(values.description)}</textarea></label>
<button class="btn full">Add account</button>
</form>
</aside>
</div>`,

  supporters: ({ rows, csrf }) => `
<h1>Your supporters</h1>
<p class="muted">People on ${esc(cfg.siteName)} who said they followed your accounts. Check out their channels and support them back if you like their content. Following back is never required.</p>
${rows.length ? `<div class="list">${rows.map((r) => `
  <div class="card row between">
    <div><b><a href="/u/${r.follower_id}">${esc(r.follower_name)}</a></b> ${esc((cfg.platforms[r.platform] || {}).verb || 'followed')} ${platformBadge(r.platform)} <b>${esc(r.handle)}</b><br><span class="muted small">${esc(r.created_at)} UTC</span></div>
    <a class="btn small ghost" href="/u/${r.follower_id}">View their accounts</a>
  </div>`).join('')}</div>` : '<p class="muted">No supporters yet. Tip: being active in Discover is the fastest way to get noticed.</p>'}`,

  notifications: ({ rows }) => `
<h1>Notifications</h1>
${rows.length ? `<div class="list">${rows.map((n) => `<div class="card ${n.is_read ? '' : 'unread'}"><a href="${esc(n.link || '#')}">${esc(n.message)}</a><br><span class="muted small">${esc(n.created_at)} UTC</span></div>`).join('')}</div>` : '<p class="muted">Nothing yet.</p>'}`,

  profile: ({ owner, accounts, user, csrf }) => `
<h1>${esc(owner.name)}</h1>
${owner.bio ? `<p>${esc(owner.bio)}</p>` : ''}
<p class="muted small">Member since ${esc(owner.created_at.slice(0, 10))}</p>
<div class="grid2">${accounts.map((a) => accountCard(a, { user, csrf, followed: a.followed })).join('') || '<p class="muted">No accounts listed.</p>'}</div>`,

  boost: ({ user, csrf, orders }) => `
<section class="hero small-hero">
<h1>Boost your content with real ads</h1>
<p class="lead">We design and run Facebook & Instagram ad campaigns that put your video, page or product in front of the right audience. You choose the goal, we handle targeting, setup and optimisation.</p>
</section>
<div class="grid4">${cfg.boostPackages.map((p) => `
  <div class="card package${p.popular ? ' popular' : ''}">
    ${p.popular ? '<span class="pill">Most popular</span>' : ''}
    <h3>${esc(p.name)}</h3>
    <p class="price">${p.price == null ? 'Quote' : `${esc(cfg.currency)} ${p.price}`}</p>
    <p class="muted small">${esc(p.duration)}${p.price != null ? ' · service fee' : ''}</p>
    <ul>${p.features.map((f) => `<li>${esc(f)}</li>`).join('')}</ul>
  </div>`).join('')}</div>
<p class="muted small">The package price is our management fee. Your ad budget (what Facebook/Instagram charges to show the ads) is separate and is spent 100% on your campaign. Results depend on your content and budget; we never sell fake followers or bot engagement.</p>
${user ? `
<div class="card narrow-wide">
<h2>Order a boost</h2>
<form method="post" action="/boost">
<input type="hidden" name="_csrf" value="${esc(csrf)}">
<div class="grid2 tight">
<label>Package<select name="package" required>${options(cfg.boostPackages.map((p) => [p.id, p.name]), 'growth')}</select></label>
<label>Platform to promote<select name="platform" required>${platformOptions('facebook')}</select></label>
</div>
<label>Link to promote (video, page, post or profile)<input type="url" name="target_url" required maxlength="300"></label>
<label>Goal<select name="goal" required>${options([['followers', 'More followers / subscribers'], ['views', 'More video views'], ['engagement', 'More likes & comments'], ['traffic', 'Website traffic'], ['sales', 'Sales / leads']], 'followers')}</select></label>
<label>Target audience (countries, age, interests)<input name="audience" maxlength="200" placeholder="e.g. Worldwide English speakers, 18-34, interested in gaming"></label>
<label>Ad budget you plan to spend<input name="budget" required maxlength="60" placeholder="e.g. $5/day for 7 days"></label>
<label>WhatsApp number or email to reach you<input name="contact" required maxlength="100"></label>
<label>Anything else?<textarea name="notes" rows="3" maxlength="1000"></textarea></label>
<button class="btn full">Place order</button>
</form>
<p class="small muted">${esc(cfg.paymentInstructions)}</p>
</div>
${orders.length ? `<h2>My boost orders</h2><div class="list">${orders.map((o) => `
  <div class="card row between"><div><b>#${o.id} · ${esc((cfg.boostPackages.find((p) => p.id === o.package) || {}).name || o.package)}</b> ${platformBadge(o.platform)}<br><span class="small">${esc(o.target_url)}</span>${o.admin_note ? `<br><span class="small">Note from us: ${esc(o.admin_note)}</span>` : ''}</div><span class="status s-${esc(o.status)}">${esc(cfg.boostStatuses[o.status] || o.status)}</span></div>`).join('')}</div>` : ''}
` : `<p class="center"><a class="btn" href="/signup">Create an account to order a boost</a></p>`}`,

  admin: ({ orders, csrf, stats }) => `
<h1>Admin</h1>
<p class="muted">${stats.users} users · ${stats.accounts} accounts · ${stats.follows} connections · ${orders.length} boost orders</p>
<h2>Boost orders</h2>
<div class="table-wrap"><table>
<tr><th>#</th><th>Date</th><th>Customer</th><th>Package</th><th>Link / goal</th><th>Budget</th><th>Contact</th><th>Status</th></tr>
${orders.map((o) => `<tr>
<td>${o.id}</td><td class="small">${esc(o.created_at)}</td><td>${esc(o.user_name)}<br><span class="small muted">${esc(o.user_email)}</span></td>
<td>${esc(o.package)}<br>${platformBadge(o.platform)}</td>
<td class="small"><a href="${esc(o.target_url)}" target="_blank" rel="noopener">${esc(o.target_url)}</a><br>Goal: ${esc(o.goal)}<br>${esc(o.audience)}${o.notes ? `<br><i>${esc(o.notes)}</i>` : ''}</td>
<td>${esc(o.budget)}</td><td>${esc(o.contact)}</td>
<td><form method="post" action="/admin/orders/${o.id}"><input type="hidden" name="_csrf" value="${esc(csrf)}">
<select name="status">${options(Object.entries(cfg.boostStatuses), o.status)}</select>
<input name="admin_note" placeholder="Note to customer" value="${esc(o.admin_note)}" maxlength="300">
<button class="btn small">Save</button></form></td></tr>`).join('')}
</table></div>`,

  static: ({ title, html }) => `<article class="prose card"><h1>${esc(title)}</h1>${html}</article>`,
};

module.exports = { layout, pages, esc };
