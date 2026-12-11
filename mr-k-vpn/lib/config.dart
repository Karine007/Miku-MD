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

  /// Local port of the SOCKS server that carries SSH tunnels.
  static const sshSocksPort = 10820;

  /// Ports offered to devices on this phone's hotspot.
  static const hotspotHttpPort = 8080;
  static const hotspotSocksPort = 1080;
}
