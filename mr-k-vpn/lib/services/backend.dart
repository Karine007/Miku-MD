import 'dart:convert';
import 'dart:io';

import 'package:http/io_client.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../config.dart';
import 'storage.dart';

/// Talks to the Mr. K Supabase backend (see supabase/schema.sql).
/// Every call sends the phone's ID and secret; the database checks them.
class Backend {
  Backend(this._storage);
  final Storage _storage;

  /// Picks the backend: the last saved remote settings, refreshed from
  /// [AppConfig.remoteConfigUrl] when online, else the built-in values.
  static Future<void> init() async {
    final prefs = await SharedPreferences.getInstance();
    final saved = prefs.getString('backend_config');
    if (saved != null) _apply(saved);
    final fresh = await _fetchRemote()
        .timeout(const Duration(seconds: 4), onTimeout: () => null);
    if (fresh != null && _apply(fresh)) {
      await prefs.setString('backend_config', fresh);
    }
    if (!AppConfig.hasBackend) return;
    await Supabase.initialize(
      url: AppConfig.supabaseUrl,
      publishableKey: AppConfig.supabaseAnonKey,
      httpClient: IOClient(httpClient()),
    );
  }

  /// An HTTP client for the app's own requests: through the VPN while it
  /// is on (the app itself is left out of the VPN), direct otherwise.
  static HttpClient httpClient() => HttpClient()
    ..connectionTimeout = const Duration(seconds: 10)
    ..findProxy = (_) => throughVpn
        ? 'PROXY 127.0.0.1:${AppConfig.appHttpPort}; DIRECT'
        : 'DIRECT';

  /// True while the VPN is connected: backend calls then go through the
  /// server (the app is left out of the VPN, and the phone may have no
  /// internet without it). Falls back to direct if the proxy is down.
  static bool throughVpn = false;

  static bool _apply(String json) {
    try {
      final m = jsonDecode(json) as Map<String, dynamic>;
      final url = '${m['supabase_url'] ?? ''}'.trim();
      final key = '${m['supabase_anon_key'] ?? ''}'.trim();
      if (!url.startsWith('https://') || key.isEmpty) return false;
      AppConfig.supabaseUrl = url;
      AppConfig.supabaseAnonKey = key;
      return true;
    } catch (_) {
      return false;
    }
  }

  static Future<String?> _fetchRemote() async {
    if (AppConfig.remoteConfigUrl.isEmpty) return null;
    final client = HttpClient()..connectionTimeout = const Duration(seconds: 5);
    try {
      final req = await client.getUrl(Uri.parse(AppConfig.remoteConfigUrl));
      final res = await req.close().timeout(const Duration(seconds: 6));
      if (res.statusCode != 200) return null;
      return await res.transform(utf8.decoder).join().timeout(const Duration(seconds: 6));
    } catch (_) {
      return null;
    } finally {
      client.close(force: true);
    }
  }

  bool get enabled => AppConfig.hasBackend;

  SupabaseClient get _db => Supabase.instance.client;

  Map<String, dynamic> get _auth => {
        'p_device': _storage.deviceId,
        'p_secret': _storage.deviceSecret,
      };

  Future<dynamic> _call(String fn, [Map<String, dynamic> args = const {}]) async {
    if (!enabled) throw const BackendException('no_backend');
    try {
      return await _db.rpc(fn, params: {..._auth, ...args});
    } on PostgrestException catch (e) {
      // Our SQL functions raise short codes like 'code_not_found'.
      if (RegExp(r'^[a-z_]+$').hasMatch(e.message)) throw BackendException(e.message);
      // PGRST202: the function (or this version of it) is missing, so the
      // database file has not been run in Supabase since the app was updated.
      if (e.code == 'PGRST202' || e.code == '42883') throw const BackendException('db_outdated');
      throw BackendException('server_error',
          '${e.code ?? ''} ${e.message}'.trim().replaceAll(RegExp(r'\s+'), ' '));
    } catch (_) {
      throw const BackendException('network_error');
    }
  }

  Future<void> register(String version) =>
      _call('register_device', {'p_version': version});

  Future<Map<String, dynamic>> status() async =>
      Map<String, dynamic>.from(await _call('get_status') as Map);

  Future<Map<String, dynamic>> activateCode(String code) async =>
      Map<String, dynamic>.from(
          await _call('activate_code', {'p_code': code}) as Map);

  Future<Map<String, dynamic>> joinSeller(String invite) async =>
      Map<String, dynamic>.from(
          await _call('join_seller', {'p_invite': invite}) as Map);

  Future<Map<String, dynamic>> paymentRequest({
    required String offerId,
    required String method,
    required String phone,
    required String txnId,
    required String imageBase64,
  }) async =>
      Map<String, dynamic>.from(await _call('create_payment_request', {
        'p_offer': offerId,
        'p_method': method,
        'p_phone': phone,
        'p_txn': txnId,
        'p_image': imageBase64,
      }) as Map);

  Future<Map<String, dynamic>> reportUsage(int bytes) async =>
      Map<String, dynamic>.from(
          await _call('report_usage', {'p_bytes': bytes}) as Map);

  Future<void> resellerActivate({
    required String client,
    required String name,
    required double gb,
    required int days,
  }) =>
      _call('reseller_activate', {
        'p_client': client,
        'p_name': name,
        'p_gb': gb,
        'p_days': days,
      });

  /// Tells the admin panel this phone is connected (server name), or that
  /// it stopped (empty name).
  Future<void> reportConnection(String server) =>
      _call('report_connection', {'p_server': server});

  /// Sends a "Share and win" screenshot (JPEG, base64) for review.
  Future<Map<String, dynamic>> shareRequest(String imageBase64) async =>
      Map<String, dynamic>.from(
          await _call('create_share_request', {'p_image': imageBase64}) as Map);

  // ------------------------------------------------------------ resellers

  /// Logs in a reseller account on this phone. Returns the new status.
  Future<Map<String, dynamic>> resellerLogin(String username, String password) async {
    final r = Map<String, dynamic>.from(await _call('reseller_login',
        {'p_username': username, 'p_password': password}) as Map);
    if (r['error'] is String) throw BackendException(r['error'] as String);
    return r;
  }

  Future<Map<String, dynamic>> resellerLogout() async =>
      Map<String, dynamic>.from(await _call('reseller_logout') as Map);

  // ------------------------------------------------------------ config files

  List<Map<String, dynamic>> _maps(Object? v) =>
      ((v as List?) ?? []).map((e) => Map<String, dynamic>.from(e as Map)).toList();

  /// Plan servers an admin or reseller can put in a file (no links).
  Future<List<Map<String, dynamic>>> configServers() async =>
      _maps(await _call('config_servers'));

  /// Creates a config file: [serverId] (plan server) or [link] (own server).
  Future<Map<String, dynamic>> createConfig({
    required String name,
    String? serverId,
    String? link,
    required double gb,
    required int days,
  }) async =>
      Map<String, dynamic>.from(await _call('create_config', {
        'p_name': name,
        'p_server_id': serverId,
        'p_link': link,
        'p_gb': gb,
        'p_days': days,
      }) as Map);

  Future<Map<String, dynamic>> importConfig(String id, String token) async =>
      Map<String, dynamic>.from(
          await _call('import_config', {'p_id': id, 'p_token': token}) as Map);

  Future<Map<String, dynamic>> reportConfigUsage(String id, int bytes) async =>
      Map<String, dynamic>.from(await _call(
          'report_config_usage', {'p_id': id, 'p_bytes': bytes}) as Map);

  Future<List<Map<String, dynamic>>> myConfigs() async => _maps(await _call('my_configs'));

  Future<List<Map<String, dynamic>>> adminConfigs(String search) async =>
      _maps(await _call('admin_configs', {'p_search': search}));

  Future<void> revokeConfig(String id) => _call('revoke_config', {'p_id': id});

  // ------------------------------------------------------------ admin

  Future<Map<String, dynamic>> saveResellerLogin({
    String? id,
    required String name,
    required String username,
    required String password,
    required double addStockGb,
    required bool enabled,
  }) async =>
      Map<String, dynamic>.from(await _call('admin_save_reseller_login', {
        'p_id': id,
        'p_name': name,
        'p_username': username,
        'p_password': password,
        'p_add_stock_gb': addStockGb,
        'p_enabled': enabled,
      }) as Map);

  Future<String?> adminPaymentImage(String id) async =>
      (await _call('admin_payment_image', {'p_id': id})) as String?;

  /// Enters the code (phone ID) of the person who invited this phone.
  Future<Map<String, dynamic>> useReferral(String code) async =>
      Map<String, dynamic>.from(await _call('use_referral', {'p_code': code}) as Map);

  Future<String?> adminShareImage(String id) async =>
      (await _call('admin_share_image', {'p_id': id})) as String?;

  Future<void> decideShare(String id, bool approve) =>
      _call('admin_decide_share', {'p_id': id, 'p_approve': approve});

  Future<Map<String, dynamic>> claimAdmin() async =>
      Map<String, dynamic>.from(await _call('claim_admin') as Map);

  Future<Map<String, dynamic>> adminOverview() async =>
      Map<String, dynamic>.from(await _call('admin_overview') as Map);

  /// Users list (up to 200): plan, data used, total data, last seen.
  /// [sort] is 'recent', 'usage' or 'connected'.
  Future<List<Map<String, dynamic>>> adminUsers(String search, String sort) async =>
      ((await _call('admin_users', {'p_search': search, 'p_sort': sort}) as List?) ?? [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();

  Future<void> decidePayment(String id, bool approve) =>
      _call('admin_decide_payment', {'p_id': id, 'p_approve': approve});

  Future<List<String>> createCodes({
    required String name,
    required double gb,
    required int days,
    required int count,
  }) async =>
      ((await _call('admin_create_codes', {
        'p_name': name,
        'p_gb': gb,
        'p_days': days,
        'p_count': count,
      })) as List)
          .cast<String>();

  Future<void> grantPlan({
    required String client,
    required String name,
    required double gb,
    required int days,
  }) =>
      _call('admin_grant_plan', {
        'p_client': client,
        'p_name': name,
        'p_gb': gb,
        'p_days': days,
      });

  Future<void> savePreset({
    String? id,
    required String name,
    required String serverId,
    required String mode,
    String sni = '',
    String payload = '',
    String proxy = '',
    int port = 0,
    bool tls = false,
    required bool free,
    required bool enabled,
    int sort = 0,
  }) =>
      _call('admin_save_preset', {
        'p_id': id,
        'p_name': name,
        'p_server': serverId,
        'p_mode': mode,
        'p_sni': sni,
        'p_payload': payload,
        'p_proxy': proxy,
        'p_port': port,
        'p_tls': tls,
        'p_free': free,
        'p_enabled': enabled,
        'p_sort': sort,
      });

  Future<void> deletePreset(String id) => _call('admin_delete_preset', {'p_id': id});

  Future<void> saveServer({
    String? id,
    required String name,
    required String link,
    String country = '',
    bool enabled = true,
    int sort = 0,
  }) =>
      _call('admin_save_server', {
        'p_id': id,
        'p_name': name,
        'p_link': link,
        'p_country': country,
        'p_enabled': enabled,
        'p_sort': sort,
      });

  Future<void> deleteServer(String id) =>
      _call('admin_delete_server', {'p_id': id});

  Future<void> saveOffer({
    String? id,
    required String name,
    required double gb,
    required int days,
    required int price,
    bool enabled = true,
  }) =>
      _call('admin_save_offer', {
        'p_id': id,
        'p_name': name,
        'p_gb': gb,
        'p_days': days,
        'p_price': price,
        'p_enabled': enabled,
      });

  Future<void> setSetting(String key, String value) =>
      _call('admin_set_setting', {'p_key': key, 'p_value': value});

  Future<void> saveReseller({
    required String deviceId,
    String name = '',
    double addStockGb = 0,
    bool enabled = true,
  }) =>
      _call('admin_save_reseller', {
        'p_reseller': deviceId,
        'p_name': name,
        'p_add_stock_gb': addStockGb,
        'p_enabled': enabled,
      });
}

class BackendException implements Exception {
  const BackendException(this.code, [this.detail]);
  final String code; // i18n key
  final String? detail; // raw server message, shown after "Server error"
  @override
  String toString() => code;
}
