# Mr. K VPN

An Android VPN app with plans, activation codes, Mobile Money payments,
resellers and an admin space. It's built with Flutter, uses the Xray engine for
VLESS / VMess / Trojan / Shadowsocks, and has its own SSH tunnel with custom
HTTP payloads and SSL/SNI. A Supabase database is the backend.

![Mr. K VPN screens](docs/screens.png)

> All code here is original. The VPN engine comes from the open-source
> [`flutter_v2ray_client`](https://pub.dev/packages/flutter_v2ray_client)
> plugin (MIT license), which bundles Xray-core.

## Features

| | |
|---|---|
| **Connect** | One big button, live speed, data used and a timer. Optionally checks that Internet really works through the server. |
| **Protocols** | `vless://`, `vmess://`, `trojan://`, `ss://`, Xray JSON, and `ssh://` |
| **SSH tunnel** | Direct, through an HTTP proxy / CDN, with a custom HTTP payload (`[host] [crlf] [ua] [split]`…), SSL/TLS with custom SNI. Keeps the connection alive and reconnects automatically. |
| **Servers** | Plan servers (sent by your backend only to phones with an active plan) plus the user's own links. Ping test, plus **automatic failover** to the next server. |
| **Import** | Paste from clipboard (several links at once), type a link, import a `.json`/`.txt` file, or build an SSH config with a form. |
| **Plans** | Data (GB) + duration. A new plan stacks on an active one. The app reports data used, and disconnects when the plan ends. |
| **Activation codes** | 6-character codes (e.g. `K7P2QX`), one use each. |
| **Mobile Money** | Orange Money / MTN MoMo: the user sends money to your number, then sends the number that paid and the transaction ID. You approve in the admin space. |
| **Resellers** | A reseller has a data stock and an invite code, and loads plans on their clients by phone ID. |
| **Phone ID** | Each phone gets an ID like `MK-7KQ2-X9PM`, plus a hidden secret that proves the ID is really that phone's. |
| **Admin space** | Validate payments, create codes, load a plan on an ID, manage servers / offers / resellers, and edit payment numbers, support contacts, the home screen message and update link. Shows stats. |
| **Extras** | French / English. Hotspot sharing (HTTP proxy :8080 and SOCKS :1080 for devices on your hotspot). Apps that skip the VPN. Update notice. Log viewer. WhatsApp / Telegram help buttons. |

## Folder map

```
mr-k-vpn/
├─ lib/
│  ├─ main.dart                 app shell, theme, tabs
│  ├─ config.dart               build-time settings (Supabase keys, ports)
│  ├─ i18n.dart                 French + English texts
│  ├─ services/
│  │  ├─ app_state.dart         connect / failover / reconnect / data usage
│  │  ├─ links.dart             link parsing → Xray config
│  │  ├─ ssh_tunnel.dart        SSH + payload + TLS + local SOCKS5 server
│  │  ├─ backend.dart           Supabase calls
│  │  └─ storage.dart           phone ID, saved servers, settings
│  └─ screens/                  home, servers, plan, settings, admin
├─ android/                     Android project (package com.mrk.vpn)
├─ supabase/schema.sql          the whole backend (tables + functions)
└─ test/                        tests
```

## Setup, step by step

### 1. Create the backend (free)

1. Create a project at [supabase.com](https://supabase.com).
2. Open **SQL Editor → New query**, paste all of `supabase/schema.sql`, and click **Run**.
3. Go to **Project Settings → API** and copy the **Project URL** and the
   **anon / publishable key**. The public key is safe inside the app: the
   database only lets it call the functions in `schema.sql`, which check
   each phone's secret.

### 2. Build the APK

**With GitHub Actions (no computer setup needed):**

1. In the GitHub repository, open **Settings → Secrets and variables → Actions**
   and add these secrets: `SUPABASE_URL` and `SUPABASE_ANON_KEY`.
2. Add a signing key (do this once and keep the file safe forever):
   ```bash
   keytool -genkey -v -keystore mrk-release.jks -keyalg RSA -keysize 2048 -validity 10000 -alias mrk
   ```
   ```bash
   base64 -w0 mrk-release.jks
   ```
   Put the base64 text in a secret named `KEYSTORE_BASE64`. Then add
   `KEYSTORE_PASSWORD`, `KEY_ALIAS` (`mrk`) and `KEY_PASSWORD`.
   Without a signing key, every build is signed differently, so phones can't
   install updates over an older version.
3. Push a change in `mr-k-vpn/`, or open **Actions → Mr. K VPN APK → Run workflow**.
   Download `mr-k-vpn-apk` from the run's **Artifacts**:
   - `mr-k-vpn-arm64.apk` for almost all recent phones
   - `mr-k-vpn-armv7.apk` for old phones
   - `mr-k-vpn-universal.apk` if you're not sure

**On your own computer** (with Flutter and Android Studio installed):

```bash
cd mr-k-vpn
```
```bash
flutter build apk --release --split-per-abi --dart-define=SUPABASE_URL=https://xxxx.supabase.co --dart-define=SUPABASE_ANON_KEY=your_key
```

Without the two `--dart-define` values, the app still works as a plain VPN
client for the user's own links, without plans.

### 3. Make yourself the admin

1. Install the app on your phone and open it once.
2. Copy your ID from **Settings** (e.g. `MK-7KQ2-X9PM`).
3. In the Supabase SQL Editor, run:
   ```sql
   select add_admin('MK-7KQ2-X9PM');
   ```
4. Pull down on the home screen to refresh. **Settings → Open the admin space** appears.

### 4. Fill in the admin space

- **Resellers & settings:** your Orange Money and MTN MoMo numbers, payment
  name, WhatsApp number, Telegram, home screen message.
- **Offers:** e.g. "Mini, 5 GB, 7 days, 500 F".
- **Servers:** paste your server links (see below).
- **Codes:** create activation codes to sell.

### 5. Servers

The app is only the client: you need at least one VPN server (a VPS, about
$4–6 a month, from Hetzner, Contabo, DigitalOcean, Vultr…).

- **VLESS / VMess / Trojan (recommended):** install the free
  [3x-ui](https://github.com/MHSanaei/3x-ui) panel on the VPS, create an
  inbound (e.g. VLESS + WebSocket + TLS, or VLESS Reality), and copy its
  share link into **Admin → Servers**.
- **SSH:** any Linux server with SSH works. For payload / WebSocket mode, run a
  WebSocket-to-SSH proxy on the server (for example on port 80), then use the
  **Create an SSH configuration** form with "Use a WebSocket payload". For SSL
  mode, put stunnel (port 443 → 22) in front of SSH.

SSH link format, if you want to share one:

```
ssh://user:password@host:22?proxy=1.2.3.4:80&payload=BASE64URL&sni=example.com&tls=1#Name
```

## Testing

```bash
flutter test
```

`test/ssh_tunnel_test.dart` runs the SSH tunnel against a real SSH server
when you set `SSH_TEST_USER`, `SSH_TEST_PASS` and `SSH_TEST_PORT`. Optional:
`SSH_TEST_PAYLOAD_PORT`, `SSH_TEST_TLS_PORT` and `SSH_TEST_TLS_PAYLOAD_PORT`
for the payload and TLS gateways. Without them these tests are skipped.

## Good to know (current limits)

- **Data counting happens on the phone.** The app reports the data used and
  the backend cuts the plan when it runs out. A determined user with a
  modified app could under-report. For strict limits, create one user per
  client on the server (3x-ui can enforce GB and expiry per user).
- **SSH carries TCP only.** DNS goes over HTTPS, and other UDP (some games,
  calls) is blocked on SSH servers. VLESS / VMess / Trojan / Shadowsocks carry
  UDP normally.
- **Payments are checked by hand.** Automatic Mobile Money (for example with
  Fapshi or Campay) can be added later.
- Not done yet: push notifications, locked shareable config files,
  referral bonuses, a picker for "apps outside the VPN" (for now you type
  package names), and a Windows version.
- Only use servers and networks you are allowed to use, and follow your
  country's rules for selling VPN access.
