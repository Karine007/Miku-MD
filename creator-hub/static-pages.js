// About / guidelines / privacy / terms / contact. A privacy policy is required by Google AdSense.
// These are starting templates: have them reviewed before launch.
const cfg = require('./config');
const { esc } = require('./views');
const site = esc(cfg.siteName);
const contact = [cfg.contactEmail && `Email: ${esc(cfg.contactEmail)}`, cfg.contactWhatsApp && `WhatsApp: ${esc(cfg.contactWhatsApp)}`].filter(Boolean).join('<br>') || 'Contact details coming soon.';

module.exports = {
  about: {
    title: `About ${cfg.siteName}`,
    html: `<p>${site} is a community where new and growing creators on YouTube, TikTok, Instagram, Facebook and more get discovered by people who share their interests.</p>
<p>List your accounts, browse creators by niche and language, and support the ones you enjoy. When you follow someone, they get notified, so they can discover you too.</p>
<p>For faster growth, our <a href="/boost">Boost</a> service runs professionally managed Facebook and Instagram ad campaigns for your content.</p>`,
  },
  guidelines: {
    title: 'Community guidelines',
    html: `<ul>
<li><b>Follow because you're interested.</b> Support creators whose content you'd genuinely watch. Real, engaged audiences are what make accounts grow.</li>
<li><b>No "follow for follow" demands.</b> Nobody is required to follow back, and you may not demand follow-backs, screenshots or payment in exchange for following. YouTube, TikTok and Instagram forbid "sub4sub" and similar exchanges and can remove followers or penalise accounts that take part.</li>
<li><b>Be honest.</b> Only click "I followed" when you actually did.</li>
<li><b>Only list accounts you own</b>, with content that follows each platform's rules.</li>
<li><b>No spam, scams, adult content, hate or harassment.</b> We remove accounts that break these rules.</li>
</ul>`,
  },
  privacy: {
    title: 'Privacy policy',
    html: `<p>Last updated: ${new Date().toISOString().slice(0, 10)}</p>
<h3>What we collect</h3><p>Your name, email, a hashed password, the social accounts you list, the accounts you mark as followed, and details you enter when ordering a boost (link, budget, contact).</p>
<h3>How we use it</h3><p>To run the site, show your listed accounts to other members, send you notifications, and deliver boost services you order. We do not sell your personal data.</p>
<h3>Cookies & advertising</h3><p>We use essential cookies to keep you logged in. We show ads through Google AdSense. Google and its partners use cookies to serve ads based on your visits to this and other websites. You can opt out of personalised advertising at <a href="https://www.google.com/settings/ads" rel="noopener" target="_blank">Google Ads Settings</a>. See <a href="https://policies.google.com/technologies/partner-sites" rel="noopener" target="_blank">how Google uses data</a>.</p>
<h3>Your rights</h3><p>You can delete your listed accounts at any time, and ask us to delete your whole account by contacting us.</p>
<h3>Contact</h3><p>${contact}</p>`,
  },
  terms: {
    title: 'Terms of use',
    html: `<p>By using ${site} you agree to our <a href="/guidelines">community guidelines</a>.</p>
<p>${site} is not affiliated with YouTube, TikTok, Meta, X or Twitch. You are responsible for following each platform's terms of service.</p>
<p><b>Boost services:</b> the package price is our management fee; your advertising budget is paid to the ad platform. Results (views, followers, sales) depend on your content, budget and audience and are not guaranteed. Ads must comply with Meta's advertising policies; we may refuse content that doesn't. Refunds for campaigns that have not started can be requested by contacting us.</p>
<p>We may suspend accounts that break these terms.</p>`,
  },
  contact: {
    title: 'Contact us',
    html: `<p>${contact}</p>`,
  },
};
