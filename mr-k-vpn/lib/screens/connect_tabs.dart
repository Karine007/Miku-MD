import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../services/links.dart';
import '../widgets/common.dart';
import 'servers_screen.dart';

/// MTN tab, three sections:
/// * Ready   – configurations made by Mr. K in the admin panel
/// * SNI     – the user types the server name (SNI), any TLS-capable server
/// * Payload – the user types an HTTP payload (and optional proxy), SSH servers
class MtnTab extends StatefulWidget {
  const MtnTab({super.key, required this.app});
  final AppState app;

  @override
  State<MtnTab> createState() => _MtnTabState();
}

class _MtnTabState extends State<MtnTab> {
  late final _sni = TextEditingController(text: widget.app.storage.customSni);
  late final _payload = TextEditingController(text: widget.app.storage.customPayload);
  late final _proxy = TextEditingController(text: widget.app.storage.customProxy);
  late final _port = TextEditingController(
      text: widget.app.storage.customPayloadPort > 0 ? '${widget.app.storage.customPayloadPort}' : '');
  late final _psni = TextEditingController(text: widget.app.storage.customPayloadSni);
  late bool _ssl = widget.app.storage.customPayloadTls;
  late String _section = widget.app.storage.mtnSection;
  String? _serverId;

  @override
  void dispose() {
    _sni.dispose();
    _payload.dispose();
    _proxy.dispose();
    _port.dispose();
    _psni.dispose();
    super.dispose();
  }

  void _setSection(String v) {
    widget.app.storage.mtnSection = v;
    setState(() {
      _section = v;
      _serverId = null;
    });
  }

  @override
  Widget build(BuildContext context) {
    final app = widget.app;
    final presets = app.presetServers;
    final section = _section;
    final List<VpnServer> servers;
    switch (section) {
      case 'ready':
        servers = presets;
        break;
      default:
        // Every server (admin's, imported and own); the ones that cannot
        // be used in this section are marked and explained on START.
        servers = app.allServers.where((s) => !s.isPreset).toList();
    }
    String? blocked(VpnServer s) {
      if (s.fromPlan && !app.planActive) return 'need_plan';
      if (section == 'sni' && !Links.supportsSni(s.link)) return 'sni_needs_tls';
      return null;
    }

    final current = app.connectedServer;
    final active = app.state == VpnState.connected || app.state == VpnState.connecting;
    final running = active &&
        switch (section) {
          'ready' => current?.isPreset == true,
          'payload' => app.storage.connectionMode == 'payload' && current?.isPreset != true,
          _ => app.storage.connectionMode == 'sni' && current?.isPreset != true,
        };

    final picker = Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: SegmentedButton<String>(
        showSelectedIcon: false,
        segments: [
          ButtonSegment(value: 'ready', label: Text(t('mtn_ready')), icon: const Icon(Icons.bolt)),
          ButtonSegment(value: 'sni', label: const Text('SNI'), icon: const Icon(Icons.lock_outline)),
          ButtonSegment(value: 'payload', label: Text(t('payload')), icon: const Icon(Icons.http)),
        ],
        selected: {section},
        onSelectionChanged: (v) => _setSection(v.first),
      ),
    );

    final Widget extra;
    switch (section) {
      case 'ready':
        VpnServer? chosen;
        if (servers.isNotEmpty) {
          final wanted = _serverId ?? app.selectedServer?.id;
          chosen = servers.firstWhere((s) => s.id == wanted, orElse: () => servers.first);
        }
        extra = chosen == null
            ? const SizedBox()
            : Padding(
                padding: const EdgeInsets.only(top: 12),
                child: CardBox(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Row(children: [
                      _Tag(text: presetModeLabel(chosen.presetMode)),
                      const SizedBox(width: 8),
                      _Tag(
                          text: chosen.fromPlan ? t('preset_plan') : t('preset_free'),
                          color: chosen.fromPlan ? Brand.gold : Brand.green),
                    ]),
                    const SizedBox(height: 8),
                    Text(t('mtn_ready_help'),
                        style: const TextStyle(color: Brand.muted, fontSize: 12)),
                  ]),
                ),
              );
        break;
      case 'payload':
        extra = Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          SectionTitle(t('payload')),
          TextField(
            controller: _payload,
            minLines: 3,
            maxLines: 8,
            autocorrect: false,
            style: const TextStyle(fontFamily: 'monospace', fontSize: 13),
            decoration: InputDecoration(
                hintText: 'GET / HTTP/1.1[crlf]Host: [host][crlf][crlf]'),
            onChanged: (v) => app.storage.customPayload = v,
          ),
          const SizedBox(height: 6),
          Text(t('payload_help'),
              style: const TextStyle(color: Brand.muted, fontSize: 12)),
          const SizedBox(height: 12),
          TextField(
            controller: _port,
            keyboardType: TextInputType.number,
            decoration: InputDecoration(labelText: t('payload_port'), hintText: '443'),
            onChanged: (v) => app.storage.customPayloadPort = int.tryParse(v.trim()) ?? 0,
          ),
          const SizedBox(height: 6),
          Wrap(spacing: 8, children: [
            for (final p in const [443, 80, 8080, 8880])
              ActionChip(
                label: Text('$p'),
                onPressed: () {
                  _port.text = '$p';
                  app.storage.customPayloadPort = p;
                },
              ),
          ]),
          Text(t('payload_port_help'),
              style: const TextStyle(color: Brand.muted, fontSize: 12)),
          const SizedBox(height: 12),
          TextField(
            controller: _proxy,
            autocorrect: false,
            keyboardType: TextInputType.url,
            decoration: InputDecoration(
                labelText: t('payload_proxy'), hintText: '1.2.3.4:8080'),
            onChanged: (v) => app.storage.customProxy = v.trim(),
          ),
          const SizedBox(height: 6),
          Text(t('payload_proxy_help'),
              style: const TextStyle(color: Brand.muted, fontSize: 12)),
          const SizedBox(height: 4),
          SwitchListTile(
            contentPadding: EdgeInsets.zero,
            title: Text(t('payload_ssl')),
            subtitle: Text(t('payload_ssl_desc'),
                style: const TextStyle(color: Brand.muted, fontSize: 12)),
            value: _ssl,
            onChanged: (v) {
              app.storage.customPayloadTls = v;
              setState(() => _ssl = v);
            },
          ),
          if (_ssl)
            TextField(
              controller: _psni,
              autocorrect: false,
              keyboardType: TextInputType.url,
              decoration: InputDecoration(
                  labelText: t('payload_ssl_sni'), hintText: t('sni_hint')),
              onChanged: (v) => app.storage.customPayloadSni = v.trim(),
            ),
        ]);
        break;
      default:
        extra = Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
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
        ]);
    }

    return _TabBody(
      app: app,
      header: picker,
      servers: servers,
      serverId: _serverId,
      onServer: (id) => setState(() => _serverId = id),
      emptyText: switch (section) {
        'ready' => t('mtn_ready_none'),
        'payload' => t('orange_no_server'),
        _ => t('mtn_no_server'),
      },
      modeTitle: switch (section) {
        'ready' => t('mtn_ready_title'),
        'payload' => t('mode_payload'),
        _ => t('mode_sni'),
      },
      modeSubtitle: switch (section) {
        'ready' => t('mtn_ready_desc'),
        'payload' => t('mode_payload_desc'),
        _ => t('mode_sni_desc'),
      },
      modeIcon: switch (section) {
        'ready' => Icons.bolt,
        'payload' => Icons.http,
        _ => Icons.rocket_launch_outlined,
      },
      running: running,
      extra: extra,
      blocked: section == 'ready' ? null : blocked,
      onStart: (server) {
        switch (section) {
          case 'ready':
            app.startIn('normal', server);
            break;
          case 'payload':
            if (_payload.text.trim().isEmpty) {
              toast(context, t('enter_payload'), error: true);
              return;
            }
            final port = int.tryParse(_port.text.trim()) ?? 0;
            if (_port.text.trim().isNotEmpty && (port <= 0 || port > 65535)) {
              toast(context, t('payload_bad_port'), error: true);
              return;
            }
            app.storage.customPayload = _payload.text;
            app.storage.customProxy = _proxy.text.trim();
            app.storage.customPayloadPort = port;
            app.storage.customPayloadTls = _ssl;
            app.storage.customPayloadSni = _psni.text.trim();
            app.startIn('payload', server);
            break;
          default:
            if (_sni.text.trim().isEmpty) {
              toast(context, t('enter_sni'), error: true);
              return;
            }
            app.storage.customSni = _sni.text.trim();
            app.startIn('sni', server);
        }
      },
    );
  }
}

String presetModeLabel(String? mode) => switch (mode) {
      'sni' => 'SNI',
      'payload' => t('payload'),
      _ => 'SSH',
    };

class _Tag extends StatelessWidget {
  const _Tag({required this.text, this.color = Brand.muted});
  final String text;
  final Color color;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
        decoration: BoxDecoration(
          border: Border.all(color: color),
          borderRadius: BorderRadius.circular(8),
        ),
        child: Text(text, style: TextStyle(color: color, fontSize: 12)),
      );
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
    final servers = app.allServers.where((s) => !s.isPreset).toList();
    final running = app.storage.connectionMode == 'normal' &&
        app.connectedServer?.isPreset != true &&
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
      blocked: (s) => s.fromPlan && !app.planActive ? 'need_plan' : null,
      onStart: (server) => app.startIn('normal', server),
    );
  }
}

/// Shared layout: server picker, mode, extra fields, traffic, START button.
class _TabBody extends StatelessWidget {
  const _TabBody({
    required this.app,
    this.header,
    required this.servers,
    required this.serverId,
    required this.onServer,
    required this.emptyText,
    required this.modeTitle,
    required this.modeSubtitle,
    required this.modeIcon,
    required this.running,
    required this.extra,
    this.blocked,
    required this.onStart,
  });

  /// Why a server cannot be used here (i18n key), or null.
  final String? Function(VpnServer s)? blocked;

  final AppState app;
  final Widget? header;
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
      chosen = servers.firstWhere((s) => s.id == wanted,
          orElse: () => servers.firstWhere((s) => blocked?.call(s) == null,
              orElse: () => servers.first));
    }
    final busy = app.state == VpnState.connecting || app.state == VpnState.disconnecting;
    return ListView(padding: const EdgeInsets.fromLTRB(16, 8, 16, 32), children: [
      ?header,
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
                    child: Text(
                        '${blocked?.call(s) != null ? '🔒 ' : ''}${s.name} · ${s.protocol.toUpperCase()}'
                        '${switch (blocked?.call(s)) {
                          'need_plan' => ' · ${t('preset_plan')}',
                          'payload_needs_ssh' => ' · ${t('not_for_payload')}',
                          'sni_needs_tls' => ' · ${t('not_for_sni')}',
                          _ => '',
                        }}',
                        overflow: TextOverflow.ellipsis,
                        style: blocked?.call(s) != null
                            ? const TextStyle(color: Brand.muted)
                            : null),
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
      if (app.notice != null && running && app.state == VpnState.connected)
        Padding(
          padding: const EdgeInsets.only(top: 12),
          child: Text(t(app.notice!), style: const TextStyle(color: Brand.gold)),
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
              : () {
                  if (running) {
                    app.disconnect();
                    return;
                  }
                  final why = blocked?.call(chosen!);
                  if (why != null) {
                    toast(context, t(why), error: true);
                    return;
                  }
                  onStart(chosen!);
                },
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
