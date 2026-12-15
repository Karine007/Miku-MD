import 'dart:io';

import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'package:share_plus/share_plus.dart';

import 'mkr.dart';

/// Config files (.mkr) going in and out of the app.
class AppFiles {
  static const _ch = MethodChannel('mrk/files');

  /// [onFile] gets the text of every file opened with the app.
  static void listen(void Function(String text) onFile) {
    _ch.setMethodCallHandler((call) async {
      if (call.method == 'opened') onFile('${call.arguments ?? ''}');
    });
  }

  /// The file the app was started with, if any.
  static Future<String?> takePending() async {
    try {
      return await _ch.invokeMethod<String>('takePending');
    } catch (_) {
      return null;
    }
  }

  /// Opens the share sheet (WhatsApp, Telegram...) with the file.
  static Future<void> share(MkrFile f, String text) async {
    final dir = await getTemporaryDirectory();
    final file = File('${dir.path}/${f.fileName}');
    await file.writeAsString(f.encode());
    await SharePlus.instance.share(ShareParams(
      text: text,
      files: [XFile(file.path, mimeType: 'application/octet-stream', name: f.fileName)],
    ));
  }

  /// Saves the file in the phone's Downloads folder. Returns where.
  static Future<String> save(MkrFile f) async {
    final where = await _ch.invokeMethod<String>('saveDownload', {
      'name': f.fileName,
      'bytes': Uint8List.fromList(f.encode().codeUnits),
    });
    return where ?? f.fileName;
  }
}
