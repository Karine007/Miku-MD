import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../services/links.dart';
import '../widgets/common.dart';
import 'servers_screen.dart';

/// MTN tab: SSL / custom SNI mode. The user types the server name (SNI)
/// and picks a server that supports TLS.
class MtnTab extends StatefulWidget {
  const MtnTab({super.key, required this.app});
  final AppState app;

  @override
  State<MtnTab> createState() => _MtnTabState();
}

class _MtnTabState extends State<MtnTab> {
  late final _sni = TextEditingController(text: widget.app.storage.customSni);
  String? _serverId;

  @override
  Widget build(BuildContext context) {
    final app = widget.app;
    final servers = app.allServers
        .where((s) => (!s.fromPlan || app.planActive) && Links.supportsSni(s.link))
        .toList();
    final running = app.storage.connectionMode == 'sni' &&
        (app.state == VpnState.connected || app.state == VpnState.connecting);
    return _TabBody(
      app: app,
      servers: servers,
      serverId: _serverId,
      onServer: (id) => setState(() => _serverId = id),
      emptyText: t('mtn_no_server'),
      modeTitle: t('mode_sni'),
      modeSubtitle: t('mode_sni_desc'),
      modeIcon: Icons.rocket_launch_outlined,
      running: running,
      extra: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        SectionTitle(t('custom_sni')),
        TextField(
          controller: _sni,
          keyboardType: TextInputType.url,
          autocorrect: false,
          decoration: InputDecoration(hintText: t('sni_hint')),
          onChanged: (v) => app.storage.customSni = v.trim(),
        ),
        const SizedBox(height: 6),
        Text(t('custom_sni_help'),
            style: const TextStyle(color: Brand.muted, fontSize: 12)),
      ]),
      onStart: (server) {
        if (_sni.text.trim().isEmpty) {
          toast(context, t('enter_sni'), error: true);
          return;
        }
        app.storage.customSni = _sni.text.trim();
        app.startIn('sni', server);
      },
    );
  }
}

/// Orange tab: the SSH connections (direct, payload, SSL).
class OrangeTab extends StatefulWidget {
  const OrangeTab({super.key, required this.app});
  final AppState app;

  @override
  State<OrangeTab> createState() => _OrangeTabState();
}

class _OrangeTabState extends State<OrangeTab> {
  String? _serverId;

  @override
  Widget build(BuildContext context) {
    final app = widget.app;
    final servers = app.allServers
        .where((s) => s.protocol == 'ssh' && (!s.fromPlan || app.planActive))
        .toList();
    final running = app.storage.connectionMode != 'sni' &&
        app.connectedServer?.protocol == 'ssh' &&
        (app.state == VpnState.connected || app.state == VpnState.connecting);
    return _TabBody(
      app: app,
      servers: servers,
      serverId: _serverId,
      onServer: (id) => setState(() => _serverId = id),
      emptyText: t('orange_no_server'),
      modeTitle: t('mode_ssh'),
      modeSubtitle: t('mode_ssh_desc'),
      modeIcon: Icons.terminal,
      running: running,
      extra: Align(
        alignment: Alignment.centerLeft,
        child: TextButton.icon(
          icon: const Icon(Icons.add),
          label: Text(t('create_ssh')),
          onPressed: () => Navigator.push(context,
              MaterialPageRoute(builder: (_) => SshFormScreen(app: app))),
        ),
      ),
      onStart: (server) => app.startIn('normal', server),
    );
  }
}

/// Shared layout: server picker, mode, extra fields, traffic, START button.
class _TabBody extends StatelessWidget {
  const _TabBody({
    required this.app,
    required this.servers,
    required this.serverId,
    required this.onServer,
    required this.emptyText,
    required this.modeTitle,
    required this.modeSubtitle,
    required this.modeIcon,
    required this.running,
    required this.extra,
    required this.onStart,
  });

  final AppState app;
  final List<VpnServer> servers;
  final String? serverId;
  final void Function(String id) onServer;
  final String emptyText;
  final String modeTitle;
  final String modeSubtitle;
  final IconData modeIcon;
  final bool running;
  final Widget extra;
  final void Function(VpnServer server) onStart;

  @override
  Widget build(BuildContext context) {
    VpnServer? chosen;
    if (servers.isNotEmpty) {
      final wanted = serverId ?? app.selectedServer?.id;
      chosen = servers.firstWhere((s) => s.id == wanted, orElse: () => servers.first);
    }
    final busy = app.state == VpnState.connecting || app.state == VpnState.disconnecting;
    return ListView(padding: const EdgeInsets.fromLTRB(16, 8, 16, 32), children: [
      CardBox(
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(t('select_server'),
              style: const TextStyle(color: Brand.muted, fontSize: 12, letterSpacing: 1.2)),
          const SizedBox(height: 6),
          if (chosen == null)
            Text(emptyText, style: const TextStyle(color: Brand.muted))
          else
            DropdownButton<String>(
              isExpanded: true,
              value: chosen.id,
              underline: const SizedBox(),
              items: [
                for (final s in servers)
                  DropdownMenuItem(
                    value: s.id,
                    child: Text('${s.name} · ${s.protocol.toUpperCase()}',
                        overflow: TextOverflow.ellipsis),
                  ),
              ],
              onChanged: (id) {
                if (id != null) onServer(id);
              },
            ),
          const Divider(height: 24),
          Row(children: [
            Icon(modeIcon, color: Brand.gold),
            const SizedBox(width: 12),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(modeTitle, style: const TextStyle(fontWeight: FontWeight.w600)),
                Text(modeSubtitle,
                    style: const TextStyle(color: Brand.muted, fontSize: 12)),
              ]),
            ),
          ]),
        ]),
      ),
      extra,
      const SizedBox(height: 16),
      CardBox(
        padding: const EdgeInsets.symmetric(vertical: 10),
        child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          const Icon(Icons.arrow_upward, size: 16, color: Brand.gold),
          Text(' ${running ? formatBytes(app.status.upload) : '0 B'}    '),
          const Icon(Icons.arrow_downward, size: 16, color: Brand.gold),
          Text(' ${running ? formatBytes(app.status.download) : '0 B'}'),
          if (running && app.state == VpnState.connected)
            Text('    ${app.status.duration}', style: const TextStyle(color: Brand.muted)),
        ]),
      ),
      if (app.lastError != null && app.state == VpnState.disconnected)
        Padding(
          padding: const EdgeInsets.only(top: 12),
          child: Text(t(app.lastError!), style: const TextStyle(color: Brand.red)),
        ),
      const SizedBox(height: 16),
      SizedBox(
        height: 52,
        child: FilledButton(
          style: FilledButton.styleFrom(
            backgroundColor: running ? Brand.red : Brand.gold,
            foregroundColor: running ? Colors.white : Colors.black,
          ),
          onPressed: chosen == null || (busy && !running)
              ? null
              : () => running ? app.disconnect() : onStart(chosen!),
          child: Text(
            running
                ? (app.state == VpnState.connecting ? t('btn_cancel') : t('btn_disconnect'))
                : t('start'),
            style: const TextStyle(fontWeight: FontWeight.bold, letterSpacing: 1.5),
          ),
        ),
      ),
    ]);
  }
}
