import 'dart:convert';
import 'dart:typed_data';

import 'package:crypto/crypto.dart';

/// A Mr. K config file (.mkr): a server with a data limit and a number of
/// days, made in the app and sent to someone else, who imports it.
///
/// File content (text):
///   MRKVPN1
///   (base64url JSON)
///
/// The JSON holds the config id and its secret token (checked by the
/// backend, which binds the file to the first phone that imports it), the
/// name, GB and days, and - for the creator's own servers only - the
/// server settings, scrambled so they cannot be read or edited by hand.
/// Plan-server files carry no settings: the phone gets them from the backend.
class MkrFile {
  MkrFile({
    required this.id,
    required this.token,
    required this.name,
    required this.gb,
    required this.days,
    this.link,
  });

  final String id;
  final String token;
  final String name;
  final double gb; // 0 = unlimited
  final int days;
  final String? link; // null = get it from the backend

  static const header = 'MRKVPN1';
  static const extension = 'mkr';

  static bool looksLike(String text) => text.trimLeft().startsWith(header);

  String encode() {
    final j = <String, dynamic>{
      'v': 1,
      'id': id,
      't': token,
      'n': name,
      'gb': gb,
      'd': days,
      if (link != null && link!.isNotEmpty) 's': base64Url.encode(_scramble(utf8.encode(link!), token)),
    };
    return '$header\n${base64Url.encode(utf8.encode(jsonEncode(j)))}\n';
  }

  static MkrFile decode(String text) {
    final lines = text.trim().split(RegExp(r'\s+'));
    if (lines.length < 2 || lines.first != header) {
      throw const FormatException('mkr_damaged');
    }
    try {
      final j = jsonDecode(utf8.decode(base64Url.decode(base64Url.normalize(lines[1]))))
          as Map<String, dynamic>;
      final token = '${j['t']}';
      final s = j['s'];
      return MkrFile(
        id: '${j['id']}',
        token: token,
        name: '${j['n'] ?? ''}',
        gb: (j['gb'] as num?)?.toDouble() ?? 0,
        days: (j['d'] as num?)?.toInt() ?? 0,
        link: s is String && s.isNotEmpty
            ? utf8.decode(_scramble(base64Url.decode(base64Url.normalize(s)), token))
            : null,
      );
    } catch (_) {
      throw const FormatException('mkr_damaged');
    }
  }

  /// File name for sharing, e.g. "Client_10GB.mkr".
  String get fileName {
    final safe = name.replaceAll(RegExp(r'[^A-Za-z0-9_-]+'), '_');
    return '${safe.isEmpty ? 'config' : safe}.$extension';
  }

  // XOR with a SHA-256 key stream (symmetric).
  static Uint8List _scramble(List<int> data, String token) {
    final out = Uint8List(data.length);
    var block = <int>[];
    for (var i = 0; i < data.length; i++) {
      if (i % 32 == 0) {
        block = sha256.convert(utf8.encode('mrk-file:$token:${i ~/ 32}')).bytes;
      }
      out[i] = data[i] ^ block[i % 32];
    }
    return out;
  }
}

/// A config file imported on this phone.
class ImportedConfig {
  ImportedConfig({
    required this.id,
    required this.token,
    required this.name,
    required this.link,
    required this.dataLimit,
    required this.dataUsed,
    required this.days,
    this.expiresAt,
    this.activated = false,
    this.dead,
  });

  final String id;
  final String token;
  String name;
  String link;
  int dataLimit; // bytes, 0 = unlimited
  int dataUsed; // as last known by the backend
  int days;
  DateTime? expiresAt; // null until known
  bool activated; // the backend accepted this phone
  String? dead; // error code when the backend refused it

  Map<String, dynamic> toJson() => {
        'id': id,
        't': token,
        'name': name,
        'link': link,
        'limit': dataLimit,
        'used': dataUsed,
        'days': days,
        'expires': expiresAt?.toIso8601String(),
        'activated': activated,
        'dead': dead,
      };

  factory ImportedConfig.fromJson(Map<String, dynamic> j) => ImportedConfig(
        id: '${j['id']}',
        token: '${j['t']}',
        name: '${j['name'] ?? ''}',
        link: '${j['link'] ?? ''}',
        dataLimit: (j['limit'] as num?)?.toInt() ?? 0,
        dataUsed: (j['used'] as num?)?.toInt() ?? 0,
        days: (j['days'] as num?)?.toInt() ?? 0,
        expiresAt: DateTime.tryParse('${j['expires']}'),
        activated: j['activated'] == true,
        dead: j['dead'] as String?,
      );

  /// Applies the backend's answer (import_config / report_config_usage).
  void apply(Map<String, dynamic> r) {
    activated = true;
    name = '${r['name'] ?? name}';
    if (r['link'] is String && (r['link'] as String).isNotEmpty) link = r['link'] as String;
    dataLimit = (r['data_limit'] as num?)?.toInt() ?? dataLimit;
    dataUsed = (r['data_used'] as num?)?.toInt() ?? dataUsed;
    days = (r['days'] as num?)?.toInt() ?? days;
    expiresAt = DateTime.tryParse('${r['expires_at']}') ?? expiresAt;
    dead = r['revoked'] == true ? 'config_revoked' : null;
  }

  String get serverId => 'cfg-$id';

  /// Why this config cannot be used now (error code), or null.
  String? endReason(int unreported) {
    if (dead != null) return dead;
    if (link.isEmpty) return 'config_needs_internet';
    if (expiresAt != null && expiresAt!.isBefore(DateTime.now())) return 'config_expired';
    if (dataLimit > 0 && dataUsed + unreported >= dataLimit) return 'config_data_used_up';
    return null;
  }
}
