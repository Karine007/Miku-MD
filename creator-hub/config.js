// Edit this file (or set environment variables) to customise the site.
module.exports = {
  siteName: process.env.SITE_NAME || 'CreatorHive',
  tagline: 'Get discovered by real people who care about your niche.',
  baseUrl: process.env.BASE_URL || 'http://localhost:3000',

  // Whoever signs up with this email becomes the admin (sees and manages boost orders).
  adminEmail: (process.env.ADMIN_EMAIL || '').toLowerCase(),

  // Google AdSense: set ADSENSE_CLIENT to your publisher id, e.g. ca-pub-1234567890123456.
  // Leave it empty until AdSense approves the site: placeholder boxes are shown instead.
  adsenseClient: process.env.ADSENSE_CLIENT || '',
  adsenseSlots: {
    top: process.env.ADSENSE_SLOT_TOP || '',
    sidebar: process.env.ADSENSE_SLOT_SIDEBAR || '',
    inFeed: process.env.ADSENSE_SLOT_FEED || '',
  },

  // Contact shown on the boost page and order confirmations.
  contactWhatsApp: process.env.CONTACT_WHATSAPP || '',
  contactEmail: process.env.CONTACT_EMAIL || '',

  // How customers pay for boosts until an online payment gateway is connected.
  paymentInstructions:
    process.env.PAYMENT_INSTRUCTIONS ||
    'After you place your order we will contact you on WhatsApp or email with the payment details (mobile money, card or bank transfer). Your campaign starts once payment is confirmed.',
  currency: process.env.CURRENCY || 'USD',

  platforms: {
    youtube: { label: 'YouTube', color: '#ff0033', verb: 'Subscribed' },
    tiktok: { label: 'TikTok', color: '#111111', verb: 'Followed' },
    instagram: { label: 'Instagram', color: '#d62976', verb: 'Followed' },
    facebook: { label: 'Facebook', color: '#1877f2', verb: 'Followed' },
    x: { label: 'X (Twitter)', color: '#333333', verb: 'Followed' },
    twitch: { label: 'Twitch', color: '#9146ff', verb: 'Followed' },
  },

  niches: [
    'Gaming', 'Music', 'Comedy', 'Education', 'Tech', 'Beauty & Fashion', 'Fitness',
    'Food & Cooking', 'Travel', 'Business & Finance', 'Lifestyle & Vlogs', 'Sports',
    'Art & Design', 'Kids & Family', 'News & Politics', 'Religion & Faith', 'Other',
  ],

  // Paid boost packages (you run the ad campaigns yourself). Prices are examples: change them.
  boostPackages: [
    {
      id: 'starter',
      name: 'Starter Boost',
      price: 15,
      duration: '3 days',
      features: ['1 Facebook / Instagram ad campaign', 'Audience targeting by country & interest', 'Results summary at the end'],
    },
    {
      id: 'growth',
      name: 'Growth Boost',
      price: 40,
      duration: '7 days',
      features: ['Facebook + Instagram campaign', 'Ad copy written for you', '2 audience tests (A/B)', 'Mid-campaign optimisation', 'Detailed results report'],
      popular: true,
    },
    {
      id: 'pro',
      name: 'Pro Campaign',
      price: 100,
      duration: '14 days',
      features: ['Full funnel campaign (awareness → followers/sales)', 'Creative advice for your video/image', '3+ audience tests', 'Retargeting setup', 'Weekly reports + strategy call'],
    },
    {
      id: 'custom',
      name: 'Custom',
      price: null,
      duration: 'You choose',
      features: ['Tell us your goal and budget', 'We send you a tailored quote'],
    },
  ],

  boostStatuses: {
    pending_payment: 'Waiting for payment',
    paid: 'Paid – queued',
    running: 'Campaign running',
    completed: 'Completed',
    cancelled: 'Cancelled',
  },
};
