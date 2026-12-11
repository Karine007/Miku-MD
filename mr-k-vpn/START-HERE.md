# Mr. K VPN — start here

## 1. Install the app (2 minutes)

1. Download **mr-k-vpn-arm64.apk** to your phone. (Only if your phone is very
   old and that one won't install, use **mr-k-vpn-armv7.apk**.)
2. Open it. Android asks to allow installing from this source: allow it.
3. Open **Mr. K VPN**. When you first connect, Android asks to allow the VPN:
   tap **OK**.

The app already works as a VPN: go to **Servers → Add**, paste a server
link (vless://, vmess://, trojan://, ss:// or ssh://), then tap the big button.

## 2. Turn on your admin panel (10 minutes, once)

Plans, codes, payments, resellers and your admin panel need a free online
database. You create it once; after that, everything is done from your
phone.

1. Go to **https://supabase.com**, sign up (free), and click **New project**.
   Pick any name (e.g. `mrk-vpn`), choose a database password, choose the
   region closest to your users (e.g. *West EU*), then click **Create**.
   Wait about 2 minutes.
2. In the left menu, open **SQL Editor**, then **New query**.
3. Open the file **schema.sql** (I sent it to you), copy all of it, paste it
   into the editor, and click **Run**. It should say *Success*.
4. In the left menu, open **Project Settings → API** (or **Data API**) and copy:
   - the **Project URL** (looks like `https://abcdxyz.supabase.co`)
   - the **anon** / **publishable** key (a long text)
5. **Send me those two values.** They're meant to be public: the app shows
   them to every phone anyway. **Never** send the `service_role` / secret key.

I then connect every copy of the app to your backend. You don't reinstall
anything: the app picks it up the next time it's opened.

## 3. Become the admin (30 seconds)

1. Close and reopen Mr. K VPN on **your** phone.
2. Go to **Settings → Become administrator** and confirm.
   Only the first phone can do this, so do it before you share the app.
3. **Settings → Open the admin space** is now there. From it you control
   everything that all your users see:
   - **Resellers & settings:** your Orange Money and MTN MoMo numbers, the
     payment name, WhatsApp and Telegram for help, the home screen message,
     and the update link.
   - **Offers:** what users can buy (e.g. *Mini · 5 GB · 7 days · 500 F*).
   - **Servers:** the VPN servers your paying users get.
   - **Codes:** create activation codes to sell.
   - **Payments:** approve or refuse Mobile Money payments (check your SMS first).

## 4. Get a VPN server

The app needs at least one VPN server to send traffic through. The usual way:
rent a small server (about 3–6 USD a month, e.g. Hetzner, Contabo, Vultr,
DigitalOcean), install the free **3x-ui** panel on it, create a *VLESS*
inbound, copy its link, and paste it in **Admin → Servers**.
Tell me when you have the server, and I'll guide you step by step.

## Keep safe

- **mrk-release.jks** and **mrk-keystore-password.txt** are your app's
  signing key. Keep them somewhere private (e.g. your own Google Drive).
  Every future update of Mr. K VPN must be signed with this same key, or
  phones will refuse to install it.
