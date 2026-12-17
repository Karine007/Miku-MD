import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../widgets/common.dart';

/// Settings: this phone's referral code (its ID), what it has earned, and
/// the box to enter the code of the person who invited it.
class ReferralCard extends StatelessWidget {
  const ReferralCard({super.key, required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) {
    final r = Map<String, dynamic>.from((app.remote?['referral'] as Map?) ?? const {});
    final code = app.storage.deviceId;
    final count = (r['count'] as num?)?.toInt() ?? 0;
    final earned = (r['earned_gb'] as num?) ?? 0;
    final by = r['referred_by'] as String?;
    final gb = app.settings['referral_reward_gb'] ?? '1';
    return CardBox(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(t('referral_desc', ['$gb']), style: const TextStyle(color: Brand.muted)),
        const SizedBox(height: 12),
        Row(children: [
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t('referral_your_code'),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              SelectableText(code,
                  style: const TextStyle(
                      fontSize: 20, fontWeight: FontWeight.bold, color: Brand.gold)),
            ]),
          ),
          IconButton(icon: const Icon(Icons.copy), onPressed: () => copyText(context, code)),
          IconButton(icon: const Icon(Icons.share), onPressed: () => _share(code)),
        ]),
        const SizedBox(height: 4),
        Text(t('referral_stats', ['$count', _gb(earned)])),
        const Divider(height: 24),
        if (by != null)
          Text(t('referral_invited_by', [by]), style: const TextStyle(color: Brand.muted))
        else if (r['can_enter'] == true)
          OutlinedButton.icon(
            icon: const Icon(Icons.card_giftcard),
            label: Text(t('referral_enter')),
            onPressed: () => _enter(context),
          )
        else
          Text(t('referral_closed'), style: const TextStyle(color: Brand.muted, fontSize: 12)),
      ]),
    );
  }

  static String _gb(num v) => v == v.roundToDouble() ? '${v.toInt()}' : v.toStringAsFixed(1);

  Future<void> _share(String code) async {
    final b = StringBuffer()
      ..writeln(t('referral_share_1', [code]))
      ..writeln()
      ..writeln('${t('share_message_download')} ${app.downloadLink}');
    if (app.communityWhatsapp.isNotEmpty) {
      b.writeln('${t('share_message_group')} ${app.communityWhatsapp}');
    }
    await SharePlus.instance.share(ShareParams(text: b.toString().trim()));
  }

  Future<void> _enter(BuildContext context) async {
    final code = await askText(context, t('referral_enter'), hint: 'MK-XXXX-XXXX');
    if (code == null || code.trim().isEmpty || !context.mounted) return;
    try {
      await app.applyResult(app.backend.useReferral(code.trim()));
      if (context.mounted) toast(context, t('referral_done'));
    } catch (e) {
      if (context.mounted) toastError(context, e);
    }
  }
}
