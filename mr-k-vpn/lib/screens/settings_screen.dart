import 'package:material_ui/material_ui.dart';

import '../config.dart';
import '../i18n.dart';
import '../services/ads.dart';
import '../services/app_state.dart';
import '../widgets/common.dart';
import '../widgets/update_card.dart';
import 'admin_screen.dart';
import 'referral_card.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key, required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) {
    final st = app.storage;
    final reconnectNote = app.state == VpnState.connected ? t('applies_next_connect') : null;
    return ListView(padding: const EdgeInsets.fromLTRB(16, 0, 16, 32), children: [
      if (app.needsAdmin && !app.isAdmin) ...[
        SectionTitle(t('administration')),
        CardBox(
          color: Brand.gold.withValues(alpha: 0.12),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(t('claim_admin_desc')),
            const SizedBox(height: 12),
            FilledButton.icon(
              icon: const Icon(Icons.admin_panel_settings),
              label: Text(t('claim_admin')),
              onPressed: () async {
                if (!await confirm(context, t('claim_admin'), t('claim_admin_confirm'))) {
                  return;
                }
                try {
                  await app.applyResult(app.backend.claimAdmin());
                  if (context.mounted) toast(context, t('admin_claimed'));
                } catch (e) {
                  if (context.mounted) toastError(context, e);
                }
              },
            ),
          ]),
        ),
      ],
      if (app.isAdmin) ...[
        SectionTitle(t('administration')),
        CardBox(
          padding: EdgeInsets.zero,
          child: ListTile(
            leading: const Icon(Icons.admin_panel_settings, color: Brand.gold),
            title: Text(t('open_admin')),
            trailing: const Icon(Icons.chevron_right),
            onTap: () => Navigator.push(
                context, MaterialPageRoute(builder: (_) => AdminScreen(app: app))),
          ),
        ),
      ],
      if (app.isAdmin || app.needsAdmin || !app.backend.enabled) ...[
        SectionTitle(t('ads_check')),
        _AdsCheck(app: app),
      ],
      SectionTitle(t('connection')),
      CardBox(
        padding: EdgeInsets.zero,
        child: Column(children: [
          SwitchListTile(
            title: Text(t('auto_failover')),
            subtitle: Text(t('auto_failover_desc'), style: _subStyle),
            value: st.autoFailover,
            onChanged: (v) {
              st.autoFailover = v;
              app.notify();
            },
          ),
          SwitchListTile(
            title: Text(t('auto_reconnect')),
            subtitle: Text(t('auto_reconnect_desc'), style: _subStyle),
            value: st.autoReconnect,
            onChanged: (v) {
              st.autoReconnect = v;
              app.notify();
            },
          ),
          SwitchListTile(
            title: Text(t('hotspot_sharing')),
            subtitle: Text(
                '${t('hotspot_sharing_desc', [AppConfig.hotspotHttpPort, AppConfig.hotspotSocksPort])}'
                '${reconnectNote != null ? '\n$reconnectNote' : ''}',
                style: _subStyle),
            value: st.hotspotSharing,
            onChanged: (v) {
              st.hotspotSharing = v;
              app.notify();
            },
          ),
          ListTile(
            title: Text(t('bypass_apps')),
            subtitle: Text(
                st.bypassApps.isEmpty
                    ? t('bypass_apps_none')
                    : st.bypassApps.join(', '),
                style: _sub,
                maxLines: 2,
                overflow: TextOverflow.ellipsis),
            trailing: const Icon(Icons.chevron_right),
            onTap: () async {
              final v = await askText(context, t('bypass_apps'),
                  hint: 'com.whatsapp\ncom.android.chrome',
                  initial: st.bypassApps.join('\n'),
                  multiline: true);
              if (v == null) return;
              st.bypassApps = v
                  .split(RegExp(r'[\s,;]+'))
                  .map((e) => e.trim())
                  .where((e) => RegExp(r'^[a-zA-Z0-9_.]+$').hasMatch(e))
                  .toList();
              app.notify();
            },
          ),
        ]),
      ),
      if (app.remote?['referral'] != null) ...[
        SectionTitle(t('referral_title')),
        ReferralCard(app: app),
      ],
      SectionTitle(t('language')),
      CardBox(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
        child: Row(children: [
          for (final (code, label) in [('', t('lang_auto')), ('fr', 'Français'), ('en', 'English')])
            Expanded(
              child: ChoiceChip(
                label: Text(label),
                selected: st.language == code,
                onSelected: (_) => app.setLanguage(code),
              ),
            ),
        ]),
      ),
      if (app.contactWhatsapp.isNotEmpty) ...[
        SectionTitle(t('help')),
        WhatsAppContactCard(number: app.contactWhatsapp, deviceId: st.deviceId),
      ],
      SectionTitle(t('about')),
      CardBox(
        padding: EdgeInsets.zero,
        child: Column(children: [
          ListTile(
            leading: const Icon(Icons.badge_outlined),
            title: Text(t('my_id')),
            subtitle: Text(st.deviceId),
            trailing: const Icon(Icons.copy, size: 18),
            onTap: () => copyText(context, st.deviceId),
          ),
          ListTile(
            leading: const Icon(Icons.info_outline),
            title: Text(t('version')),
            subtitle: Text(app.appVersion),
            trailing: TextButton(
              onPressed: () => showUpdateSheet(context, app),
              child: Text(app.updateAvailable ? t('update_now') : t('update_check')),
            ),
          ),
          ListTile(
            leading: const Icon(Icons.receipt_long_outlined),
            title: Text(t('logs')),
            trailing: const Icon(Icons.chevron_right),
            onTap: () => Navigator.push(
                context, MaterialPageRoute(builder: (_) => LogsScreen(app: app))),
          ),
        ]),
      ),
    ]);
  }

  static const _sub = _subStyle;
}

class LogsScreen extends StatefulWidget {
  const LogsScreen({super.key, required this.app});
  final AppState app;

  @override
  State<LogsScreen> createState() => _LogsScreenState();
}

class _LogsScreenState extends State<LogsScreen> {
  List<String> _engine = [];

  @override
  void initState() {
    super.initState();
    widget.app.engineLogs().then((l) {
      if (mounted) setState(() => _engine = l);
    });
  }

  @override
  Widget build(BuildContext context) {
    final all = [...widget.app.logs, if (_engine.isNotEmpty) '--- engine ---', ..._engine];
    return Scaffold(
      appBar: AppBar(title: Text(t('logs')), actions: [
        IconButton(
          icon: const Icon(Icons.copy),
          onPressed: () => copyText(context, all.join('\n')),
        ),
      ]),
      body: ListView.builder(
        padding: const EdgeInsets.all(12),
        itemCount: all.length,
        itemBuilder: (_, i) => Text(all[i],
            style: const TextStyle(fontFamily: 'monospace', fontSize: 12)),
      ),
    );
  }
}


/// Shows whether AdMob works on this phone, with a switch for Google's
/// test ads (only on this phone) to prove the ad spaces are in place.
class _AdsCheck extends StatelessWidget {
  const _AdsCheck({required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Ads.instance,
        builder: (context, _) {
          final ads = Ads.instance;
          final off = ads.offReason;
          Widget row(String k, String v) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 3),
                child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  SizedBox(width: 110, child: Text(k, style: _subStyle)),
                  Expanded(child: Text(v)),
                ]),
              );
          return CardBox(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t('ads_check_desc'), style: _subStyle),
              const SizedBox(height: 8),
              row(t('ads_state'), off == null ? t('ads_on') : '${t('ads_off')}: $off'),
              row('Consent', ads.consentStatus),
              row('AdMob SDK', ads.sdkStatus),
              row('Banner', ads.bannerStatus),
              row('Full-screen', ads.interstitialStatus),
              row(t('ads_units'), ads.testMode
                  ? t('ads_units_test')
                  : '${ads.bannerId}\n${ads.interstitialId}'),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('ads_test_mode')),
                subtitle: Text(t('ads_test_mode_desc'), style: _subStyle),
                value: ads.testMode,
                onChanged: (v) {
                  ads.setTestMode(v);
                  app.notify();
                },
              ),
            ]),
          );
        },
      );
}

const _subStyle = TextStyle(color: Brand.muted, fontSize: 12);
