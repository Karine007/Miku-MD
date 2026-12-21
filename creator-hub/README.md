# CreatorHive

A website where creators list their YouTube, TikTok, Instagram, Facebook, X and Twitch accounts, find other creators in their niche, and support each other. It makes money two ways:

1. **Google AdSense** ads on the pages.
2. **Boost**: paid Facebook and Instagram ad campaigns that you run for customers.

## What it does

| Feature | Details |
|---|---|
| Accounts | Sign up and log in by email. Passwords are hashed and every form is protected against cross-site request forgery. |
| List accounts | Up to 10 per user, with platform, link, niche, language and description. Each link is checked against its platform's domain. |
| Discover | Filter by platform and niche, search, hide accounts you already follow, 20 per page. |
| "I followed ✓" | Records the follow and notifies the account owner: *"Ana followed your TikTok @x. Check out their channels!"* |
| Supporters | Lists who followed your accounts, with links to their profiles so you can support them back. |
| Notifications | In-site, with an unread count in the menu. |
| Boost | Package cards, an order form, and order status the customer can track. |
| Admin | Lists every boost order. You can change its status and add a note; the customer is notified. |
| AdSense ready | Ad slots (top, sidebar, in-feed), `ads.txt`, privacy policy, terms, `sitemap.xml` and `robots.txt`. |

## Why it isn't a strict "follow-for-follow" site

The original idea was a site where following back is mandatory and proven with a screenshot. It was changed because:

- **YouTube's fake engagement policy names "sub4sub" as a violation.** YouTube removes those subscribers and can strike or terminate channels. TikTok and Instagram have similar rules. Users could lose the accounts they came to grow.
- **Follow-back subscribers don't watch.** YouTube then shows your videos to fewer people.
- **AdSense and Meta are likely to reject a site that sells artificial engagement.** That would block both of your income streams.
- **A screenshot can't prove anything.** It is easy to fake, and you would spend your time settling disputes.

The site still keeps the parts of the idea that work: people discover each other, the account owner is notified when someone follows, and it is easy to follow back. Following back is encouraged but never required. That keeps users' channels safe and keeps the site eligible for AdSense.

## Website or app?

**Start with a website.** It is cheaper, launches today, works on every phone, and AdSense can approve a website. AdMob needs a published app with real users first. Once you have traffic, the site can be wrapped as an Android app (PWA or Trusted Web Activity) for the Play Store.

## Run it on your computer

Requires Node.js 22.5 or newer.

```bash
cd creator-hub
npm install
ADMIN_EMAIL=you@example.com npm start
# open http://localhost:3000 and sign up with that email to become admin
```

## Settings (environment variables)

| Variable | Purpose |
|---|---|
| `SITE_NAME` | Brand name (default CreatorHive) |
| `BASE_URL` | Your public URL, e.g. `https://creatorhive.com` |
| `ADMIN_EMAIL` | The account with this email is the admin |
| `ADSENSE_CLIENT` | `ca-pub-…` once AdSense approves the site |
| `ADSENSE_SLOT_TOP`, `ADSENSE_SLOT_SIDEBAR`, `ADSENSE_SLOT_FEED` | AdSense ad unit IDs |
| `CONTACT_WHATSAPP`, `CONTACT_EMAIL` | Shown on the Contact page and privacy policy |
| `PAYMENT_INSTRUCTIONS`, `CURRENCY` | Text and currency on the Boost page |
| `DATA_DIR` | Where the SQLite database is stored. Put it on a persistent disk. |
| `NODE_ENV=production` | Marks cookies as secure (HTTPS only) |

Edit boost packages, prices, niches and platforms in `config.js`.

## Going live

1. **Domain.** Buy one (about $10/year). AdSense approves your own domain much more easily than a free subdomain.
2. **Hosting.** Use any Node host with a **persistent disk**, because the database is a file: Render (paid instance plus disk), Railway (with a volume), Fly.io (with a volume), or a $5 VPS. Set `DATA_DIR` to the disk's path and `NODE_ENV=production`.
3. **Content before AdSense.** Get real users and add some useful pages, such as growth guides ("How to get your first 1,000 YouTube subscribers"), before applying. AdSense rejects thin or empty sites.
4. **Apply to AdSense.** Then set `ADSENSE_CLIENT` and the slot IDs. `ads.txt` is generated for you.
5. **Payments for Boost.** These are manual at first: you contact the customer, they pay by mobile money, card or transfer, and you mark the order Paid in Admin. Later, connect a gateway such as Flutterwave, Paystack or Stripe for automatic checkout.

## Ideas for later

- Email notifications (needs an email provider such as Resend or Brevo)
- Creator verification badge: confirm ownership by putting a code in the channel bio
- Collab board where creators post collaboration requests
- Blog or guides section (good for SEO and AdSense approval)
- Featured listing: a paid spot at the top of Discover (a second income stream)
- Moderation: report button, ban users
- Move to Postgres (e.g. Supabase) if you outgrow SQLite
