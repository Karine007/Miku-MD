import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../services/backend.dart';
import '../services/files.dart';
import '../services/links.dart';
import '../services/mkr.dart';
import '../widgets/common.dart';
import 'servers_screen.dart';

String _gbText(num gb) =>
    gb == 0 ? t('unlimited') : '${gb % 1 == 0 ? gb.toInt() : gb} GB';

/// "Config files": make a .mkr file (server + GB + days) to send to someone,
/// and follow the files already made.
class ConfigScreen extends StatelessWidget {
  const ConfigScreen({super.key, required this.app, this.admin = false});
  final AppState app;
  final bool admin;

  @override
  Widget build(BuildContext context) => DefaultTabController(
        length: admin ? 3 : 2,
        child: Scaffold(
          appBar: AppBar(
            title: Text(t('config_files')),
            bottom: TabBar(tabs: [
              Tab(text: t('config_create')),
              Tab(text: t('config_mine')),
              if (admin) Tab(text: t('config_all')),
            ]),
          ),
          body: TabBarView(children: [
            _CreateTab(app: app),
            _FilesTab(app: app, all: false),
            if (admin) _FilesTab(app: app, all: true),
          ]),
        ),
      );
}

class _CreateTab extends StatefulWidget {
  const _CreateTab({required this.app});
  final AppState app;

  @override
  State<_CreateTab> createState() => _CreateTabState();
}

class _CreateTabState extends State<_CreateTab> with AutomaticKeepAliveClientMixin {
  final _name = TextEditingController();
  final _gb = TextEditingController(text: '10');
  final _days = TextEditingController(text: '30');
  List<Map<String, dynamic>> _planServers = [];
  String? _source; // 'plan:<id>', 'own:<id>', 'new'
  AdminSshServer? _newSsh;
  bool _busy = false;

  AppState get app => widget.app;

  @override
  bool get wantKeepAlive => true;

  bool get _canUsePlanServers => app.isAdmin || app.reseller?['enabled'] == true;

  @override
  void initState() {
    super.initState();
    if (_canUsePlanServers) _loadPlanServers();
    final own = app.myServers;
    if (own.isNotEmpty) _source = 'own:${own.first.id}';
  }

  Future<void> _loadPlanServers() async {
    try {
      final list = await app.backend.configServers();
      if (!mounted) return;
      setState(() {
        _planServers = list;
        if (_source == null && list.isNotEmpty) _source = 'plan:${list.first['id']}';
      });
    } catch (_) {}
  }

  Future<void> _newSshSettings() async {
    final r = await Navigator.push<AdminSshServer>(context,
        MaterialPageRoute(builder: (_) => SshFormScreen(app: app, pickOnly: true)));
    if (r == null || !mounted) return;
    setState(() {
      _newSsh = r;
      _source = 'new';
      if (_name.text.trim().isEmpty) _name.text = r.name;
    });
  }

  Future<void> _create() async {
    final gb = double.tryParse(_gb.text.replaceAll(',', '.'));
    final days = int.tryParse(_days.text.trim());
    final src = _source;
    if (gb == null || gb < 0 || days == null || days < 1 || src == null) {
      return toast(context, t('check_fields'), error: true);
    }
    String? serverId, link;
    if (src.startsWith('plan:')) {
      serverId = src.substring(5);
    } else if (src == 'new') {
      link = _newSsh?.link;
    } else {
      link = app.myServers.where((s) => 'own:${s.id}' == src).firstOrNull?.link;
    }
    if (serverId == null && (link == null || link.isEmpty)) {
      return toast(context, t('config_pick_server'), error: true);
    }
    final name = _name.text.trim().isEmpty
        ? '${_gbText(gb)} · $days ${t('days_short')}'
        : _name.text.trim();
    setState(() => _busy = true);
    try {
      final r = await app.backend.createConfig(
          name: name, serverId: serverId, link: link, gb: gb, days: days);
      final f = MkrFile(
        id: '${r['id']}',
        token: '${r['token']}',
        name: name,
        gb: gb,
        days: days,
        link: link, // plan servers: the phone gets the settings online
      );
      app.storage.madeFiles = app.storage.madeFiles..[f.id] = f.encode();
      if (serverId != null) unawaited(app.refresh().catchError((_) {}));
      if (mounted) await showMadeFile(context, app, f);
    } catch (e) {
      if (mounted) toastError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final own = app.myServers;
    final reseller = app.reseller;
    final isPlan = _source?.startsWith('plan:') == true;
    final items = <DropdownMenuItem<String>>[
      for (final s in _planServers)
        DropdownMenuItem(
          value: 'plan:${s['id']}',
          child: Text('⭐ ${s['name']}${'${s['country'] ?? ''}'.isEmpty ? '' : ' · ${s['country']}'}',
              overflow: TextOverflow.ellipsis),
        ),
      for (final s in own)
        DropdownMenuItem(
          value: 'own:${s.id}',
          child: Text('${s.name} · ${s.protocol.toUpperCase()}', overflow: TextOverflow.ellipsis),
        ),
      if (_newSsh != null)
        DropdownMenuItem(
          value: 'new',
          child: Text('🆕 ${_newSsh!.name} · SSH', overflow: TextOverflow.ellipsis),
        ),
    ];
    return ListView(padding: const EdgeInsets.all(16), children: [
      if (_busy) const LinearProgressIndicator(minHeight: 2),
      Text(t('config_intro'), style: const TextStyle(color: Brand.muted)),
      if (reseller != null) ...[
        const SizedBox(height: 8),
        Text(t('stock_left', [formatBytes((reseller['stock_bytes'] as num?) ?? 0)]),
            style: const TextStyle(color: Brand.gold, fontWeight: FontWeight.w600)),
      ],
      SectionTitle(t('config_server')),
      if (items.isEmpty)
        Text(t('config_no_servers'), style: const TextStyle(color: Brand.muted))
      else
        DropdownButtonFormField<String>(
          initialValue: items.any((i) => i.value == _source) ? _source : null,
          isExpanded: true,
          items: items,
          onChanged: (v) => setState(() => _source = v),
          decoration: InputDecoration(labelText: t('config_server')),
        ),
      const SizedBox(height: 8),
      OutlinedButton.icon(
        icon: const Icon(Icons.terminal),
        label: Text(t('config_new_ssh')),
        onPressed: _busy ? null : _newSshSettings,
      ),
      if (isPlan && !app.isAdmin)
        Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Text(t('config_plan_server_stock'),
              style: const TextStyle(color: Brand.muted, fontSize: 12)),
        ),
      SectionTitle(t('config_details')),
      TextField(
        controller: _name,
        decoration: InputDecoration(labelText: t('config_name'), hintText: t('config_name_hint')),
      ),
      const SizedBox(height: 8),
      Row(children: [
        Expanded(
          child: TextField(
            controller: _gb,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: InputDecoration(labelText: t('data_gb_zero_unlimited')),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: TextField(
            controller: _days,
            keyboardType: TextInputType.number,
            decoration: InputDecoration(labelText: t('days')),
          ),
        ),
      ]),
      const SizedBox(height: 8),
      Text(t('config_days_note'), style: const TextStyle(color: Brand.muted, fontSize: 12)),
      const SizedBox(height: 16),
      FilledButton.icon(
        icon: const Icon(Icons.note_add_outlined),
        label: Text(t('config_make')),
        onPressed: _busy ? null : _create,
      ),
    ]);
  }
}

/// After a file is made (or to send it again): share / save buttons.
Future<void> showMadeFile(BuildContext context, AppState app, MkrFile f) async {
  final apk = '${app.settings['apk_url'] ?? ''}'.trim();
  final text = t('config_share_text', [f.name, _gbText(f.gb), f.days]) +
      (apk.isNotEmpty ? '\n${t('share_message_download')} $apk' : '');
  await showModalBottomSheet<void>(
    context: context,
    backgroundColor: Brand.surface,
    builder: (c) => SafeArea(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            const Icon(Icons.description, color: Brand.gold, size: 36),
            const SizedBox(width: 12),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(f.fileName, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                Text('${_gbText(f.gb)} · ${f.days} ${t('days_short')} · ID ${f.id}',
                    style: const TextStyle(color: Brand.muted)),
              ]),
            ),
          ]),
          const SizedBox(height: 8),
          Text(t('config_made_desc'), style: const TextStyle(color: Brand.muted, fontSize: 13)),
          const SizedBox(height: 16),
          FilledButton.icon(
            icon: const Icon(Icons.share),
            label: Text(t('config_send')),
            onPressed: () async {
              try {
                await AppFiles.share(f, text);
              } catch (e) {
                if (c.mounted) toast(c, t('share_failed'), error: true);
              }
            },
          ),
          const SizedBox(height: 8),
          OutlinedButton.icon(
            icon: const Icon(Icons.download),
            label: Text(t('config_save_phone')),
            onPressed: () async {
              try {
                final where = await AppFiles.save(f);
                if (c.mounted) toast(c, t('config_saved_at', [where]));
              } catch (e) {
                if (c.mounted) toast(c, t('config_save_failed'), error: true);
              }
            },
          ),
        ]),
      ),
    ),
  );
}

/// Files made by this phone (or its reseller account), or all files (admin).
class _FilesTab extends StatefulWidget {
  const _FilesTab({required this.app, required this.all});
  final AppState app;
  final bool all;

  @override
  State<_FilesTab> createState() => _FilesTabState();
}

class _FilesTabState extends State<_FilesTab> with AutomaticKeepAliveClientMixin {
  List<Map<String, dynamic>>? _list;
  String? _error;
  String _search = '';

  @override
  bool get wantKeepAlive => true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final b = widget.app.backend;
      final l = widget.all ? await b.adminConfigs(_search) : await b.myConfigs();
      if (mounted) setState(() { _list = l; _error = null; });
    } catch (e) {
      if (mounted) setState(() => _error = e is BackendException ? t(e.code) : '$e');
    }
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final list = _list;
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(padding: const EdgeInsets.all(12), children: [
        if (widget.all) ...[
          TextField(
            decoration: InputDecoration(
                prefixIcon: const Icon(Icons.search), hintText: t('config_search'), isDense: true),
            onSubmitted: (v) {
              _search = v;
              _load();
            },
          ),
          const SizedBox(height: 8),
        ],
        if (_error != null) Text(_error!, style: const TextStyle(color: Brand.red)),
        if (list == null && _error == null)
          const Padding(padding: EdgeInsets.all(24), child: Center(child: CircularProgressIndicator())),
        if (list != null && list.isEmpty) Text(t('config_none')),
        for (final c in list ?? const <Map<String, dynamic>>[]) _row(c),
      ]),
    );
  }

  Widget _row(Map<String, dynamic> c) {
    final used = (c['data_used'] as num?) ?? 0;
    final limit = (c['data_limit'] as num?) ?? 0;
    final expires = DateTime.tryParse('${c['expires_at']}');
    final device = c['device_id'];
    final revoked = c['revoked'] == true;
    final active = c['active'] == true;
    final made = widget.app.storage.madeFiles['${c['id']}'];
    final status = revoked
        ? t('config_status_revoked')
        : device == null
            ? t('config_status_waiting')
            : active
                ? t('config_status_used_by', [device])
                : t('config_status_ended', [device]);
    final by = widget.all
        ? (c['reseller'] != null ? '${t('reseller')}: ${c['reseller']}' : '${c['created_by'] ?? ''}')
        : '';
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: CardBox(
        padding: const EdgeInsets.fromLTRB(16, 12, 4, 12),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text('${c['name']}', style: const TextStyle(fontWeight: FontWeight.bold)),
              Text('ID ${c['id']}${'${c['server']}'.isNotEmpty ? ' · ⭐ ${c['server']}' : ''}',
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              const SizedBox(height: 4),
              Text(status,
                  style: TextStyle(
                      fontSize: 13,
                      color: revoked ? Brand.red : (active && device != null ? Brand.green : Brand.muted))),
              if (limit > 0) ...[
                const SizedBox(height: 4),
                ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: LinearProgressIndicator(
                    value: (used / limit).clamp(0, 1).toDouble(),
                    minHeight: 5,
                    backgroundColor: Brand.surface2,
                    color: used >= limit ? Brand.red : Brand.gold,
                  ),
                ),
              ],
              const SizedBox(height: 4),
              Text(
                '${limit > 0 ? t('data_used_of', [formatBytes(used), formatBytes(limit)]) : t('data_used_unlimited', [formatBytes(used)])}'
                ' · ${expires != null ? t('config_until', [formatDate(expires.toLocal())]) : '${c['days']} ${t('days_short')}'}'
                '${by.isNotEmpty ? '\n$by' : ''}',
                style: const TextStyle(color: Brand.muted, fontSize: 12),
              ),
            ]),
          ),
          PopupMenuButton<String>(
            onSelected: (v) => _menu(v, c, made),
            itemBuilder: (_) => [
              if (made != null && !revoked)
                PopupMenuItem(value: 'send', child: Text(t('config_send'))),
              PopupMenuItem(value: 'copy', child: Text(t('copy_id'))),
              if (!revoked) PopupMenuItem(value: 'revoke', child: Text(t('config_revoke'))),
            ],
          ),
        ]),
      ),
    );
  }

  Future<void> _menu(String v, Map<String, dynamic> c, String? made) async {
    switch (v) {
      case 'send':
        await showMadeFile(context, widget.app, MkrFile.decode(made!));
      case 'copy':
        await copyText(context, '${c['id']}');
      case 'revoke':
        if (!await confirm(context, t('config_revoke'), t('config_revoke_confirm', [c['name']]))) return;
        try {
          await widget.app.backend.revokeConfig('${c['id']}');
          await _load();
          unawaited(widget.app.refresh().catchError((_) {}));
        } catch (e) {
          if (mounted) toastError(context, e);
        }
    }
  }
}

/// Asks, then imports a config file's text. Used when a .mkr file is opened
/// with the app or picked inside it.
Future<void> openMkrText(BuildContext context, AppState app, String text) async {
  final MkrFile f;
  try {
    f = MkrFile.decode(text);
  } catch (e) {
    toast(context, t('mkr_not_ours'), error: true);
    return;
  }
  final ok = await confirm(context, t('mkr_import_title'),
      t('mkr_import_body', [f.name, _gbText(f.gb), f.days]));
  if (!ok || !context.mounted) return;
  try {
    final c = await app.importMkr(text);
    if (context.mounted) toast(context, t('mkr_imported', [c.name]));
  } catch (e) {
    if (context.mounted) toastError(context, e);
  }
}

/// "1.2 GB of 10 GB · until 12/01" for an imported file.
String importedConfigText(AppState app, VpnServer s) {
  final c = app.configOf(s);
  if (c == null) return '';
  final why = app.configEndReason(c);
  if (why != null) return t(why);
  final used = c.dataUsed + app.configUnreported(c.id);
  final usage = c.dataLimit > 0
      ? t('data_used_of', [formatBytes(used), formatBytes(c.dataLimit)])
      : t('data_used_unlimited', [formatBytes(used)]);
  final until = c.expiresAt != null
      ? t('config_until', [formatDate(c.expiresAt!.toLocal())])
      : t('config_not_checked');
  return '$usage · $until';
}
