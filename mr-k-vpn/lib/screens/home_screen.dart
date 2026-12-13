import 'dart:math';

import 'package:material_ui/material_ui.dart';

import '../config.dart';
import '../i18n.dart';
import '../services/app_state.dart';
import '../widgets/common.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key, required this.app, required this.onOpenTab});
  final AppState app;
  final void Function(int tab) onOpenTab;

  @override
  Widget build(BuildContext context) {
    final server = app.connectedServer ?? app.selectedServer;
    final announcement = '${app.settings['announcement'] ?? ''}';
    return RefreshIndicator(
      onRefresh: () async {
        try {
          await app.refresh();
        } catch (e) {
          if (context.mounted) toastError(context, e);
        }
      },
      child: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
        children: [
          if (app.updateAvailable)
            _Banner(
              icon: Icons.system_update,
              text: t('update_available', [app.settings['latest_version']]),
              action: t('download'),
              onTap: () => openUrl(context, '${app.settings['apk_url']}'),
            ),
          if (announcement.isNotEmpty)
            _Banner(icon: Icons.campaign_outlined, text: announcement),
          if (app.backend.enabled) _PlanChip(app: app, onTap: () => onOpenTab(2)),
          const SizedBox(height: 28),
          Center(child: ConnectButton(app: app)),
          const SizedBox(height: 20),
          Center(
            child: Text(
              switch (app.state) {
                VpnState.connected => t('connected'),
                VpnState.connecting => t('connecting'),
                VpnState.disconnecting => t('disconnecting'),
                VpnState.disconnected => t('tap_to_connect'),
              },
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.w600,
                color: app.state == VpnState.connected ? Brand.green : Colors.white,
              ),
            ),
          ),
          if (app.state == VpnState.connected)
            Center(
              child: Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Text(app.status.duration,
                    style: const TextStyle(
                        color: Brand.muted,
                        fontSize: 15,
                        fontFeatures: [FontFeature.tabularFigures()])),
              ),
            ),
          if (app.lastError != null && app.state == VpnState.disconnected)
            Padding(
              padding: const EdgeInsets.only(top: 16),
              child: CardBox(
                color: Brand.red.withValues(alpha: 0.15),
                child: Row(children: [
                  const Icon(Icons.error_outline, color: Brand.red),
                  const SizedBox(width: 12),
                  Expanded(child: Text(t(app.lastError!))),
                ]),
              ),
            ),
          const SizedBox(height: 24),
          Row(children: [
            Expanded(
              child: _Stat(
                icon: Icons.arrow_downward,
                label: t('download_speed'),
                value: formatSpeed(app.status.downloadSpeed),
                sub: formatBytes(app.status.download),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _Stat(
                icon: Icons.arrow_upward,
                label: t('upload_speed'),
                value: formatSpeed(app.status.uploadSpeed),
                sub: formatBytes(app.status.upload),
              ),
            ),
          ]),
          const SizedBox(height: 12),
          InkWell(
            borderRadius: BorderRadius.circular(16),
            onTap: () => onOpenTab(1),
            child: CardBox(
              child: Row(children: [
                const CircleAvatar(
                  backgroundColor: Brand.surface2,
                  child: Icon(Icons.dns_outlined, color: Brand.gold),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(server?.name ?? t('no_server_yet'),
                          style: const TextStyle(fontWeight: FontWeight.w600)),
                      const SizedBox(height: 2),
                      Text(
                        server == null
                            ? t('add_server_hint')
                            : '${server.protocol.toUpperCase()}'
                                '${server.country.isNotEmpty ? ' · ${server.country}' : ''}'
                                '${app.pings[server.id] != null && app.pings[server.id]! >= 0 ? ' · ${app.pings[server.id]} ms' : ''}',
                        style: const TextStyle(color: Brand.muted, fontSize: 13),
                      ),
                    ],
                  ),
                ),
                Text(t('change'), style: const TextStyle(color: Brand.gold)),
                const Icon(Icons.chevron_right, color: Brand.gold),
              ]),
            ),
          ),
          const SizedBox(height: 12),
          WhatsAppContactCard(
              number: app.contactWhatsapp, deviceId: app.storage.deviceId),
          if (app.storage.hotspotSharing && app.state == VpnState.connected)
            Padding(
              padding: const EdgeInsets.only(top: 12),
              child: CardBox(
                child: Row(children: [
                  const Icon(Icons.wifi_tethering, color: Brand.gold),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(t('hotspot_active',
                        [AppConfig.hotspotHttpPort, AppConfig.hotspotSocksPort])),
                  ),
                ]),
              ),
            ),
        ],
      ),
    );
  }
}

class ConnectButton extends StatefulWidget {
  const ConnectButton({super.key, required this.app});
  final AppState app;

  @override
  State<ConnectButton> createState() => _ConnectButtonState();
}

class _ConnectButtonState extends State<ConnectButton>
    with SingleTickerProviderStateMixin {
  late final _spin = AnimationController(
      vsync: this, duration: const Duration(milliseconds: 1400))
    ..repeat();

  @override
  void dispose() {
    _spin.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final st = widget.app.state;
    final on = st == VpnState.connected;
    final busy = st == VpnState.connecting || st == VpnState.disconnecting;
    final color = on ? Brand.green : Brand.gold;
    return GestureDetector(
      onTap: busy && st == VpnState.disconnecting ? null : widget.app.toggle,
      child: SizedBox(
        width: 210,
        height: 210,
        child: Stack(alignment: Alignment.center, children: [
          if (busy)
            AnimatedBuilder(
              animation: _spin,
              builder: (_, _) => Transform.rotate(
                angle: _spin.value * 2 * pi,
                child: CustomPaint(
                  size: const Size(210, 210),
                  painter: _ArcPainter(color),
                ),
              ),
            )
          else
            Container(
              width: 210,
              height: 210,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(color: color.withValues(alpha: 0.35), width: 3),
              ),
            ),
          AnimatedContainer(
            duration: const Duration(milliseconds: 300),
            width: 170,
            height: 170,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: RadialGradient(colors: [
                color.withValues(alpha: on ? 0.55 : 0.35),
                Brand.surface,
              ]),
              boxShadow: [
                BoxShadow(
                    color: color.withValues(alpha: on ? 0.45 : 0.2),
                    blurRadius: 40,
                    spreadRadius: 2),
              ],
            ),
            child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
              Icon(Icons.power_settings_new, size: 64, color: color),
              const SizedBox(height: 4),
              Text(
                on
                    ? t('btn_disconnect')
                    : busy
                        ? t('btn_cancel')
                        : t('btn_connect'),
                style: TextStyle(
                    color: color, fontWeight: FontWeight.bold, letterSpacing: 1.5),
              ),
            ]),
          ),
        ]),
      ),
    );
  }
}

class _ArcPainter extends CustomPainter {
  _ArcPainter(this.color);
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final p = Paint()
      ..color = color
      ..strokeWidth = 4
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;
    canvas.drawArc(Offset.zero & size, 0, pi * 0.6, false, p);
    canvas.drawArc(Offset.zero & size, pi, pi * 0.6, false, p);
  }

  @override
  bool shouldRepaint(covariant _ArcPainter old) => old.color != color;
}

class _Stat extends StatelessWidget {
  const _Stat(
      {required this.icon, required this.label, required this.value, required this.sub});
  final IconData icon;
  final String label;
  final String value;
  final String sub;

  @override
  Widget build(BuildContext context) => CardBox(
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Icon(icon, size: 16, color: Brand.gold),
            const SizedBox(width: 6),
            Text(label, style: const TextStyle(color: Brand.muted, fontSize: 12)),
          ]),
          const SizedBox(height: 8),
          Text(value, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
          Text(sub, style: const TextStyle(color: Brand.muted, fontSize: 12)),
        ]),
      );
}

class _PlanChip extends StatelessWidget {
  const _PlanChip({required this.app, required this.onTap});
  final AppState app;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final p = app.plan;
    String text;
    Color color;
    if (p == null) {
      text = t('no_plan_tap');
      color = Brand.muted;
    } else if (p['active'] != true) {
      text = t('plan_ended_tap');
      color = Brand.red;
    } else {
      return _PlanUsage(app: app, onTap: onTap);
    }
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(30),
      child: Container(
        margin: const EdgeInsets.only(top: 8),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.12),
          borderRadius: BorderRadius.circular(30),
          border: Border.all(color: color.withValues(alpha: 0.4)),
        ),
        child: Row(children: [
          Icon(Icons.workspace_premium_outlined, size: 18, color: color),
          const SizedBox(width: 8),
          Expanded(
              child: Text(text,
                  style: TextStyle(color: color, fontWeight: FontWeight.w500),
                  overflow: TextOverflow.ellipsis)),
        ]),
      ),
    );
  }
}

/// Active plan: name, live data-usage bar and end date.
class _PlanUsage extends StatelessWidget {
  const _PlanUsage({required this.app, required this.onTap});
  final AppState app;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final p = app.plan!;
    final limit = (p['data_limit'] as num?)?.toInt() ?? 0;
    final used = app.planUsedBytes;
    final exp = DateTime.tryParse('${p['expires_at']}');
    final ratio = limit == 0 ? 0.0 : min(1.0, used / limit);
    final barColor = ratio > 0.9 ? Brand.red : (ratio > 0.7 ? Brand.gold : Brand.green);
    return Padding(
      padding: const EdgeInsets.only(top: 8),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(14),
        child: CardBox(
          padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              const Icon(Icons.workspace_premium_outlined, size: 18, color: Brand.green),
              const SizedBox(width: 8),
              Expanded(
                child: Text('${p['name']}',
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontWeight: FontWeight.bold)),
              ),
              if (exp != null)
                Text('${t('until')} ${formatDate(exp)}',
                    style: const TextStyle(color: Brand.muted, fontSize: 12)),
            ]),
            const SizedBox(height: 10),
            ClipRRect(
              borderRadius: BorderRadius.circular(6),
              child: LinearProgressIndicator(
                value: limit == 0 ? 1.0 : ratio,
                minHeight: 10,
                backgroundColor: Brand.surface2,
                color: limit == 0 ? Brand.green.withValues(alpha: 0.5) : barColor,
              ),
            ),
            const SizedBox(height: 8),
            Row(children: [
              Expanded(
                child: Text(
                  limit == 0
                      ? t('data_used_unlimited', [formatBytes(used)])
                      : t('data_used_of', [formatBytes(used), formatBytes(limit)]),
                  style: const TextStyle(fontWeight: FontWeight.w500),
                ),
              ),
              if (limit > 0)
                Text(t('data_left', [formatBytes(max(0, limit - used))]),
                    style: TextStyle(color: barColor, fontWeight: FontWeight.w600)),
            ]),
          ]),
        ),
      ),
    );
  }
}

class _Banner extends StatelessWidget {
  const _Banner({required this.icon, required this.text, this.action, this.onTap});
  final IconData icon;
  final String text;
  final String? action;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(bottom: 8),
        child: CardBox(
          color: Brand.gold.withValues(alpha: 0.12),
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
          child: Row(children: [
            Icon(icon, color: Brand.gold),
            const SizedBox(width: 10),
            Expanded(child: Text(text)),
            if (action != null)
              TextButton(onPressed: onTap, child: Text(action!)),
          ]),
        ),
      );
}
