import 'dart:convert';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../services/links.dart';
import '../widgets/common.dart';
import 'config_screen.dart';
import 'connect_tabs.dart';
import '../services/mkr.dart';

/// Servers tab: MTN (custom SNI), Orange (SSH) and the full server list.
class ServersScreen extends StatelessWidget {
  const ServersScreen({super.key, required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) => DefaultTabController(
        length: 3,
        child: Column(children: [
          TabBar(
            labelColor: Brand.gold,
            indicatorColor: Brand.gold,
            unselectedLabelColor: Brand.muted,
            tabs: [
              const Tab(text: 'MTN'),
              const Tab(text: 'Orange'),
              Tab(text: t('all_servers')),
            ],
          ),
          Expanded(
            child: TabBarView(children: [
              MtnTab(app: app),
              OrangeTab(app: app),
              ServerListTab(app: app),
            ]),
          ),
        ]),
      );
}

class ServerListTab extends StatelessWidget {
  const ServerListTab({super.key, required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) {
    final selected = app.selectedServer?.id;
    return Scaffold(
      backgroundColor: Colors.transparent,
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: Brand.gold,
        foregroundColor: Colors.black,
        icon: const Icon(Icons.add),
        label: Text(t('add_config')),
        onPressed: () => showAddSheet(context, app),
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 0, 16, 96),
        children: [
          Row(children: [
            Expanded(
              child: SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('auto_failover')),
                subtitle: Text(t('auto_failover_desc'),
                    style: const TextStyle(color: Brand.muted, fontSize: 12)),
                value: app.storage.autoFailover,
                onChanged: (v) {
                  app.storage.autoFailover = v;
                  app.notify();
                },
              ),
            ),
          ]),
          if (app.presetServers.isNotEmpty) ...[
            SectionTitle(t('mtn_ready_title')),
            for (final s in app.presetServers)
              _ServerTile(app: app, server: s, selected: s.id == selected),
          ],
          if (app.backend.enabled) ...[
            SectionTitle(t('plan_servers'),
                trailing: _PingButton(app: app)),
            if (app.planServers.isEmpty)
              CardBox(child: Text(app.planActive ? t('no_plan_servers') : t('plan_servers_locked'),
                  style: const TextStyle(color: Brand.muted))),
            for (final s in app.planServers)
              _ServerTile(app: app, server: s, selected: s.id == selected),
          ],
          if (app.configs.isNotEmpty) ...[
            SectionTitle(t('config_files_imported')),
            for (final s in app.configServers)
              _ServerTile(app: app, server: s, selected: s.id == selected),
          ],
          SectionTitle(t('my_configs'),
              trailing: app.backend.enabled ? null : _PingButton(app: app)),
          if (app.myServers.isEmpty)
            CardBox(
                child: Text(t('my_configs_empty'),
                    style: const TextStyle(color: Brand.muted))),
          for (final s in app.myServers)
            _ServerTile(app: app, server: s, selected: s.id == selected),
        ],
      ),
    );
  }
}

class _PingButton extends StatelessWidget {
  const _PingButton({required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) => app.pinging
      ? const SizedBox(
          width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
      : TextButton.icon(
          onPressed: app.pingAll,
          icon: const Icon(Icons.speed, size: 18),
          label: Text(t('test_all')),
        );
}

class _ServerTile extends StatelessWidget {
  const _ServerTile({required this.app, required this.server, required this.selected});
  final AppState app;
  final VpnServer server;
  final bool selected;

  @override
  Widget build(BuildContext context) {
    final ping = app.pings[server.id];
    final connected = app.connectedServer?.id == server.id &&
        app.state == VpnState.connected;
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        color: selected ? Brand.surface2 : Brand.surface,
        borderRadius: BorderRadius.circular(14),
        child: ListTile(
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
            side: BorderSide(color: selected ? Brand.gold : Colors.transparent),
          ),
          onTap: () async {
            app.storage.connectionMode = 'normal';
            app.selectServer(server);
            // Switching while connected: reconnect on the new server.
            if (app.state == VpnState.connected && !connected) {
              await app.disconnect();
              await app.connect();
            }
          },
          leading: Icon(
            connected ? Icons.check_circle : Icons.dns_outlined,
            color: connected ? Brand.green : (selected ? Brand.gold : Brand.muted),
          ),
          title: Text(server.name, maxLines: 1, overflow: TextOverflow.ellipsis),
          subtitle: Text(
            server.configId != null
                ? '🔒 ${server.protocol.toUpperCase()} · ${importedConfigText(app, server)}'
                : server.isPreset
                    ? '${presetModeLabel(server.presetMode)} · '
                        '${server.fromPlan ? t('preset_plan') : t('preset_free')}'
                : '${server.protocol.toUpperCase()}'
                    '${server.country.isNotEmpty ? ' · ${server.country}' : ''}',
            style: const TextStyle(color: Brand.muted, fontSize: 12),
          ),
          trailing: Row(mainAxisSize: MainAxisSize.min, children: [
            if (ping != null)
              Text(
                ping < 0 ? t('timeout') : '$ping ms',
                style: TextStyle(
                  fontSize: 12,
                  color: ping < 0
                      ? Brand.red
                      : ping < 300
                          ? Brand.green
                          : Brand.gold,
                ),
              ),
            if (!server.fromPlan && !server.isPreset)
              PopupMenuButton<String>(
                onSelected: (v) => _menu(context, v),
                itemBuilder: (_) => [
                  if (server.configId != null)
                    PopupMenuItem(value: 'delete', child: Text(t('delete')))
                  else ...[
                  PopupMenuItem(value: 'rename', child: Text(t('rename'))),
                  if (server.protocol == 'ssh')
                    PopupMenuItem(value: 'edit', child: Text(t('edit'))),
                  PopupMenuItem(value: 'copy', child: Text(t('copy_link'))),
                  PopupMenuItem(value: 'delete', child: Text(t('delete'))),
                  ],
                ],
              ),
          ]),
        ),
      ),
    );
  }

  Future<void> _menu(BuildContext context, String v) async {
    switch (v) {
      case 'rename':
        final name = await askText(context, t('rename'), initial: server.name);
        if (name != null && name.isNotEmpty) {
          await app.updateMyServer(VpnServer(
              id: server.id, name: name, link: server.link, country: server.country));
        }
      case 'edit':
        if (context.mounted) {
          await Navigator.push(context, MaterialPageRoute(
              builder: (_) => SshFormScreen(app: app, existing: server)));
        }
      case 'copy':
        if (context.mounted) await copyText(context, server.link);
      case 'delete':
        if (context.mounted &&
            await confirm(context, t('delete'), t('delete_config_confirm', [server.name]))) {
          final c = app.configOf(server);
          if (c != null) {
            await app.deleteConfig(c);
          } else {
            await app.deleteMyServer(server);
          }
        }
    }
  }
}

/// Bottom sheet: paste / clipboard / file / SSH form.
Future<void> showAddSheet(BuildContext context, AppState app) async {
  await showModalBottomSheet<void>(
    context: context,
    backgroundColor: Brand.surface,
    isScrollControlled: true,
    shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
    builder: (ctx) => SafeArea(
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 12),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          ListTile(
            leading: const Icon(Icons.content_paste, color: Brand.gold),
            title: Text(t('paste_clipboard')),
            subtitle: Text(t('paste_clipboard_desc'),
                style: const TextStyle(color: Brand.muted, fontSize: 12)),
            onTap: () async {
              Navigator.pop(ctx);
              final data = await Clipboard.getData(Clipboard.kTextPlain);
              if (!context.mounted) return;
              await _add(context, app, data?.text ?? '');
            },
          ),
          ListTile(
            leading: const Icon(Icons.edit_note, color: Brand.gold),
            title: Text(t('type_link')),
            onTap: () async {
              Navigator.pop(ctx);
              final text = await askText(context, t('type_link'),
                  hint: 'vless://…  vmess://…  trojan://…  ss://…  ssh://…  {JSON}',
                  multiline: true);
              if (text != null && context.mounted) await _add(context, app, text);
            },
          ),
          ListTile(
            leading: const Icon(Icons.file_open_outlined, color: Brand.gold),
            title: Text(t('import_file')),
            subtitle: Text(t('import_file_desc'),
                style: const TextStyle(color: Brand.muted, fontSize: 12)),
            onTap: () async {
              Navigator.pop(ctx);
              final files = await FilePicker.pickFiles();
              if (files.isEmpty || !context.mounted) return;
              final bytes = await files.first.xFile.readAsBytes();
              if (!context.mounted) return;
              final text = utf8.decode(bytes, allowMalformed: true);
              if (MkrFile.looksLike(text)) {
                await openMkrText(context, app, text);
              } else {
                await _add(context, app, text);
              }
            },
          ),
          if (app.backend.enabled)
            ListTile(
              leading: const Icon(Icons.note_add_outlined, color: Brand.gold),
              title: Text(t('config_files')),
              subtitle: Text(t('config_files_desc'),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              onTap: () {
                Navigator.pop(ctx);
                Navigator.push(context, MaterialPageRoute(
                    builder: (_) => ConfigScreen(app: app, admin: app.isAdmin)));
              },
            ),
          ListTile(
            leading: const Icon(Icons.terminal, color: Brand.gold),
            title: Text(t('create_ssh')),
            subtitle: Text(t('create_ssh_desc'),
                style: const TextStyle(color: Brand.muted, fontSize: 12)),
            onTap: () {
              Navigator.pop(ctx);
              Navigator.push(context,
                  MaterialPageRoute(builder: (_) => SshFormScreen(app: app)));
            },
          ),
        ]),
      ),
    ),
  );
}

Future<void> _add(BuildContext context, AppState app, String text) async {
  if (MkrFile.looksLike(text)) return openMkrText(context, app, text);
  try {
    final n = await app.addLinks(text);
    if (context.mounted) toast(context, t('configs_added', [n]));
  } catch (e) {
    if (context.mounted) toastError(context, e);
  }
}

/// Form to create or edit an SSH configuration (direct, payload, SSL/SNI).
/// What the SSH form returns in admin mode (a server sent to all users).
class AdminSshServer {
  const AdminSshServer(this.name, this.link, this.country, this.sort, this.enabled);
  final String name, link, country;
  final int sort;
  final bool enabled;
}

class SshFormScreen extends StatefulWidget {
  const SshFormScreen(
      {super.key, required this.app, this.existing, this.admin, this.adminMode = false,
       this.pickOnly = false});
  final AppState app;
  final VpnServer? existing;

  /// Admin mode: the form returns an [AdminSshServer] instead of saving on
  /// this phone. [admin] is the server being edited (null for a new one).
  final bool adminMode;
  final Map<String, dynamic>? admin;

  /// Returns the settings (an [AdminSshServer]) without saving them: used to
  /// put new SSH settings in a config file.
  final bool pickOnly;

  @override
  State<SshFormScreen> createState() => _SshFormScreenState();
}

class _SshFormScreenState extends State<SshFormScreen> {
  final _name = TextEditingController();
  final _host = TextEditingController();
  final _port = TextEditingController(text: '22');
  final _user = TextEditingController();
  final _pass = TextEditingController();
  final _key = TextEditingController();
  final _proxy = TextEditingController();
  final _payload = TextEditingController();
  final _sni = TextEditingController();
  final _country = TextEditingController();
  final _sort = TextEditingController(text: '0');
  bool _enabled = true;
  bool _tls = false;
  bool _showPass = false;

  static const _examplePayload =
      'GET / HTTP/1.1[crlf]Host: [host][crlf]Upgrade: websocket[crlf]'
      'Connection: Upgrade[crlf]User-Agent: [ua][crlf][crlf]';

  @override
  void initState() {
    super.initState();
    final a = widget.admin;
    if (a != null) {
      _country.text = '${a['country'] ?? ''}';
      _sort.text = '${a['sort'] ?? 0}';
      _enabled = a['enabled'] != false;
    }
    final e = widget.existing ??
        (a != null
            ? VpnServer(id: '${a['id']}', name: '${a['name']}', link: '${a['link']}')
            : null);
    if (e != null && Links.protocolOf(e.link) == 'ssh') {
      final s = SshSettings.parse(e.link);
      _name.text = e.name;
      _host.text = s.host;
      _port.text = '${s.port}';
      _user.text = s.user;
      _pass.text = s.password;
      _key.text = s.privateKey;
      _proxy.text = s.useProxy ? '${s.proxyHost}:${s.proxyPort}' : '';
      _payload.text = s.payload;
      _sni.text = s.sni;
      _tls = s.tls;
    }
  }

  Future<void> _save() async {
    final port = int.tryParse(_port.text.trim()) ?? 0;
    if (_host.text.trim().isEmpty) return toast(context, t('missing_address'), error: true);
    if (port <= 0 || port > 65535) return toast(context, t('bad_port'), error: true);
    if (_user.text.trim().isEmpty) return toast(context, t('ssh_missing_user'), error: true);
    if (_pass.text.isEmpty && _key.text.trim().isEmpty) {
      return toast(context, t('ssh_missing_auth'), error: true);
    }
    final name = _name.text.trim().isEmpty ? 'SSH ${_host.text.trim()}' : _name.text.trim();
    final link = SshSettings.build(
      name: name,
      host: _host.text.trim(),
      port: port,
      user: _user.text.trim(),
      password: _pass.text,
      privateKey: _key.text,
      proxy: _proxy.text,
      payload: _payload.text,
      sni: _sni.text,
      tls: _tls,
    );
    try {
      Links.validate(link);
      if (widget.adminMode || widget.pickOnly) {
        Navigator.pop(
            context,
            AdminSshServer(name, link, _country.text.trim(),
                int.tryParse(_sort.text.trim()) ?? 0, _enabled));
        return;
      }
      if (widget.existing != null) {
        await widget.app.updateMyServer(VpnServer(
            id: widget.existing!.id, name: name, link: link));
      } else {
        await widget.app.addLinks(link, name: name);
      }
      if (mounted) Navigator.pop(context);
    } catch (e) {
      if (mounted) toastError(context, e);
    }
  }

  Widget _field(TextEditingController c, String label,
          {String? hint, TextInputType? type, bool secret = false, int lines = 1}) =>
      Padding(
        padding: const EdgeInsets.only(bottom: 12),
        child: TextField(
          controller: c,
          keyboardType: type,
          obscureText: secret && !_showPass,
          minLines: lines,
          maxLines: secret ? 1 : (lines == 1 ? 1 : 8),
          decoration: InputDecoration(
            labelText: label,
            hintText: hint,
            suffixIcon: secret
                ? IconButton(
                    icon: Icon(_showPass ? Icons.visibility_off : Icons.visibility),
                    onPressed: () => setState(() => _showPass = !_showPass),
                  )
                : null,
          ),
        ),
      );

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(
          title: Text(widget.existing == null && widget.admin == null
              ? t('create_ssh')
              : t('edit')),
          actions: [TextButton(onPressed: _save, child: Text(t('save')))],
        ),
        body: ListView(padding: const EdgeInsets.all(16), children: [
          _field(_name, t('name'), hint: t('name_hint')),
          SectionTitle(t('ssh_server')),
          _field(_host, t('ssh_host'), hint: 'ssh.example.com'),
          _field(_port, t('port'), type: TextInputType.number),
          _field(_user, t('username')),
          _field(_pass, t('password'), secret: true),
          _field(_key, t('private_key_optional'),
              hint: '-----BEGIN OPENSSH PRIVATE KEY-----', lines: 3),
          SectionTitle(t('ssh_advanced')),
          _field(_proxy, t('proxy_optional'), hint: '104.16.0.1:80'),
          _field(_payload, t('payload_optional'), hint: _examplePayload, lines: 3),
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton(
              onPressed: () => setState(() => _payload.text = _examplePayload),
              child: Text(t('use_ws_payload')),
            ),
          ),
          Text(t('payload_help'),
              style: const TextStyle(color: Brand.muted, fontSize: 12)),
          const SizedBox(height: 12),
          SwitchListTile(
            contentPadding: EdgeInsets.zero,
            title: Text(t('ssl_tls')),
            subtitle: Text(t('ssl_tls_desc'),
                style: const TextStyle(color: Brand.muted, fontSize: 12)),
            value: _tls,
            onChanged: (v) => setState(() => _tls = v),
          ),
          if (_tls) _field(_sni, t('sni_optional'), hint: 'www.example.com'),
          if (widget.adminMode) ...[
            SectionTitle(t('admin_server_options')),
            _field(_country, t('country'), hint: '🇨🇲 Cameroun'),
            _field(_sort, t('order'), type: TextInputType.number),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: Text(t('enabled')),
              value: _enabled,
              onChanged: (v) => setState(() => _enabled = v),
            ),
          ],
          const SizedBox(height: 12),
          FilledButton(onPressed: _save, child: Text(t('save'))),
        ]),
      );
}
