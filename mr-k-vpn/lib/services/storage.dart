import 'dart:convert';
import 'dart:math';

import 'package:shared_preferences/shared_preferences.dart';

import 'links.dart';
import 'mkr.dart';

/// Everything the app keeps on the phone.
class Storage {
  Storage._(this._p);
  final SharedPreferences _p;

  static Future<Storage> open() async =>
      Storage._(await SharedPreferences.getInstance());

  // ------------------------------------------------------------ identity

  /// The phone's public ID (e.g. MK-7KQ2-X9PM), shown to the user and used
  /// by sellers and the admin. Created once.
  String get deviceId {
    var id = _p.getString('device_id');
    if (id == null) {
      id = 'MK-${_rand(4)}-${_rand(4)}';
      _p.setString('device_id', id);
    }
    return id;
  }

  /// Private secret that proves this phone owns its ID. Never shown.
  String get deviceSecret {
    var s = _p.getString('device_secret');
    if (s == null) {
      final r = Random.secure();
      s = base64Url.encode(List.generate(32, (_) => r.nextInt(256)));
      _p.setString('device_secret', s);
    }
    return s;
  }

  static String _rand(int n) {
    const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    final r = Random.secure();
    return List.generate(n, (_) => chars[r.nextInt(chars.length)]).join();
  }

  // ------------------------------------------------------------ servers

  List<VpnServer> get myServers {
    final raw = _p.getString('my_servers');
    if (raw == null) return [];
    return (jsonDecode(raw) as List)
        .map((e) => VpnServer.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<void> saveMyServers(List<VpnServer> list) => _p.setString(
      'my_servers', jsonEncode(list.map((e) => e.toJson()).toList()));

  /// Last list of plan servers, so the app can reconnect offline.
  List<VpnServer> get cachedPlanServers {
    final raw = _p.getString('plan_servers');
    if (raw == null) return [];
    return (jsonDecode(raw) as List)
        .map((e) => VpnServer.fromJson(e as Map<String, dynamic>, fromPlan: true))
        .toList();
  }

  Future<void> savePlanServers(List<VpnServer> list) => _p.setString(
      'plan_servers', jsonEncode(list.map((e) => e.toJson()).toList()));

  String? get selectedServerId => _p.getString('selected_server');
  set selectedServerId(String? v) => v == null
      ? _p.remove('selected_server')
      : _p.setString('selected_server', v);

  // ------------------------------------------------------------ settings

  /// 'normal' or 'sni' (MTN tab: custom SNI mode).
  String get connectionMode => _p.getString('connection_mode') ?? 'normal';
  set connectionMode(String v) => _p.setString('connection_mode', v);

  String get customPayload => _p.getString('custom_payload') ?? '';
  set customPayload(String v) => _p.setString('custom_payload', v);

  /// Payload mode: wrap the connection in SSL/TLS before sending the payload.
  bool get customPayloadTls => _p.getBool('custom_payload_tls') ?? false;
  set customPayloadTls(bool v) => _p.setBool('custom_payload_tls', v);

  /// Payload + SSL: the TLS server name (SNI); empty = the server's host.
  String get customPayloadSni => _p.getString('custom_payload_sni') ?? '';
  set customPayloadSni(String v) => _p.setString('custom_payload_sni', v);

  /// Server port for payload mode (MTN tab); 0 = the server's own port.
  int get customPayloadPort => _p.getInt('custom_payload_port') ?? 443;
  set customPayloadPort(int v) => _p.setInt('custom_payload_port', v);

  String get customProxy => _p.getString('custom_proxy') ?? '';
  set customProxy(String v) => _p.setString('custom_proxy', v);

  /// Last section used in the MTN tab: 'ready', 'sni' or 'payload'.
  String get mtnSection => _p.getString('mtn_section') ?? 'ready';
  set mtnSection(String v) => _p.setString('mtn_section', v);

  String get customSni => _p.getString('custom_sni') ?? '';
  set customSni(String v) => _p.setString('custom_sni', v);

  bool get autoFailover => _p.getBool('auto_failover') ?? true;
  set autoFailover(bool v) => _p.setBool('auto_failover', v);

  bool get hotspotSharing => _p.getBool('hotspot') ?? false;
  set hotspotSharing(bool v) => _p.setBool('hotspot', v);

  bool get autoReconnect => _p.getBool('auto_reconnect') ?? true;
  set autoReconnect(bool v) => _p.setBool('auto_reconnect', v);

  /// '' = follow the phone, otherwise 'fr' or 'en'.
  /// Google's test ads on this phone only (to check the ad setup).
  bool get adsTestMode => _p.getBool('ads_test_mode') ?? false;
  set adsTestMode(bool v) => _p.setBool('ads_test_mode', v);

  String get language => _p.getString('language') ?? '';
  set language(String v) => _p.setString('language', v);

  /// Apps (package names) that skip the VPN.
  List<String> get bypassApps => _p.getStringList('bypass_apps') ?? [];
  set bypassApps(List<String> v) => _p.setStringList('bypass_apps', v);

  /// Cached status from the backend (plan, offers, settings...).
  Map<String, dynamic>? get cachedStatus {
    final raw = _p.getString('status');
    return raw == null ? null : jsonDecode(raw) as Map<String, dynamic>;
  }

  set cachedStatus(Map<String, dynamic>? v) => v == null
      ? _p.remove('status')
      : _p.setString('status', jsonEncode(v));

  /// Bytes used but not yet reported to the backend.
  int get unreportedBytes => _p.getInt('unreported') ?? 0;
  set unreportedBytes(int v) => _p.setInt('unreported', v);

  // ------------------------------------------------------------ config files

  /// Config files (.mkr) imported on this phone.
  List<ImportedConfig> get configs {
    final raw = _p.getString('configs');
    if (raw == null) return [];
    return (jsonDecode(raw) as List)
        .map((e) => ImportedConfig.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<void> saveConfigs(List<ImportedConfig> list) => _p.setString(
      'configs', jsonEncode(list.map((e) => e.toJson()).toList()));

  /// Bytes used on each config file, not yet reported (id -> bytes).
  Map<String, int> get configUnreported {
    final raw = _p.getString('config_unreported');
    if (raw == null) return {};
    return (jsonDecode(raw) as Map).map((k, v) => MapEntry('$k', (v as num).toInt()));
  }

  set configUnreported(Map<String, int> v) =>
      _p.setString('config_unreported', jsonEncode(v));

  /// Files this phone made (id -> file text), to share them again.
  Map<String, String> get madeFiles {
    final raw = _p.getString('made_files');
    if (raw == null) return {};
    return (jsonDecode(raw) as Map).map((k, v) => MapEntry('$k', '$v'));
  }

  set madeFiles(Map<String, String> v) => _p.setString('made_files', jsonEncode(v));
}
