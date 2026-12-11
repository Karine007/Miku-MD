/// Build-time settings. Pass them when building, for example:
///   flutter build apk --dart-define=SUPABASE_URL=https://xxxx.supabase.co \
///                     --dart-define=SUPABASE_ANON_KEY=eyJ...
/// Without them the app still works as a plain VPN client with your own links.
class AppConfig {
  static const appName = 'Mr. K VPN';
  static const supabaseUrl = String.fromEnvironment('SUPABASE_URL');
  static const supabaseAnonKey = String.fromEnvironment('SUPABASE_ANON_KEY');

  static bool get hasBackend =>
      supabaseUrl.isNotEmpty && supabaseAnonKey.isNotEmpty;

  /// Local port of the SOCKS server that carries SSH tunnels.
  static const sshSocksPort = 10820;

  /// Ports offered to devices on this phone's hotspot.
  static const hotspotHttpPort = 8080;
  static const hotspotSocksPort = 1080;
}
