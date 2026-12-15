import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';
import 'package:path_provider/path_provider.dart';

import '../config.dart';
import 'backend.dart';

/// True if version [a] (e.g. "1.2.1") is newer than [b].
bool isNewerVersion(String a, String b) {
  List<int> parts(String v) =>
      v.trim().split(RegExp(r'[.+]')).map((e) => int.tryParse(e) ?? 0).toList();
  final pa = parts(a), pb = parts(b);
  for (var i = 0; i < 3; i++) {
    final x = i < pa.length ? pa[i] : 0;
    final y = i < pb.length ? pb[i] : 0;
    if (x != y) return x > y;
  }
  return false;
}

enum UpdateStep { idle, downloading, ready, failed }

/// In-app updates: finds the newest version, downloads the APK inside the
/// app and opens Android's installer.
class Updater extends ChangeNotifier {
  Updater._();
  static final instance = Updater._();
  static const _ch = MethodChannel('mrk/update');

  String current = '';
  String? latest; // newest version known, or null
  String url = AppConfig.defaultApkUrl;
  String notesEn = '', notesFr = '';
  UpdateStep step = UpdateStep.idle;
  double progress = 0; // 0..1 while downloading
  int downloaded = 0, total = 0;
  String? message; // i18n key to show (error or hint)
  String? _file;
  String? _fileVersion;
  DateTime? _checked;

  bool get available => latest != null && current.isNotEmpty && isNewerVersion(latest!, current);

  /// Looks for a new version: the version file on the download page, and
  /// the admin settings (latest_version / apk_url). The newest wins.
  Future<void> check({
    required String currentVersion,
    Map<String, dynamic> settings = const {},
    bool force = false,
  }) async {
    current = currentVersion;
    if (!force && _checked != null &&
        DateTime.now().difference(_checked!) < const Duration(minutes: 30)) {
      return;
    }
    _checked = DateTime.now();
    String? best;
    String bestUrl = AppConfig.defaultApkUrl;
    void offer(String? v, String? u) {
      if (v == null || v.trim().isEmpty) return;
      if (best == null || isNewerVersion(v, best!)) {
        best = v.trim();
        if (u != null && u.trim().startsWith('http')) bestUrl = u.trim();
      }
    }

    final json = await _fetchInfo();
    if (json != null) {
      offer('${json['version'] ?? ''}', json['url'] as String?);
      notesEn = '${json['notes_en'] ?? ''}';
      notesFr = '${json['notes_fr'] ?? ''}';
    }
    final apk = '${settings['apk_url'] ?? ''}';
    offer('${settings['latest_version'] ?? ''}', apk.isNotEmpty ? apk : null);
    latest = best;
    url = bestUrl;
    notifyListeners();
  }

  static Future<Map<String, dynamic>?> _fetchInfo() async {
    if (AppConfig.updateInfoUrl.isEmpty) return null;
    final client = Backend.httpClient();
    try {
      final req = await client
          .getUrl(Uri.parse('${AppConfig.updateInfoUrl}?t=${DateTime.now().millisecondsSinceEpoch ~/ 60000}'))
          .timeout(const Duration(seconds: 10));
      final res = await req.close().timeout(const Duration(seconds: 10));
      if (res.statusCode != 200) return null;
      final body = await res.transform(utf8.decoder).join().timeout(const Duration(seconds: 10));
      return jsonDecode(body) as Map<String, dynamic>;
    } catch (_) {
      return null;
    } finally {
      client.close(force: true);
    }
  }

  /// Downloads the new APK, then opens the installer.
  Future<void> download() async {
    if (step == UpdateStep.downloading) return;
    if (step == UpdateStep.ready && _fileVersion == latest && _file != null) {
      return install();
    }
    step = UpdateStep.downloading;
    progress = 0;
    downloaded = 0;
    total = 0;
    message = null;
    notifyListeners();
    final client = Backend.httpClient()..connectionTimeout = const Duration(seconds: 20);
    IOSink? sink;
    try {
      final dir = Directory('${(await getTemporaryDirectory()).path}/updates');
      if (await dir.exists()) await dir.delete(recursive: true);
      await dir.create(recursive: true);
      final file = File('${dir.path}/mr-k-vpn-${latest ?? 'new'}.apk');
      final req = await client.getUrl(Uri.parse(url));
      req.followRedirects = true;
      req.maxRedirects = 8;
      final res = await req.close();
      if (res.statusCode != 200) throw HttpException('HTTP ${res.statusCode}');
      total = res.contentLength;
      sink = file.openWrite();
      var lastShown = DateTime.now();
      await for (final chunk in res.timeout(const Duration(seconds: 40))) {
        sink.add(chunk);
        downloaded += chunk.length;
        if (total > 0) progress = downloaded / total;
        if (DateTime.now().difference(lastShown).inMilliseconds > 250) {
          lastShown = DateTime.now();
          notifyListeners();
        }
      }
      await sink.flush();
      await sink.close();
      sink = null;
      // An APK is a ZIP file: it starts with "PK".
      final head = await file.openRead(0, 2).expand((b) => b).toList();
      if (await file.length() < 1000000 || head.length < 2 || head[0] != 0x50 || head[1] != 0x4b) {
        throw const FormatException('not an apk');
      }
      _file = file.path;
      _fileVersion = latest;
      step = UpdateStep.ready;
      notifyListeners();
      await install();
    } catch (_) {
      await sink?.close();
      step = UpdateStep.failed;
      message = 'update_download_failed';
      notifyListeners();
    } finally {
      client.close(force: true);
    }
  }

  /// Opens Android's installer for the downloaded APK. The first time,
  /// Android asks to allow installs from this app.
  Future<void> install() async {
    final f = _file;
    if (f == null) return;
    try {
      final r = await _ch.invokeMethod<String>('install', {'path': f});
      message = r == 'need_permission' ? 'update_allow_install' : 'update_installing';
    } catch (_) {
      message = 'update_install_failed';
    }
    notifyListeners();
  }
}
