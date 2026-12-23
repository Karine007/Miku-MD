import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../services/links.dart';
import '../widgets/common.dart';
import 'admin_users.dart';
import 'config_screen.dart';
import 'servers_screen.dart';
import 'connect_tabs.dart' show presetModeLabel;
import 'share_screen.dart';
import 'plan_screen.dart';

/// Admin space: payments to validate, codes, servers, offers, resellers,
/// and app settings. Only shown to phones listed in the `admins` table.
class AdminScreen extends StatefulWidget {
  const AdminScreen({super.key, required this.app});
  final AppState app;

  @override
  State<AdminScreen> createState() => _AdminScreenState();
}

class _AdminScreenState extends State<AdminScreen> {
  Map<String, dynamic>? _data;
  bool _busy = false;

  AppState get app => widget.app;

  Timer? _refresh;

  @override
  void initState() {
    super.initState();
    _load();
    // Keep "Connected now" live while the admin panel is open.
    _refresh = Timer.periodic(const Duration(seconds: 30), (_) async {
      if (_busy || !mounted) return;
      try {
        final d = await app.backend.adminOverview();
        if (mounted) setState(() => _data = d);
      } catch (_) {}
    });
  }

  @override
  void dispose() {
    _refresh?.cancel();
    super.dispose();
  }

  Future<void> _load() => _run(() async {
        final d = await app.backend.adminOverview();
        if (mounted) setState(() => _data = d);
      });

  Future<void> _run(Future<void> Function() f, {String? done, bool reload = false}) async {
    setState(() => _busy = true);
    try {
      await f();
      if (reload) {
        final d = await app.backend.adminOverview();
        if (mounted) setState(() => _data = d);
      }
      if (mounted && done != null) toast(context, done);
    } catch (e) {
      if (mounted) toastError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  /// Payments + share requests waiting for a decision.
  int get _waiting => _list('pending').length + _list('shares').length;

  List<Map<String, dynamic>> _list(String key) =>
      ((_data?[key] as List?) ?? []).cast<Map<String, dynamic>>();

  @override
  Widget build(BuildContext context) => DefaultTabController(
        length: 6,
        child: Scaffold(
          appBar: AppBar(
            title: Text(t('administration')),
            actions: [IconButton(onPressed: _load, icon: const Icon(Icons.refresh))],
            bottom: TabBar(isScrollable: true, tabs: [
              Tab(text: _waiting > 0 ? '${t('payments')} ($_waiting)' : t('payments')),
              Tab(text: t('users')),
              Tab(text: t('codes_and_plans')),
              Tab(text: t('servers')),
              Tab(text: t('offers')),
              Tab(text: t('resellers_and_settings')),
            ]),
          ),
          body: Column(children: [
            if (_busy) const LinearProgressIndicator(minHeight: 2),
            if (_data != null) _stats(),
            Expanded(
              child: _data == null
                  ? const SizedBox()
                  : TabBarView(children: [
                      _payments(),
                      AdminUsersTab(app: app),
                      _codes(),
                      _servers(),
                      _offers(),
                      _resellersAndSettings(),
                    ]),
            ),
          ]),
        ),
      );

  Widget _stats() {
    final s = Map<String, dynamic>.from(_data!['stats'] as Map);
    Widget box(String label, Object? v, {Color? color, VoidCallback? onTap}) => Expanded(
          child: InkWell(
            onTap: onTap,
            borderRadius: BorderRadius.circular(10),
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 4),
              child: Column(children: [
                Text('${v ?? 0}',
                    style: TextStyle(
                        fontSize: 20, fontWeight: FontWeight.bold, color: color)),
                Text(label,
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: Brand.muted, fontSize: 12)),
              ]),
            ),
          ),
        );
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Column(children: [
        Row(children: [
          box('🟢 ${t('stat_connected_now')}', s['connected_now'],
              color: Brand.green, onTap: _showConnected),
          box(t('stat_open_now'), s['open_now']),
          box(t('stat_total_used'), formatBytes((s['total_used'] as num?) ?? 0)),
        ]),
        const SizedBox(height: 6),
        Row(children: [
          box(t('stat_devices'), s['devices']),
          box(t('stat_active_plans'), s['active_plans']),
          box(t('stat_today'), s['online_today']),
        ]),
      ]),
    );
  }

  void _showConnected() {
    final list = _list('connected');
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: Brand.surface,
      isScrollControlled: true,
      builder: (c) => DraggableScrollableSheet(
        expand: false,
        initialChildSize: 0.6,
        builder: (c, scroll) => ListView(controller: scroll, padding: const EdgeInsets.all(16), children: [
          Text(t('connected_list_title', [list.length]),
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          Text(t('connected_list_desc'),
              style: const TextStyle(color: Brand.muted, fontSize: 12)),
          const SizedBox(height: 8),
          if (list.isEmpty) Text(t('connected_none')),
          for (final d in list)
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: const Icon(Icons.circle, color: Brand.green, size: 12),
              title: Text('${d['device_id']}'),
              subtitle: Text(
                  '${d['server'] ?? ''}\n${t('connected_since', [_since('${d['since']}')])}'
                  '${d['app_version'] != null ? ' · v${d['app_version']}' : ''}'
                  '${d['plan'] != null ? '\n${d['plan']}: ${planUsageText(d)}' : ''}',
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              isThreeLine: true,
            ),
        ]),
      ),
    );
  }

  static String _since(String iso) {
    final d = DateTime.tryParse(iso);
    if (d == null) return '-';
    final m = DateTime.now().difference(d.toLocal()).inMinutes;
    if (m < 1) return '< 1 min';
    if (m < 60) return '$m min';
    return '${m ~/ 60} h ${m % 60} min';
  }

  // ------------------------------------------------------------ payments

  Widget _payments() {
    final list = _list('pending');
    final shares = _list('shares');
    final history = _list('share_history');
    return ListView(padding: const EdgeInsets.all(12), children: [
      SectionTitle('${t('share_requests')} (${shares.length})'),
      if (shares.isEmpty)
        Text(t('share_none_waiting'), style: const TextStyle(color: Brand.muted)),
      for (final r in shares) _shareRequest(r),
      SectionTitle('${t('payments')} (${list.length})'),
      if (list.isEmpty)
        Text(t('no_pending_payments'), style: const TextStyle(color: Brand.muted)),
      for (final p in list)
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: CardBox(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text('${p['offer']} · ${p['price']} F',
                  style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              const SizedBox(height: 6),
              Text('${p['method'] == 'orange' ? 'Orange Money' : 'MTN MoMo'} · ${p['payer_phone']}'),
              if (p['txn_id'] != null)
                SelectableText('${t('transaction_id')}: ${p['txn_id']}'),
              Text('${t('client_id')}: ${p['device_id']}',
                  style: const TextStyle(color: Brand.muted)),
              Text(formatDate(DateTime.parse('${p['created_at']}')),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              if (p['has_image'] == true) ...[
                const SizedBox(height: 8),
                OutlinedButton.icon(
                  icon: const Icon(Icons.receipt_long),
                  label: Text(t('payment_view_screenshot')),
                  onPressed: () => showScreenshot(
                      context, () => app.backend.adminPaymentImage('${p['id']}')),
                ),
              ],
              const SizedBox(height: 8),
              Text(t('check_sms_before'), style: const TextStyle(color: Brand.gold, fontSize: 12)),
              const SizedBox(height: 8),
              Row(children: [
                Expanded(
                  child: OutlinedButton(
                    onPressed: () => _run(
                        () => app.backend.decidePayment('${p['id']}', false),
                        reload: true,
                        done: t('rejected')),
                    child: Text(t('reject')),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: FilledButton(
                    onPressed: () => _run(
                        () => app.backend.decidePayment('${p['id']}', true),
                        reload: true,
                        done: t('approved')),
                    child: Text(t('approve')),
                  ),
                ),
              ]),
            ]),
          ),
        ),
      if (history.isNotEmpty) ...[
        SectionTitle(t('share_history')),
        for (final h in history)
          ListTile(
            dense: true,
            contentPadding: EdgeInsets.zero,
            leading: Icon(
                h['status'] == 'approved' ? Icons.check_circle : Icons.cancel,
                color: h['status'] == 'approved' ? Brand.green : Brand.red,
                size: 20),
            title: Text('${h['device_id']}'),
            subtitle: Text(
                '${h['status'] == 'approved' ? t('share_hist_approved', [h['reward_gb'] ?? '']) : t('rejected')}'
                ' · ${formatDate(DateTime.parse('${h['created_at']}').toLocal())}',
                style: const TextStyle(color: Brand.muted, fontSize: 12)),
          ),
      ],
    ]);
  }

  Widget _shareRequest(Map<String, dynamic> r) => Padding(
        padding: const EdgeInsets.only(bottom: 8),
        child: CardBox(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              const Icon(Icons.card_giftcard, color: Brand.gold),
              const SizedBox(width: 8),
              Expanded(
                child: Text(t('share_request_title'),
                    style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
              ),
            ]),
            const SizedBox(height: 6),
            Text('${t('client_id')}: ${r['device_id']}',
                style: const TextStyle(color: Brand.muted)),
            Text(formatDateTime(DateTime.parse('${r['created_at']}').toLocal()),
                style: const TextStyle(color: Brand.muted, fontSize: 12)),
            const SizedBox(height: 8),
            OutlinedButton.icon(
              icon: const Icon(Icons.image_outlined),
              label: Text(t('share_view_screenshot')),
              onPressed: () => showShareScreenshot(context, app, '${r['id']}'),
            ),
            Text(t('share_check_hint'),
                style: const TextStyle(color: Brand.gold, fontSize: 12)),
            const SizedBox(height: 8),
            Row(children: [
              Expanded(
                child: OutlinedButton(
                  onPressed: () => _run(() => app.backend.decideShare('${r['id']}', false),
                      reload: true, done: t('rejected')),
                  child: Text(t('reject')),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: FilledButton(
                  onPressed: () => _run(() => app.backend.decideShare('${r['id']}', true),
                      reload: true, done: t('approved')),
                  child: Text(t('share_approve', [
                    '${(_data?['settings'] as Map?)?['share_reward_gb'] ?? '1'}'
                  ])),
                ),
              ),
            ]),
          ]),
        ),
      );

  // ------------------------------------------------------------ codes

  Widget _codes() => ListView(padding: const EdgeInsets.all(12), children: [
        CardBox(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(t('config_admin_desc')),
            const SizedBox(height: 12),
            FilledButton.icon(
              icon: const Icon(Icons.note_add_outlined),
              label: Text(t('config_files')),
              onPressed: () => Navigator.push(context,
                  MaterialPageRoute(builder: (_) => ConfigScreen(app: app, admin: true))),
            ),
          ]),
        ),
        const SizedBox(height: 12),
        CardBox(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(t('create_codes_desc')),
            const SizedBox(height: 12),
            FilledButton.icon(
              icon: const Icon(Icons.confirmation_number_outlined),
              label: Text(t('create_codes')),
              onPressed: () async {
                final r = await PlanInputDialog.show(context, askCount: true);
                if (r == null) return;
                await _run(() async {
                  final codes = await app.backend.createCodes(
                      name: r.name, gb: r.gb, days: r.days, count: r.count);
                  if (!mounted) return;
                  await showDialog<void>(
                    context: context,
                    builder: (c) => AlertDialog(
                      title: Text(t('codes_created', [codes.length])),
                      content: SelectableText(codes.join('\n'),
                          style: const TextStyle(fontFamily: 'monospace', fontSize: 16)),
                      actions: [
                        TextButton(
                          onPressed: () => copyText(c, codes.join('\n')),
                          child: Text(t('copy_all')),
                        ),
                        FilledButton(onPressed: () => Navigator.pop(c), child: Text(t('ok'))),
                      ],
                    ),
                  );
                });
              },
            ),
          ]),
        ),
        const SizedBox(height: 12),
        CardBox(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(t('grant_plan_desc')),
            const SizedBox(height: 12),
            OutlinedButton.icon(
              icon: const Icon(Icons.person_add_alt),
              label: Text(t('grant_plan')),
              onPressed: () async {
                final r = await PlanInputDialog.show(context, askClient: true);
                if (r == null) return;
                await _run(
                    () => app.backend.grantPlan(
                        client: r.client, name: r.name, gb: r.gb, days: r.days),
                    reload: true,
                    done: t('client_activated'));
              },
            ),
          ]),
        ),
      ]);

  // ------------------------------------------------------------ servers

  Widget _servers() => Scaffold(
        backgroundColor: Colors.transparent,
        floatingActionButton: FloatingActionButton(
          backgroundColor: Brand.gold,
          foregroundColor: Colors.black,
          onPressed: () => _editServer(null),
          child: const Icon(Icons.add),
        ),
        body: ListView(padding: const EdgeInsets.fromLTRB(12, 12, 12, 80), children: [
          SectionTitle(t('mtn_ready_title'),
              trailing: TextButton.icon(
                icon: const Icon(Icons.add),
                label: Text(t('add')),
                onPressed: () => _editPreset(null),
              )),
          Text(t('admin_presets_desc'), style: const TextStyle(color: Brand.muted, fontSize: 12)),
          const SizedBox(height: 8),
          for (final p in _list('presets'))
            Card(
              color: Brand.surface,
              child: ListTile(
                leading: Icon(Icons.bolt,
                    color: p['enabled'] == true ? Brand.gold : Brand.muted),
                title: Text('${p['name']}'),
                subtitle: Text(
                    '${presetModeLabel('${p['mode']}')} · ${p['server']}'
                    ' · ${p['free'] == true ? t('preset_free') : t('preset_plan')}'
                    '${p['mode'] == 'sni' ? '\nSNI: ${p['sni']}' : ''}'
                    '${p['enabled'] == true ? '' : ' · ${t('disabled')}'}',
                    style: const TextStyle(color: Brand.muted)),
                onTap: () => _editPreset(p),
                trailing: IconButton(
                  icon: const Icon(Icons.delete_outline),
                  onPressed: () async {
                    if (await confirm(context, t('delete'),
                        t('delete_config_confirm', [p['name']]))) {
                      await _run(() => app.backend.deletePreset('${p['id']}'), reload: true);
                      await app.refresh();
                    }
                  },
                ),
              ),
            ),
          SectionTitle(t('admin_servers_title')),
          Text(t('admin_servers_desc'), style: const TextStyle(color: Brand.muted)),
          const SizedBox(height: 8),
          for (final s in _list('servers'))
            Card(
              color: Brand.surface,
              child: ListTile(
                leading: Icon(Icons.dns,
                    color: s['enabled'] == true ? Brand.green : Brand.muted),
                title: Text('${s['name']}'),
                subtitle: Text(
                    '${Links.protocolOf('${s['link']}').toUpperCase()} · ${s['country']}'
                    '${s['enabled'] == true ? '' : ' · ${t('disabled')}'}',
                    style: const TextStyle(color: Brand.muted)),
                onTap: () => _editServer(s),
                trailing: IconButton(
                  icon: const Icon(Icons.delete_outline),
                  onPressed: () async {
                    if (await confirm(context, t('delete'),
                        t('delete_config_confirm', [s['name']]))) {
                      await _run(() => app.backend.deleteServer('${s['id']}'),
                          reload: true);
                      await app.refresh();
                    }
                  },
                ),
              ),
            ),
        ]),
      );

  /// Ready configuration: a server + plain SSH / SNI / payload.
  Future<void> _editPreset(Map<String, dynamic>? p) async {
    final servers = _list('servers');
    if (servers.isEmpty) {
      toast(context, t('preset_add_server_first'), error: true);
      return;
    }
    final name = TextEditingController(text: '${p?['name'] ?? ''}');
    final sni = TextEditingController(text: '${p?['sni'] ?? ''}');
    final payload = TextEditingController(text: '${p?['payload'] ?? ''}');
    final proxy = TextEditingController(text: '${p?['proxy'] ?? ''}');
    final pport = TextEditingController(
        text: p == null ? '443' : ((p['port'] as num?) ?? 0) > 0 ? '${p['port']}' : '');
    final sort = TextEditingController(text: '${p?['sort'] ?? 0}');
    var mode = '${p?['mode'] ?? 'sni'}';
    String? serverId = p?['server_id'] as String?;
    var ssl = p?['tls'] == true;
    var free = p?['free'] == true;
    var enabled = p?['enabled'] != false;

    bool fits(Map<String, dynamic> s) {
      final link = '${s['link']}';
      if (mode == 'sni') return Links.supportsSni(link);
      if (mode == 'payload') return true; // payload works with any server
      return Links.protocolOf(link) == 'ssh';
    }

    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(builder: (c, set) {
        // All servers are listed; the ones that do not fit this type are
        // marked and cannot be saved with it.
        final options = servers;
        if (!options.any((s) => s['id'] == serverId)) {
          final good = options.where(fits).toList();
          serverId = (good.isEmpty ? options.first : good.first)['id'] as String;
        }
        final chosen = options.firstWhere((s) => s['id'] == serverId);
        final chosenFits = fits(chosen);
        return AlertDialog(
          title: Text(p == null ? t('preset_new') : t('edit')),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
              TextField(
                  controller: name,
                  decoration: InputDecoration(labelText: t('name'), hintText: 'MTN SNI 1')),
              const SizedBox(height: 12),
              SegmentedButton<String>(
                showSelectedIcon: false,
                segments: [
                  const ButtonSegment(value: 'ssh', label: Text('SSH')),
                  const ButtonSegment(value: 'sni', label: Text('SNI')),
                  ButtonSegment(value: 'payload', label: Text(t('payload'))),
                ],
                selected: {mode},
                onSelectionChanged: (v) => set(() => mode = v.first),
              ),
              const SizedBox(height: 6),
              Text(t('preset_mode_$mode'),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              const SizedBox(height: 8),
              DropdownButtonFormField<String>(
                  key: ValueKey('$mode-$serverId'),
                  initialValue: serverId,
                  isExpanded: true,
                  decoration: InputDecoration(labelText: t('server')),
                  items: [
                    for (final s in options)
                      DropdownMenuItem(
                        value: s['id'] as String,
                        child: Text(
                            '${fits(s) ? '' : '🔒 '}${s['name']} · ${Links.protocolOf('${s['link']}').toUpperCase()}'
                            '${fits(s) ? '' : ' · ${mode == 'sni' ? t('not_for_sni') : t('not_for_payload')}'}',
                            overflow: TextOverflow.ellipsis,
                            style: fits(s) ? null : const TextStyle(color: Brand.muted)),
                      ),
                  ],
                  onChanged: (v) => set(() => serverId = v),
                ),
              if (!chosenFits)
                Padding(
                  padding: const EdgeInsets.only(top: 6),
                  child: Text(mode == 'sni' ? t('sni_needs_tls') : t('preset_needs_ssh'),
                      style: const TextStyle(color: Brand.red, fontSize: 12)),
                ),
              if (mode == 'sni')
                TextField(
                  controller: sni,
                  autocorrect: false,
                  keyboardType: TextInputType.url,
                  decoration: InputDecoration(labelText: t('custom_sni'), hintText: t('sni_hint')),
                ),
              if (mode == 'payload') ...[
                TextField(
                  controller: payload,
                  minLines: 3,
                  maxLines: 8,
                  autocorrect: false,
                  style: const TextStyle(fontFamily: 'monospace', fontSize: 13),
                  decoration: InputDecoration(
                      labelText: t('payload'),
                      hintText: 'GET / HTTP/1.1[crlf]Host: [host][crlf][crlf]'),
                ),
                TextField(
                  controller: pport,
                  keyboardType: TextInputType.number,
                  decoration: InputDecoration(labelText: t('payload_port'), hintText: '443'),
                ),
                TextField(
                  controller: proxy,
                  autocorrect: false,
                  decoration: InputDecoration(
                      labelText: t('payload_proxy'), hintText: '1.2.3.4:8080'),
                ),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: Text(t('payload_ssl')),
                  value: ssl,
                  onChanged: (v) => set(() => ssl = v),
                ),
                if (ssl)
                  TextField(
                    controller: sni,
                    autocorrect: false,
                    decoration: InputDecoration(
                        labelText: t('payload_ssl_sni'), hintText: t('sni_hint')),
                  ),
              ],
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('preset_free_switch')),
                subtitle: Text(free ? t('preset_free_desc') : t('preset_plan_desc'),
                    style: const TextStyle(color: Brand.muted, fontSize: 12)),
                value: free,
                onChanged: (v) => set(() => free = v),
              ),
              TextField(
                  controller: sort,
                  keyboardType: TextInputType.number,
                  decoration: InputDecoration(labelText: t('order'))),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('enabled')),
                value: enabled,
                onChanged: (v) => set(() => enabled = v),
              ),
            ]),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(c, false), child: Text(t('cancel'))),
            FilledButton(
                onPressed: serverId == null || !chosenFits ? null : () => Navigator.pop(c, true),
                child: Text(t('save'))),
          ],
        );
      }),
    );
    if (ok != true || serverId == null || !mounted) return;
    await _run(
        () => app.backend.savePreset(
              id: p?['id'] as String?,
              name: name.text.trim().isEmpty ? t('preset_new') : name.text.trim(),
              serverId: serverId!,
              mode: mode,
              sni: sni.text.trim(),
              payload: payload.text,
              proxy: proxy.text.trim(),
              port: int.tryParse(pport.text.trim()) ?? 0,
              tls: ssl,
              free: free,
              enabled: enabled,
              sort: int.tryParse(sort.text) ?? 0,
            ),
        reload: true,
        done: t('saved'));
    await app.refresh();
  }

  /// New server: choose the SSH form (like the Orange tab) or a link.
  Future<void> _editServer(Map<String, dynamic>? s) async {
    String? kind;
    if (s == null) {
      kind = await showModalBottomSheet<String>(
        context: context,
        backgroundColor: Brand.surface,
        builder: (c) => SafeArea(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            ListTile(
              leading: const Icon(Icons.terminal, color: Brand.gold),
              title: Text(t('admin_add_ssh')),
              subtitle: Text(t('admin_add_ssh_desc'),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              onTap: () => Navigator.pop(c, 'ssh'),
            ),
            ListTile(
              leading: const Icon(Icons.link, color: Brand.gold),
              title: Text(t('admin_add_link')),
              subtitle: Text(t('admin_add_link_desc'),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
              onTap: () => Navigator.pop(c, 'link'),
            ),
          ]),
        ),
      );
      if (kind == null) return;
    } else {
      kind = Links.protocolOf('${s['link']}') == 'ssh' ? 'ssh' : 'link';
    }
    if (kind == 'ssh') return _editSshServer(s);
    return _editLinkServer(s);
  }

  Future<void> _editSshServer(Map<String, dynamic>? s) async {
    final r = await Navigator.push<AdminSshServer>(
      context,
      MaterialPageRoute(
          builder: (_) => SshFormScreen(app: app, adminMode: true, admin: s)),
    );
    if (r == null || !mounted) return;
    await _run(
        () => app.backend.saveServer(
              id: s?['id'] as String?,
              name: r.name,
              link: r.link,
              country: r.country,
              enabled: r.enabled,
              sort: r.sort,
            ),
        reload: true,
        done: t('saved'));
    await app.refresh();
  }

  Future<void> _editLinkServer(Map<String, dynamic>? s) async {
    final name = TextEditingController(text: '${s?['name'] ?? ''}');
    final link = TextEditingController(text: '${s?['link'] ?? ''}');
    final country = TextEditingController(text: '${s?['country'] ?? ''}');
    final sort = TextEditingController(text: '${s?['sort'] ?? 0}');
    var enabled = s?['enabled'] != false;
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(
        builder: (c, set) => AlertDialog(
          title: Text(s == null ? t('add_server') : t('edit')),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              TextField(controller: name, decoration: InputDecoration(labelText: t('name'))),
              TextField(
                controller: link,
                minLines: 2,
                maxLines: 5,
                decoration: const InputDecoration(
                    labelText: 'Link', hintText: 'vless://… vmess://… trojan://… ss://… ssh://…'),
              ),
              TextField(
                  controller: country,
                  decoration: InputDecoration(labelText: t('country'), hintText: '🇫🇷 France')),
              TextField(
                  controller: sort,
                  keyboardType: TextInputType.number,
                  decoration: InputDecoration(labelText: t('order'))),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('enabled')),
                value: enabled,
                onChanged: (v) => set(() => enabled = v),
              ),
            ]),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(c, false), child: Text(t('cancel'))),
            FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(t('save'))),
          ],
        ),
      ),
    );
    if (ok != true) return;
    try {
      Links.validate(link.text.trim());
    } catch (e) {
      if (mounted) toastError(context, e);
      return;
    }
    await _run(
        () => app.backend.saveServer(
              id: s?['id'] as String?,
              name: name.text.trim().isEmpty ? Links.nameOf(link.text) : name.text.trim(),
              link: link.text.trim(),
              country: country.text.trim(),
              enabled: enabled,
              sort: int.tryParse(sort.text) ?? 0,
            ),
        reload: true,
        done: t('saved'));
    await app.refresh();
  }

  // ------------------------------------------------------------ offers

  Widget _offers() => Scaffold(
        backgroundColor: Colors.transparent,
        floatingActionButton: FloatingActionButton(
          backgroundColor: Brand.gold,
          foregroundColor: Colors.black,
          onPressed: () => _editOffer(null),
          child: const Icon(Icons.add),
        ),
        body: ListView(padding: const EdgeInsets.fromLTRB(12, 12, 12, 80), children: [
          Text(t('admin_offers_desc'), style: const TextStyle(color: Brand.muted)),
          const SizedBox(height: 8),
          for (final o in _list('offers'))
            Card(
              color: Brand.surface,
              child: ListTile(
                leading: Icon(Icons.bolt,
                    color: o['enabled'] == true ? Brand.gold : Brand.muted),
                title: Text('${o['name']}'),
                subtitle: Text(
                    '${o['data_gb']} GB · ${t('n_days', [o['days']])}'
                    '${o['enabled'] == true ? '' : ' · ${t('disabled')}'}',
                    style: const TextStyle(color: Brand.muted)),
                trailing: Text('${o['price']} F'),
                onTap: () => _editOffer(o),
              ),
            ),
        ]),
      );

  Future<void> _editOffer(Map<String, dynamic>? o) async {
    final name = TextEditingController(text: '${o?['name'] ?? ''}');
    final gb = TextEditingController(text: '${o?['data_gb'] ?? 10}');
    final days = TextEditingController(text: '${o?['days'] ?? 30}');
    final price = TextEditingController(text: '${o?['price'] ?? 1000}');
    var enabled = o?['enabled'] != false;
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(
        builder: (c, set) => AlertDialog(
          title: Text(o == null ? t('add_offer') : t('edit')),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              TextField(controller: name, decoration: InputDecoration(labelText: t('plan_name'))),
              TextField(
                  controller: gb,
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  decoration: InputDecoration(labelText: t('data_gb_zero_unlimited'))),
              TextField(
                  controller: days,
                  keyboardType: TextInputType.number,
                  decoration: InputDecoration(labelText: t('days'))),
              TextField(
                  controller: price,
                  keyboardType: TextInputType.number,
                  decoration: InputDecoration(labelText: t('price_fcfa'))),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('enabled')),
                value: enabled,
                onChanged: (v) => set(() => enabled = v),
              ),
            ]),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(c, false), child: Text(t('cancel'))),
            FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(t('save'))),
          ],
        ),
      ),
    );
    if (ok != true) return;
    final g = double.tryParse(gb.text.replaceAll(',', '.'));
    final d = int.tryParse(days.text);
    final p = int.tryParse(price.text);
    if (name.text.trim().isEmpty || g == null || d == null || p == null) {
      if (mounted) toast(context, t('check_fields'), error: true);
      return;
    }
    await _run(
        () => app.backend.saveOffer(
            id: o?['id'] as String?,
            name: name.text.trim(),
            gb: g,
            days: d,
            price: p,
            enabled: enabled),
        reload: true,
        done: t('saved'));
    await app.refresh();
  }

  // ------------------------------------------------------------ resellers + settings

  static const _settingKeys = [
    'orange_number',
    'mtn_number',
    'merchant_name',
    'whatsapp',
    'telegram',
    'whatsapp_channel',
    'whatsapp_group',
    'facebook_page',
    'telegram_community',
    'announcement',
    'latest_version',
    'apk_url',
    'ads_enabled',
    'house_ad_text',
    'share_enabled',
    'share_reward_gb',
    'share_reward_days',
    'share_cooldown_hours',
    'share_link',
    'referral_enabled',
    'referral_reward_gb',
    'referral_reward_days',
    'referral_max_per_month',
    'referral_new_days',
    'admob_banner_id',
    'admob_interstitial_id',
  ];

  Widget _resellersAndSettings() {
    final settings = Map<String, dynamic>.from((_data?['settings'] as Map?) ?? {});
    return ListView(padding: const EdgeInsets.all(12), children: [
      SectionTitle(t('resellers'),
          trailing: TextButton.icon(
            icon: const Icon(Icons.add),
            label: Text(t('add')),
            onPressed: () => _editResellerLogin(null),
          )),
      Text(t('resellers_desc'), style: const TextStyle(color: Brand.muted, fontSize: 12)),
      const SizedBox(height: 8),
      for (final r in _list('resellers'))
        Card(
          color: Brand.surface,
          child: ListTile(
            leading: Icon(Icons.storefront,
                color: r['enabled'] == true ? Brand.gold : Brand.muted),
            title: Text('${(r['name'] as String?)?.isNotEmpty == true ? r['name'] : (r['username'] ?? r['device_id'])}'),
            subtitle: Text(
                '${r['username'] != null ? '${t('username')}: ${r['username']} · ' : ''}'
                '${r['device_id'] ?? t('reseller_not_logged_in')}\n'
                '${t('stock_left', [formatBytes((r['stock_bytes'] as num?) ?? 0)])}',
                style: const TextStyle(color: Brand.muted)),
            isThreeLine: true,
            onTap: () => r['username'] != null || r['device_id'] == null
                ? _editResellerLogin(r)
                : _editReseller(r),
          ),
        ),
      SectionTitle(t('app_settings')),
      for (final k in _settingKeys)
        Card(
          color: Brand.surface,
          child: ListTile(
            title: Text(t('setting_$k')),
            subtitle: Text('${settings[k] ?? ''}'.isEmpty ? '—' : '${settings[k]}',
                style: const TextStyle(color: Brand.muted)),
            trailing: const Icon(Icons.edit, size: 18),
            onTap: () async {
              final v = await askText(context, t('setting_$k'),
                  initial: '${settings[k] ?? ''}', multiline: k == 'announcement');
              if (v == null) return;
              await _run(() => app.backend.setSetting(k, v), reload: true, done: t('saved'));
              await app.refresh();
            },
          ),
        ),
    ]);
  }

  /// Reseller account with a user name and password (logs in on any phone).
  Future<void> _editResellerLogin(Map<String, dynamic>? r) async {
    final name = TextEditingController(text: '${r?['name'] ?? ''}');
    final user = TextEditingController(text: '${r?['username'] ?? ''}');
    final pass = TextEditingController();
    final stock = TextEditingController(text: r == null ? '10' : '0');
    var enabled = r?['enabled'] != false;
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(
        builder: (c, set) => AlertDialog(
          title: Text(r == null ? t('add_reseller') : t('edit')),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              TextField(controller: name, decoration: InputDecoration(labelText: t('name'))),
              TextField(
                controller: user,
                autocorrect: false,
                decoration: InputDecoration(labelText: t('username'), hintText: 'ex: shop.douala'),
              ),
              TextField(
                controller: pass,
                autocorrect: false,
                decoration: InputDecoration(
                    labelText: r == null ? t('password') : t('password_new_optional'),
                    helperText: t('password_min')),
              ),
              TextField(
                controller: stock,
                keyboardType: const TextInputType.numberWithOptions(decimal: true),
                decoration: InputDecoration(labelText: t('add_stock_gb')),
              ),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('enabled')),
                value: enabled,
                onChanged: (v) => set(() => enabled = v),
              ),
              if (r == null)
                Text(t('reseller_login_admin_note'),
                    style: const TextStyle(color: Brand.muted, fontSize: 12)),
            ]),
          ),
          actions: [
            if (r == null)
              TextButton(
                onPressed: () {
                  Navigator.pop(c, false);
                  _editReseller(null);
                },
                child: Text(t('reseller_by_phone')),
              ),
            TextButton(onPressed: () => Navigator.pop(c, false), child: Text(t('cancel'))),
            FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(t('save'))),
          ],
        ),
      ),
    );
    if (ok != true) return;
    final password = pass.text.trim();
    var saved = false;
    await _run(
        () async {
          await app.backend.saveResellerLogin(
              id: r?['id'] as String?,
              name: name.text.trim(),
              username: user.text.trim(),
              password: password,
              addStockGb: double.tryParse(stock.text.replaceAll(',', '.')) ?? 0,
              enabled: enabled,
            );
          saved = true;
        },
        reload: true,
        done: t('saved'));
    if (mounted && saved && r == null && password.isNotEmpty) {
      await copyText(context, '${t('username')}: ${user.text.trim().toLowerCase()}\n${t('password')}: $password',
          done: t('reseller_login_copied'));
    }
  }

  Future<void> _editReseller(Map<String, dynamic>? r) async {
    final id = TextEditingController(text: '${r?['device_id'] ?? ''}');
    final name = TextEditingController(text: '${r?['name'] ?? ''}');
    final stock = TextEditingController(text: '0');
    var enabled = r?['enabled'] != false;
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(
        builder: (c, set) => AlertDialog(
          title: Text(r == null ? t('add_reseller') : t('edit')),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              TextField(
                controller: id,
                enabled: r == null,
                textCapitalization: TextCapitalization.characters,
                decoration: InputDecoration(labelText: t('client_id'), hintText: 'MK-XXXX-XXXX'),
              ),
              TextField(controller: name, decoration: InputDecoration(labelText: t('name'))),
              TextField(
                controller: stock,
                keyboardType: const TextInputType.numberWithOptions(decimal: true),
                decoration: InputDecoration(labelText: t('add_stock_gb')),
              ),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(t('enabled')),
                value: enabled,
                onChanged: (v) => set(() => enabled = v),
              ),
            ]),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(c, false), child: Text(t('cancel'))),
            FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(t('save'))),
          ],
        ),
      ),
    );
    if (ok != true || id.text.trim().isEmpty) return;
    await _run(
        () => app.backend.saveReseller(
              deviceId: id.text.trim(),
              name: name.text.trim(),
              addStockGb: double.tryParse(stock.text.replaceAll(',', '.')) ?? 0,
              enabled: enabled,
            ),
        reload: true,
        done: t('saved'));
  }
}
