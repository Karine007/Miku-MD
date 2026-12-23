import 'dart:convert';
import 'dart:math';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:image/image.dart' as img;
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../widgets/common.dart';

/// "Share and win": post the app on your WhatsApp status, send a screenshot,
/// and get bonus data once the admin approves it.
class ShareWin {
  static bool enabled(AppState app) =>
      app.backend.enabled && '${app.settings['share_enabled'] ?? '1'}' == '1';

  static String rewardGb(AppState app) {
    final v = '${app.settings['share_reward_gb'] ?? '1'}'.trim();
    return v.isEmpty ? '1' : v;
  }

  static Map<String, dynamic>? last(AppState app) {
    final s = app.remote?['share'];
    return s is Map ? Map<String, dynamic>.from(s) : null;
  }

  /// When the next share can be sent, or null if it can be sent now.
  static DateTime? nextAllowed(AppState app) {
    final s = last(app);
    if (s == null || s['status'] != 'approved') return null;
    final decided = DateTime.tryParse('${s['decided_at']}');
    final hours = int.tryParse('${app.settings['share_cooldown_hours'] ?? '24'}') ?? 24;
    if (decided == null) return null;
    final next = decided.toLocal().add(Duration(hours: hours));
    return next.isAfter(DateTime.now()) ? next : null;
  }
}

/// Card on the Plan tab.
class ShareWinCard extends StatelessWidget {
  const ShareWinCard({super.key, required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) {
    final s = ShareWin.last(app);
    final status = s?['status'];
    final sub = status == 'pending'
        ? t('share_status_pending')
        : t('share_card_desc', [ShareWin.rewardGb(app)]);
    return InkWell(
      borderRadius: BorderRadius.circular(14),
      onTap: () => Navigator.push(
          context, MaterialPageRoute(builder: (_) => ShareWinScreen(app: app))),
      child: CardBox(
        color: Brand.gold.withValues(alpha: 0.12),
        child: Row(children: [
          const Icon(Icons.card_giftcard, color: Brand.gold, size: 32),
          const SizedBox(width: 12),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t('share_card_title', [ShareWin.rewardGb(app)]),
                  style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              const SizedBox(height: 2),
              Text(sub, style: const TextStyle(color: Brand.muted, fontSize: 13)),
            ]),
          ),
          const Icon(Icons.chevron_right),
        ]),
      ),
    );
  }
}

class ShareWinScreen extends StatefulWidget {
  const ShareWinScreen({super.key, required this.app});
  final AppState app;

  @override
  State<ShareWinScreen> createState() => _ShareWinScreenState();
}

class _ShareWinScreenState extends State<ShareWinScreen> {
  Uint8List? _shot; // compressed JPEG to send
  bool _busy = false;

  AppState get app => widget.app;

  /// The text that goes with the flyer: download link and community links
  /// (WhatsApp shows them as tappable links under the picture).
  String _message() {
    // Each link on its own line, after its label, so WhatsApp / Facebook /
    // SMS make it tappable.
    return [
      t('share_message_1'),
      for (final (k, url) in app.shareLinks) ...['', t(k), url],
    ].join('\n');
  }

  /// The message as it will be shared, with links that open when tapped.
  Widget _messagePreview() {
    Widget link(String label, String url, IconData icon) => InkWell(
          onTap: () => openUrl(context, url),
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Icon(icon, size: 18, color: Brand.gold),
              const SizedBox(width: 8),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(label, style: const TextStyle(fontSize: 13)),
                  Text(url,
                      style: const TextStyle(
                          color: Color(0xFF5AB0FF),
                          decoration: TextDecoration.underline,
                          fontSize: 13)),
                ]),
              ),
            ]),
          ),
        );
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Brand.surface2,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(t('share_message_1'), style: const TextStyle(fontSize: 13)),
        const SizedBox(height: 4),
        for (final (k, url) in app.shareLinks)
          link(t(k), url, switch (k) {
            'share_message_channel' => Icons.campaign,
            'share_message_group' => Icons.groups,
            'share_message_facebook' => Icons.facebook,
            'share_message_telegram' => Icons.send,
            _ => Icons.download,
          }),
      ]),
    );
  }

  /// Text only (no picture): some apps, Facebook especially, drop the
  /// text when a picture is attached, so this keeps the links.
  Future<void> _shareText() async {
    try {
      await SharePlus.instance.share(ShareParams(text: _message()));
    } catch (_) {
      if (mounted) toast(context, t('share_failed'), error: true);
    }
  }

  Future<void> _share() async {
    try {
      final data = await rootBundle.load('assets/share-poster.jpg');
      await SharePlus.instance.share(ShareParams(
        text: _message(),
        files: [
          XFile.fromData(data.buffer.asUint8List(),
              mimeType: 'image/jpeg', name: 'mr-k-vpn.jpg'),
        ],
      ));
    } catch (_) {
      if (mounted) toast(context, t('share_failed'), error: true);
    }
  }

  Future<void> _pick() async {
    final files = await FilePicker.pickFiles(type: FileType.image);
    if (files.isEmpty || !mounted) return;
    setState(() => _busy = true);
    try {
      final raw = await files.first.xFile.readAsBytes();
      final jpg = await compute(compressScreenshot, raw);
      if (!mounted) return;
      setState(() => _shot = jpg);
    } catch (_) {
      if (mounted) toast(context, t('share_bad_image'), error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _send() async {
    final shot = _shot;
    if (shot == null) return;
    setState(() => _busy = true);
    try {
      await app.applyResult(app.backend.shareRequest(base64Encode(shot)));
      if (!mounted) return;
      setState(() => _shot = null);
      toast(context, t('share_sent'));
    } catch (e) {
      if (mounted) toastError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: app,
        builder: (context, _) {
          final last = ShareWin.last(app);
          final status = last?['status'];
          final next = ShareWin.nextAllowed(app);
          final canSend = status != 'pending' && next == null;
          final gb = ShareWin.rewardGb(app);
          return Scaffold(
            appBar: AppBar(title: Text(t('share_card_title', [gb]))),
            body: ListView(padding: const EdgeInsets.all(16), children: [
              if (_busy) const LinearProgressIndicator(minHeight: 2),
              Text(t('share_intro', [gb]), style: const TextStyle(fontSize: 15)),
              const SizedBox(height: 12),
              if (status != null) _statusCard(last!, next),
              SectionTitle(t('share_step1')),
              CardBox(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(t('share_step1_desc'), style: const TextStyle(color: Brand.muted)),
                  const SizedBox(height: 12),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(12),
                    child: Image.asset('assets/share-poster.jpg', height: 220),
                  ),
                  const SizedBox(height: 12),
                  Text(t('share_message_title'),
                      style: const TextStyle(color: Brand.muted, fontSize: 12)),
                  const SizedBox(height: 6),
                  _messagePreview(),
                  const SizedBox(height: 12),
                  FilledButton.icon(
                    icon: const Icon(Icons.share),
                    label: Text(t('share_now')),
                    onPressed: _share,
                  ),
                  OutlinedButton.icon(
                    icon: const Icon(Icons.link),
                    label: Text(t('share_links_only')),
                    onPressed: _shareText,
                  ),
                  TextButton.icon(
                    icon: const Icon(Icons.copy, size: 18),
                    label: Text(t('copy_message')),
                    onPressed: () => copyText(context, _message()),
                  ),
                ]),
              ),
              SectionTitle(t('share_step2')),
              CardBox(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(t('share_step2_desc'), style: const TextStyle(color: Brand.muted)),
                  const SizedBox(height: 12),
                  if (_shot != null) ...[
                    ClipRRect(
                      borderRadius: BorderRadius.circular(12),
                      child: Image.memory(_shot!, height: 260),
                    ),
                    const SizedBox(height: 12),
                  ],
                  OutlinedButton.icon(
                    icon: const Icon(Icons.image_outlined),
                    label: Text(_shot == null ? t('share_pick') : t('share_pick_other')),
                    onPressed: _busy || !canSend ? null : _pick,
                  ),
                  const SizedBox(height: 8),
                  FilledButton.icon(
                    icon: const Icon(Icons.send),
                    label: Text(t('share_send')),
                    onPressed: _busy || _shot == null || !canSend ? null : _send,
                  ),
                ]),
              ),
              const SizedBox(height: 12),
              Text(t('share_rules', [gb]),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
            ]),
          );
        },
      );

  Widget _statusCard(Map<String, dynamic> last, DateTime? next) {
    final status = last['status'];
    final (IconData icon, Color color, String text) = switch (status) {
      'pending' => (Icons.hourglass_top, Brand.gold, t('share_status_pending')),
      'approved' => (
          Icons.check_circle,
          Brand.green,
          t('share_status_approved', ['${last['reward_gb'] ?? ShareWin.rewardGb(app)}'])
        ),
      _ => (Icons.cancel, Brand.red, t('share_status_rejected')),
    };
    return CardBox(
      color: color.withValues(alpha: 0.12),
      child: Row(children: [
        Icon(icon, color: color),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(text, style: TextStyle(color: color, fontWeight: FontWeight.w600)),
            if (next != null)
              Text(t('share_next', [formatDateTime(next)]),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
          ]),
        ),
      ]),
    );
  }
}

/// Lets the user pick a screenshot and shrinks it to a small JPEG.
/// Returns null if nothing was picked; throws FormatException('share_bad_image').
Future<Uint8List?> pickScreenshot() async {
  final files = await FilePicker.pickFiles(type: FileType.image);
  if (files.isEmpty) return null;
  try {
    final raw = await files.first.xFile.readAsBytes();
    return await compute(compressScreenshot, raw);
  } catch (_) {
    throw const FormatException('share_bad_image');
  }
}

/// Shrinks a screenshot to a small JPEG (runs in a background isolate).
Uint8List compressScreenshot(Uint8List raw) {
  final decoded = img.decodeImage(raw);
  if (decoded == null) throw const FormatException('bad image');
  final w = min(640, decoded.width);
  final small = decoded.width > w ? img.copyResize(decoded, width: w) : decoded;
  return Uint8List.fromList(img.encodeJpg(small, quality: 65));
}

/// Admin: full-screen view of a share screenshot.
Future<void> showShareScreenshot(BuildContext context, AppState app, String id) =>
    showScreenshot(context, () => app.backend.adminShareImage(id));

/// Admin: full-screen view of a screenshot loaded by [load] (base64 JPEG).
Future<void> showScreenshot(BuildContext context, Future<String?> Function() load) async {
  String? b64;
  try {
    b64 = await load();
  } catch (e) {
    if (context.mounted) toastError(context, e);
    return;
  }
  if (!context.mounted) return;
  if (b64 == null || b64.isEmpty) {
    toast(context, t('share_no_screenshot'), error: true);
    return;
  }
  final bytes = base64Decode(b64);
  await showDialog<void>(
    context: context,
    builder: (c) => Dialog(
      backgroundColor: Colors.black,
      insetPadding: const EdgeInsets.all(8),
      child: Stack(children: [
        InteractiveViewer(maxScale: 5, child: Center(child: Image.memory(bytes))),
        Positioned(
          right: 4,
          top: 4,
          child: IconButton(
            icon: const Icon(Icons.close, color: Colors.white),
            onPressed: () => Navigator.pop(c),
          ),
        ),
      ]),
    ),
  );
}
