/// Build-time settings. Pass them when building, for example:
///   flutter build apk --dart-define=SUPABASE_URL=https://xxxx.supabase.co \
///                     --dart-define=SUPABASE_ANON_KEY=eyJ...
/// Without them the app still works as a plain VPN client with your own links.
class AppConfig {
  static const appName = 'Mr. K VPN';
  /// Backend settings. Built-in values (--dart-define) can be replaced at
  /// start-up by [remoteConfigUrl], so the owner can connect every installed
  /// app to a backend without reinstalling.
  static String supabaseUrl = const String.fromEnvironment('SUPABASE_URL');
  static String supabaseAnonKey = const String.fromEnvironment('SUPABASE_ANON_KEY');

  /// Public JSON file: {"supabase_url": "...", "supabase_anon_key": "..."}
  static const remoteConfigUrl = String.fromEnvironment('REMOTE_CONFIG_URL',
      defaultValue:
          'https://raw.githubusercontent.com/karine007/miku-md/claude/youthful-gates-p9zmco/mr-k-vpn/backend.json');

  static bool get hasBackend =>
      supabaseUrl.isNotEmpty && supabaseAnonKey.isNotEmpty;

  /// Owner's WhatsApp number with country code, digits only (e.g. 2376XXXXXXXX).
  /// Set at build time from owner.json (kept out of git):
  ///   flutter build apk --dart-define-from-file=owner.json
  static const ownerWhatsapp = String.fromEnvironment('OWNER_WHATSAPP');

  /// AdMob. Ad unit IDs can also be set from the admin panel; until then
  /// Google's test ads are shown. ADS_DEFAULT='0' hides ads unless the admin
  /// turns them on.
  static const adsDefault = String.fromEnvironment('ADS_DEFAULT', defaultValue: '1');
  static const admobBannerId = String.fromEnvironment('ADMOB_BANNER_ID');
  static const admobInterstitialId = String.fromEnvironment('ADMOB_INTERSTITIAL_ID');

  /// Local port of the SOCKS server that carries SSH tunnels.
  static const sshSocksPort = 10820;

  /// In-app updates: a small JSON file on the public download page,
  ///   {"version": "1.2.1", "url": "https://.../mr-k-vpn.apk", "notes_en": "...", "notes_fr": "..."}
  /// The admin settings latest_version / apk_url can also announce one.
  static const updateInfoUrl = String.fromEnvironment('UPDATE_INFO_URL',
      defaultValue: 'https://raw.githubusercontent.com/karine007/mr-k-vpn/main/version.json');
  static const defaultApkUrl = String.fromEnvironment('APK_URL',
      defaultValue: 'https://github.com/karine007/mr-k-vpn/raw/main/mr-k-vpn.apk');

  /// Local HTTP proxy the app's own backend calls use while connected.
  static const appHttpPort = 10806;

  /// Community links shown on the home page (admin settings win).
  static const ownerWhatsappChannel = String.fromEnvironment('OWNER_WA_CHANNEL');
  static const ownerTelegram = String.fromEnvironment('OWNER_TELEGRAM');

  /// Ports offered to devices on this phone's hotspot.
  static const hotspotHttpPort = 8080;
  static const hotspotSocksPort = 1080;
}
