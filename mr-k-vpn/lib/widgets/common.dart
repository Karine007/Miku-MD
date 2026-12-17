import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

import '../i18n.dart';
import '../services/backend.dart';

class Brand {
  static const bg = Color(0xFF0A0E1A);
  static const surface = Color(0xFF141A2B);
  static const surface2 = Color(0xFF1C2438);
  static const gold = Color(0xFFF5B700);
  static const green = Color(0xFF22C55E);
  static const red = Color(0xFFEF4444);
  static const muted = Color(0xFF8A93A8);
}

String formatBytes(num bytes) {
  if (bytes <= 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB', 'TB'];
  var v = bytes.toDouble();
  var i = 0;
  while (v >= 1024 && i < units.length - 1) {
    v /= 1024;
    i++;
  }
  return '${v.toStringAsFixed(v >= 100 || i == 0 ? 0 : 1)} ${units[i]}';
}

String formatSpeed(num bytesPerSec) => '${formatBytes(bytesPerSec)}/s';

/// Date and time (same as [formatDate], which already shows the time).
String formatDateTime(DateTime d) => formatDate(d);

String formatDate(DateTime d) {
  final l = d.toLocal();
  String two(int n) => n.toString().padLeft(2, '0');
  return '${two(l.day)}/${two(l.month)}/${l.year} ${two(l.hour)}:${two(l.minute)}';
}

void toast(BuildContext context, String message, {bool error = false}) {
  ScaffoldMessenger.of(context)
    ..hideCurrentSnackBar()
    ..showSnackBar(SnackBar(
      content: Text(message),
      backgroundColor: error ? Brand.red : Brand.surface2,
      behavior: SnackBarBehavior.floating,
    ));
}

/// Shows the translated message for an error code (from exceptions).
void toastError(BuildContext context, Object e) {
  final code = e is FormatException ? e.message : e.toString();
  var msg = t(code);
  if (e is BackendException && e.detail != null) {
    final d = e.detail!;
    msg += '\n(${d.length > 160 ? '${d.substring(0, 160)}…' : d})';
  }
  toast(context, msg, error: true);
}

Future<void> copyText(BuildContext context, String text, {String? done}) async {
  await Clipboard.setData(ClipboardData(text: text));
  if (context.mounted) toast(context, done ?? t('copied'));
}

Future<void> openUrl(BuildContext context, String url) async {
  final ok = await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
  if (!ok && context.mounted) {
    await copyText(context, url, done: t('link_copied'));
  }
}

Future<bool> confirm(BuildContext context, String title, String body) async {
  final r = await showDialog<bool>(
    context: context,
    builder: (c) => AlertDialog(
      title: Text(title),
      content: Text(body),
      actions: [
        TextButton(onPressed: () => Navigator.pop(c, false), child: Text(t('cancel'))),
        FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(t('confirm'))),
      ],
    ),
  );
  return r ?? false;
}

class SectionTitle extends StatelessWidget {
  const SectionTitle(this.text, {super.key, this.trailing});
  final String text;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.fromLTRB(4, 20, 4, 8),
        child: Row(children: [
          Expanded(
            child: Text(text.toUpperCase(),
                style: const TextStyle(
                    color: Brand.muted,
                    fontSize: 12,
                    letterSpacing: 1.2,
                    fontWeight: FontWeight.w600)),
          ),
          ?trailing,
        ]),
      );
}

class CardBox extends StatelessWidget {
  const CardBox({super.key, required this.child, this.padding, this.color});
  final Widget child;
  final EdgeInsets? padding;
  final Color? color;

  @override
  Widget build(BuildContext context) => Container(
        width: double.infinity,
        padding: padding ?? const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: color ?? Brand.surface,
          borderRadius: BorderRadius.circular(16),
        ),
        child: child,
      );
}

/// A single-field dialog. Returns the text, or null if cancelled.
Future<String?> askText(BuildContext context, String title,
    {String hint = '', String initial = '', bool multiline = false}) {
  final c = TextEditingController(text: initial);
  return showDialog<String>(
    context: context,
    builder: (ctx) => AlertDialog(
      title: Text(title),
      content: TextField(
        controller: c,
        autofocus: true,
        minLines: multiline ? 3 : 1,
        maxLines: multiline ? 8 : 1,
        decoration: InputDecoration(hintText: hint),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx), child: Text(t('cancel'))),
        FilledButton(
            onPressed: () => Navigator.pop(ctx, c.text.trim()),
            child: Text(t('ok'))),
      ],
    ),
  );
}

/// "Contact Mr. K on WhatsApp" button. Uses the admin's WhatsApp setting,
/// or the owner's number built into the app.
/// "Join the community" card: WhatsApp channel and Telegram buttons.
class CommunityCard extends StatelessWidget {
  const CommunityCard({super.key, required this.whatsapp, required this.telegram});
  final String whatsapp; // full link
  final String telegram; // full link, or @name

  static String telegramUrl(String v) {
    if (v.startsWith('http')) return v;
    return 'https://t.me/${v.replaceAll('@', '')}';
  }

  @override
  Widget build(BuildContext context) {
    if (whatsapp.isEmpty && telegram.isEmpty) return const SizedBox.shrink();
    Widget button(String label, Color color, IconData icon, String url) => Expanded(
          child: FilledButton.icon(
            style: FilledButton.styleFrom(
                backgroundColor: color, foregroundColor: Colors.white),
            icon: Icon(icon, size: 18),
            label: Text(label),
            onPressed: () => openUrl(context, url),
          ),
        );
    return CardBox(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          const Icon(Icons.groups, color: Brand.gold),
          const SizedBox(width: 8),
          Expanded(
            child: Text(t('community_title'),
                style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
          ),
        ]),
        const SizedBox(height: 4),
        Text(t('community_desc'), style: const TextStyle(color: Brand.muted, fontSize: 13)),
        const SizedBox(height: 10),
        Row(children: [
          if (whatsapp.isNotEmpty)
            button('WhatsApp', const Color(0xFF128C7E), Icons.chat, whatsapp),
          if (whatsapp.isNotEmpty && telegram.isNotEmpty) const SizedBox(width: 8),
          if (telegram.isNotEmpty)
            button('Telegram', const Color(0xFF229ED9), Icons.send, telegramUrl(telegram)),
        ]),
      ]),
    );
  }
}

class WhatsAppContactCard extends StatelessWidget {
  const WhatsAppContactCard({super.key, required this.number, required this.deviceId});
  final String number; // digits with country code
  final String deviceId;

  static String pretty(String digits) {
    if (digits.startsWith('237') && digits.length == 12) {
      final n = digits.substring(3);
      return '+237 ${n.substring(0, 3)} ${n.substring(3, 6)} ${n.substring(6)}';
    }
    return '+$digits';
  }

  @override
  Widget build(BuildContext context) {
    if (number.isEmpty) return const SizedBox.shrink();
    final msg = Uri.encodeComponent(t('help_message', [deviceId]));
    return Material(
      color: const Color(0xFF128C7E).withValues(alpha: 0.18),
      borderRadius: BorderRadius.circular(16),
      child: ListTile(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        leading: const CircleAvatar(
          backgroundColor: Color(0xFF25D366),
          child: Icon(Icons.chat, color: Colors.white),
        ),
        title: Text(t('contact_owner')),
        subtitle: Text(pretty(number), style: const TextStyle(color: Brand.muted)),
        trailing: const Icon(Icons.open_in_new, size: 18),
        onTap: () => openUrl(context, 'https://wa.me/$number?text=$msg'),
      ),
    );
  }
}
