const express = require('express');
const crypto = require('crypto');
const path = require('path');
const db = require('./db');
const cfg = require('./config');
const { layout, pages } = require('./views');
const staticPages = require('./static-pages');

const app = express();
app.disable('x-powered-by');
app.set('trust proxy', 1);
app.use(express.urlencoded({ extended: false, limit: '20kb' }));
app.use(express.static(path.join(__dirname, 'public'), { maxAge: '1h' }));

const SESSION_DAYS = 30;
const isProd = process.env.NODE_ENV === 'production';
const randomToken = () => crypto.randomBytes(24).toString('hex');

// ---------- password hashing (scrypt, built into Node) ----------
function hashPassword(pw) {
  const salt = crypto.randomBytes(16).toString('hex');
  return `${salt}:${crypto.scryptSync(pw, salt, 64).toString('hex')}`;
}
function checkPassword(pw, stored) {
  const [salt, hash] = stored.split(':');
  const test = crypto.scryptSync(pw, salt, 64);
  return crypto.timingSafeEqual(test, Buffer.from(hash, 'hex'));
}

// ---------- cookies, sessions, CSRF, flash ----------
function parseCookies(req) {
  const out = {};
  (req.headers.cookie || '').split(';').forEach((p) => {
    const i = p.indexOf('=');
    if (i > 0) out[p.slice(0, i).trim()] = decodeURIComponent(p.slice(i + 1).trim());
  });
  return out;
}
function setCookie(res, name, value, maxAgeSec) {
  const parts = [`${name}=${encodeURIComponent(value)}`, 'Path=/', 'HttpOnly', 'SameSite=Lax', `Max-Age=${maxAgeSec}`];
  if (isProd) parts.push('Secure');
  res.append('Set-Cookie', parts.join('; '));
}

app.use((req, res, next) => {
  req.cookies = parseCookies(req);
  req.user = null;
  const sid = req.cookies.sid;
  if (sid) {
    const s = db.prepare('SELECT * FROM sessions WHERE token = ? AND expires_at > ?').get(sid, Date.now());
    if (s) {
      req.user = db.prepare('SELECT id, name, email, bio, is_admin, created_at FROM users WHERE id = ?').get(s.user_id);
      req.csrf = s.csrf;
    }
  }
  if (!req.user) {
    // Anonymous visitors get a CSRF token in a cookie (double-submit) for the login/signup forms.
    req.csrf = req.cookies.acsrf;
    if (!req.csrf) {
      req.csrf = randomToken();
      setCookie(res, 'acsrf', req.csrf, 60 * 60 * 24);
    }
  }
  if (req.cookies.flash) {
    try { req.flash = JSON.parse(req.cookies.flash); } catch { /* ignore */ }
    setCookie(res, 'flash', '', 0);
  }
  req.unread = req.user ? db.prepare('SELECT COUNT(*) AS n FROM notifications WHERE user_id = ? AND is_read = 0').get(req.user.id).n : 0;
  next();
});

app.use((req, res, next) => {
  if (req.method === 'POST' && (!req.body || req.body._csrf !== req.csrf)) {
    return res.status(403).send(render(req, 'Expired form', pages.static({ title: 'Form expired', html: '<p>Please go back, refresh the page and try again.</p>' })));
  }
  next();
});

function flash(res, type, msg) { setCookie(res, 'flash', JSON.stringify({ type, msg }), 60); }
function render(req, title, body, description) {
  return layout({ title, body, description, user: req.user, csrf: req.csrf, unread: req.unread, flash: req.flash });
}
const requireUser = (req, res, next) => (req.user ? next() : res.redirect('/login'));
const requireAdmin = (req, res, next) => (req.user && req.user.is_admin ? next() : res.status(404).send(render(req, 'Not found', '<h1>Not found</h1>')));

function startSession(res, userId) {
  const token = randomToken();
  db.prepare('INSERT INTO sessions (token, user_id, csrf, expires_at) VALUES (?, ?, ?, ?)').run(token, userId, randomToken(), Date.now() + SESSION_DAYS * 864e5);
  setCookie(res, 'sid', token, SESSION_DAYS * 86400);
}

// Very small in-memory rate limiter for login/signup attempts.
const attempts = new Map();
function tooManyAttempts(key) {
  const now = Date.now();
  const list = (attempts.get(key) || []).filter((t) => now - t < 15 * 60e3);
  list.push(now);
  attempts.set(key, list);
  return list.length > 10;
}

// ---------- helpers ----------
const clean = (v, max) => String(v || '').trim().slice(0, max);
const PLATFORM_HOSTS = {
  youtube: ['youtube.com', 'youtu.be'],
  tiktok: ['tiktok.com'],
  instagram: ['instagram.com'],
  facebook: ['facebook.com', 'fb.com', 'fb.me'],
  x: ['x.com', 'twitter.com'],
  twitch: ['twitch.tv'],
};
function validUrl(url, platform) {
  try {
    const u = new URL(url);
    if (!['http:', 'https:'].includes(u.protocol)) return false;
    const host = u.hostname.replace(/^www\.|^m\./, '');
    const hosts = PLATFORM_HOSTS[platform];
    return !hosts || hosts.some((h) => host === h || host.endsWith(`.${h}`));
  } catch {
    return false;
  }
}
function notify(userId, message, link) {
  db.prepare('INSERT INTO notifications (user_id, message, link) VALUES (?, ?, ?)').run(userId, message, link);
}
function siteStats() {
  return {
    users: db.prepare('SELECT COUNT(*) n FROM users').get().n,
    accounts: db.prepare('SELECT COUNT(*) n FROM accounts').get().n,
    follows: db.prepare('SELECT COUNT(*) n FROM follows').get().n,
  };
}
// Accounts with owner name, supporter count, and whether the viewer already follows each one.
function accountQuery(where, params, viewerId, limit = 20, offset = 0) {
  return db.prepare(`
    SELECT a.*, u.name AS owner_name,
      (SELECT COUNT(*) FROM follows f WHERE f.account_id = a.id) AS followers_here,
      EXISTS(SELECT 1 FROM follows f WHERE f.account_id = a.id AND f.follower_id = ?) AS followed
    FROM accounts a JOIN users u ON u.id = a.user_id
    ${where ? `WHERE ${where}` : ''}
    ORDER BY a.created_at DESC, a.id DESC LIMIT ? OFFSET ?`).all(viewerId || 0, ...params, limit, offset);
}

// ---------- pages ----------
app.get('/', (req, res) => {
  res.send(render(req, '', pages.home({ stats: siteStats(), latest: accountQuery('', [], req.user?.id, 6), user: req.user, csrf: req.csrf })));
});

app.get('/signup', (req, res) => (req.user ? res.redirect('/dashboard') : res.send(render(req, 'Sign up', pages.auth({ mode: 'signup', csrf: req.csrf })))));
app.get('/login', (req, res) => (req.user ? res.redirect('/dashboard') : res.send(render(req, 'Log in', pages.auth({ mode: 'login', csrf: req.csrf })))));

app.post('/signup', (req, res) => {
  const name = clean(req.body.name, 60);
  const email = clean(req.body.email, 120).toLowerCase();
  const password = String(req.body.password || '');
  const fail = (msg) => { req.flash = { type: 'error', msg }; res.status(400).send(render(req, 'Sign up', pages.auth({ mode: 'signup', csrf: req.csrf, values: { name, email } }))); };
  if (tooManyAttempts(`signup:${req.ip}`)) return fail('Too many attempts. Please wait a few minutes.');
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return fail('Please enter your name and a valid email.');
  if (password.length < 8) return fail('Password must be at least 8 characters.');
  if (!req.body.agree) return fail('Please accept the terms and community guidelines.');
  if (db.prepare('SELECT 1 FROM users WHERE email = ?').get(email)) return fail('An account with this email already exists. Try logging in.');
  const isAdmin = cfg.adminEmail && email === cfg.adminEmail ? 1 : 0;
  const { lastInsertRowid } = db.prepare('INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, ?)').run(name, email, hashPassword(password), isAdmin);
  startSession(res, Number(lastInsertRowid));
  flash(res, 'success', `Welcome to ${cfg.siteName}! Add your first account to get discovered.`);
  res.redirect('/dashboard');
});

app.post('/login', (req, res) => {
  const email = clean(req.body.email, 120).toLowerCase();
  const fail = (msg) => { req.flash = { type: 'error', msg }; res.status(400).send(render(req, 'Log in', pages.auth({ mode: 'login', csrf: req.csrf, values: { email } }))); };
  if (tooManyAttempts(`login:${req.ip}`)) return fail('Too many attempts. Please wait a few minutes.');
  const user = db.prepare('SELECT * FROM users WHERE email = ?').get(email);
  if (!user || !checkPassword(String(req.body.password || ''), user.password_hash)) return fail('Wrong email or password.');
  startSession(res, user.id);
  res.redirect('/discover');
});

app.post('/logout', (req, res) => {
  if (req.cookies.sid) db.prepare('DELETE FROM sessions WHERE token = ?').run(req.cookies.sid);
  setCookie(res, 'sid', '', 0);
  res.redirect('/');
});

app.get('/discover', (req, res) => {
  const q = {
    platform: cfg.platforms[req.query.platform] ? req.query.platform : '',
    niche: cfg.niches.includes(req.query.niche) ? req.query.niche : '',
    search: clean(req.query.search, 60),
    hide: req.user && req.query.hide === '1',
  };
  const page = Math.max(1, Math.min(500, parseInt(req.query.page, 10) || 1));
  const where = [];
  const params = [];
  if (q.platform) { where.push('a.platform = ?'); params.push(q.platform); }
  if (q.niche) { where.push('a.niche = ?'); params.push(q.niche); }
  if (q.search) { where.push('(a.handle LIKE ? OR u.name LIKE ? OR a.description LIKE ?)'); const s = `%${q.search}%`; params.push(s, s, s); }
  if (q.hide) { where.push('a.user_id != ? AND NOT EXISTS(SELECT 1 FROM follows f WHERE f.account_id = a.id AND f.follower_id = ?)'); params.push(req.user.id, req.user.id); }
  const perPage = 20;
  const rows = accountQuery(where.join(' AND '), params, req.user?.id, perPage + 1, (page - 1) * perPage);
  res.send(render(req, 'Discover creators', pages.discover({ accounts: rows.slice(0, perPage), hasMore: rows.length > perPage, page, q, user: req.user, csrf: req.csrf })));
});

app.post('/follow/:id', requireUser, (req, res) => {
  const account = db.prepare('SELECT * FROM accounts WHERE id = ?').get(Number(req.params.id));
  const back = req.get('referer') && req.get('referer').startsWith(cfg.baseUrl) ? req.get('referer') : '/discover';
  if (!account || account.user_id === req.user.id) return res.redirect(back);
  const r = db.prepare('INSERT OR IGNORE INTO follows (follower_id, account_id) VALUES (?, ?)').run(req.user.id, account.id);
  if (r.changes) {
    const pl = cfg.platforms[account.platform];
    notify(account.user_id, `${req.user.name} ${pl.verb.toLowerCase()} your ${pl.label} ${account.handle}. Check out their channels!`, `/u/${req.user.id}`);
    flash(res, 'success', `Thanks for supporting ${account.handle}! They've been notified.`);
  }
  res.redirect(back);
});

app.get('/dashboard', requireUser, (req, res) => {
  const accounts = db.prepare('SELECT a.*, (SELECT COUNT(*) FROM follows f WHERE f.account_id = a.id) AS supporters FROM accounts a WHERE user_id = ? ORDER BY id DESC').all(req.user.id);
  res.send(render(req, 'My accounts', pages.dashboard({ user: req.user, csrf: req.csrf, accounts })));
});

app.post('/accounts', requireUser, (req, res) => {
  const v = {
    platform: cfg.platforms[req.body.platform] ? req.body.platform : '',
    url: clean(req.body.url, 300),
    handle: clean(req.body.handle, 60),
    niche: cfg.niches.includes(req.body.niche) ? req.body.niche : '',
    language: clean(req.body.language, 30) || 'English',
    description: clean(req.body.description, 280),
  };
  let error = '';
  if (!v.platform || !v.niche || !v.handle) error = 'Please fill in platform, handle and niche.';
  else if (!validUrl(v.url, v.platform)) error = `That link doesn't look like a ${cfg.platforms[v.platform].label} link.`;
  else if (db.prepare('SELECT COUNT(*) n FROM accounts WHERE user_id = ?').get(req.user.id).n >= 10) error = 'You can list up to 10 accounts.';
  else if (db.prepare('SELECT 1 FROM accounts WHERE url = ?').get(v.url)) error = 'This account is already listed.';
  if (error) {
    req.flash = { type: 'error', msg: error };
    const accounts = db.prepare('SELECT a.*, (SELECT COUNT(*) FROM follows f WHERE f.account_id = a.id) AS supporters FROM accounts a WHERE user_id = ? ORDER BY id DESC').all(req.user.id);
    return res.status(400).send(render(req, 'My accounts', pages.dashboard({ user: req.user, csrf: req.csrf, accounts, values: v })));
  }
  db.prepare('INSERT INTO accounts (user_id, platform, handle, url, niche, language, description) VALUES (?, ?, ?, ?, ?, ?, ?)')
    .run(req.user.id, v.platform, v.handle, v.url, v.niche, v.language, v.description);
  flash(res, 'success', 'Account added! It now appears in Discover.');
  res.redirect('/dashboard');
});

app.post('/accounts/:id/delete', requireUser, (req, res) => {
  db.prepare('DELETE FROM accounts WHERE id = ? AND user_id = ?').run(Number(req.params.id), req.user.id);
  flash(res, 'success', 'Account removed.');
  res.redirect('/dashboard');
});

app.get('/supporters', requireUser, (req, res) => {
  const rows = db.prepare(`
    SELECT f.created_at, f.follower_id, u.name AS follower_name, a.platform, a.handle
    FROM follows f JOIN accounts a ON a.id = f.account_id JOIN users u ON u.id = f.follower_id
    WHERE a.user_id = ? ORDER BY f.id DESC LIMIT 200`).all(req.user.id);
  res.send(render(req, 'Supporters', pages.supporters({ rows, csrf: req.csrf })));
});

app.get('/notifications', requireUser, (req, res) => {
  const rows = db.prepare('SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 100').all(req.user.id);
  db.prepare('UPDATE notifications SET is_read = 1 WHERE user_id = ?').run(req.user.id);
  req.unread = 0;
  res.send(render(req, 'Notifications', pages.notifications({ rows })));
});

app.get('/u/:id', (req, res) => {
  const owner = db.prepare('SELECT id, name, bio, created_at FROM users WHERE id = ?').get(Number(req.params.id));
  if (!owner) return res.status(404).send(render(req, 'Not found', '<h1>Creator not found</h1>'));
  const accounts = accountQuery('a.user_id = ?', [owner.id], req.user?.id, 20);
  res.send(render(req, owner.name, pages.profile({ owner, accounts, user: req.user, csrf: req.csrf })));
});

// ---------- boost (paid ad campaigns) ----------
app.get('/boost', (req, res) => {
  const orders = req.user ? db.prepare('SELECT * FROM boost_orders WHERE user_id = ? ORDER BY id DESC').all(req.user.id) : [];
  res.send(render(req, 'Boost', pages.boost({ user: req.user, csrf: req.csrf, orders }), 'Professionally managed Facebook and Instagram ad campaigns for creators and small businesses.'));
});

app.post('/boost', requireUser, (req, res) => {
  const pkg = cfg.boostPackages.find((p) => p.id === req.body.package);
  const platform = cfg.platforms[req.body.platform] ? req.body.platform : '';
  const target = clean(req.body.target_url, 300);
  const goal = clean(req.body.goal, 30);
  const budget = clean(req.body.budget, 60);
  const contact = clean(req.body.contact, 100);
  if (!pkg || !platform || !goal || !budget || !contact || !validUrl(target)) {
    flash(res, 'error', 'Please fill in all required fields with a valid link.');
    return res.redirect('/boost');
  }
  const { lastInsertRowid } = db.prepare('INSERT INTO boost_orders (user_id, package, platform, target_url, goal, audience, budget, contact, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)')
    .run(req.user.id, pkg.id, platform, target, goal, clean(req.body.audience, 200), budget, contact, clean(req.body.notes, 1000));
  const admins = db.prepare('SELECT id FROM users WHERE is_admin = 1').all();
  admins.forEach((a) => notify(a.id, `New boost order #${lastInsertRowid} (${pkg.name}) from ${req.user.name}`, '/admin'));
  flash(res, 'success', `Order #${lastInsertRowid} received! We'll contact you at ${contact} with payment details.`);
  res.redirect('/boost');
});

// ---------- admin ----------
app.get('/admin', requireAdmin, (req, res) => {
  const orders = db.prepare('SELECT o.*, u.name AS user_name, u.email AS user_email FROM boost_orders o JOIN users u ON u.id = o.user_id ORDER BY o.id DESC').all();
  res.send(render(req, 'Admin', pages.admin({ orders, csrf: req.csrf, stats: siteStats() })));
});

app.post('/admin/orders/:id', requireAdmin, (req, res) => {
  const status = cfg.boostStatuses[req.body.status] ? req.body.status : null;
  const order = db.prepare('SELECT * FROM boost_orders WHERE id = ?').get(Number(req.params.id));
  if (order && status) {
    db.prepare('UPDATE boost_orders SET status = ?, admin_note = ? WHERE id = ?').run(status, clean(req.body.admin_note, 300), order.id);
    if (status !== order.status) notify(order.user_id, `Your boost order #${order.id} is now: ${cfg.boostStatuses[status]}`, '/boost');
  }
  res.redirect('/admin');
});

// ---------- static pages, AdSense ads.txt, robots ----------
for (const [slug, p] of Object.entries(staticPages)) {
  app.get(`/${slug}`, (req, res) => res.send(render(req, p.title, pages.static(p))));
}
app.get('/ads.txt', (req, res) => {
  res.type('text/plain');
  const pub = cfg.adsenseClient.replace(/^ca-/, '');
  res.send(pub ? `google.com, ${pub}, DIRECT, f08c47fec0942fa0\n` : '');
});
app.get('/robots.txt', (req, res) => res.type('text/plain').send(`User-agent: *\nDisallow: /admin\nDisallow: /notifications\nSitemap: ${cfg.baseUrl}/sitemap.xml\n`));
app.get('/sitemap.xml', (req, res) => {
  const urls = ['/', '/discover', '/boost', ...Object.keys(staticPages).map((s) => `/${s}`)];
  res.type('application/xml').send(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls.map((u) => `<url><loc>${cfg.baseUrl}${u}</loc></url>`).join('')}</urlset>`);
});

app.use((req, res) => res.status(404).send(render(req, 'Not found', '<h1>Page not found</h1><p><a href="/">Go home</a></p>')));
app.use((err, req, res, _next) => {
  console.error(err);
  res.status(500).send('Something went wrong.');
});

// Clean up expired sessions once an hour.
setInterval(() => db.prepare('DELETE FROM sessions WHERE expires_at < ?').run(Date.now()), 3600e3).unref();

const port = process.env.PORT || 3000;
if (require.main === module) app.listen(port, () => console.log(`${cfg.siteName} running on http://localhost:${port}`));
module.exports = app;
