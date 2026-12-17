import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../widgets/common.dart';
import 'config_screen.dart';
import 'share_screen.dart';

class PlanScreen extends StatefulWidget {
  const PlanScreen({super.key, required this.app});
  final AppState app;

  @override
  State<PlanScreen> createState() => _PlanScreenState();
}

class _PlanScreenState extends State<PlanScreen> {
  final _code = TextEditingController();
  bool _busy = false;

  AppState get app => widget.app;

  Future<void> _run(Future<void> Function() f, {String? done}) async {
    setState(() => _busy = true);
    try {
      await f();
      if (mounted && done != null) toast(context, done);
    } catch (e) {
      if (mounted) toastError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (!app.backend.enabled) {
      return ListView(padding: const EdgeInsets.all(16), children: [
        CardBox(child: Text(t('no_backend_info'))),
        const SizedBox(height: 12),
        _IdCard(app: app),
      ]);
    }
    final contact = _contactLinks();
    return RefreshIndicator(
      onRefresh: () => _run(app.refresh),
      child: ListView(padding: const EdgeInsets.fromLTRB(16, 0, 16, 32), children: [
        if (_busy) const LinearProgressIndicator(minHeight: 2),
        SectionTitle(t('my_plan')),
        _PlanCard(app: app),
        if (ShareWin.enabled(app)) ...[
          const SizedBox(height: 12),
          ShareWinCard(app: app),
        ],
        SectionTitle(t('activate_code')),
        CardBox(
          child: Row(children: [
            Expanded(
              child: TextField(
                controller: _code,
                textCapitalization: TextCapitalization.characters,
                decoration: InputDecoration(
                    hintText: 'K7P2QX', labelText: t('activation_code')),
              ),
            ),
            const SizedBox(width: 12),
            FilledButton(
              onPressed: _busy
                  ? null
                  : () => _run(() async {
                        if (_code.text.trim().isEmpty) return;
                        await app.applyResult(app.backend.activateCode(_code.text));
                        _code.clear();
                      }, done: t('plan_activated')),
              child: Text(t('activate')),
            ),
          ]),
        ),
        SectionTitle(t('buy_plan')),
        if (app.offers.isEmpty)
          CardBox(
              child: Text(t('no_offers'), style: const TextStyle(color: Brand.muted))),
        for (final o in app.offers)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Material(
              color: Brand.surface,
              borderRadius: BorderRadius.circular(14),
              child: ListTile(
                leading: const Icon(Icons.bolt, color: Brand.gold),
                title: Text('${o['name']}'),
                subtitle: Text(
                  '${(o['data_gb'] as num) == 0 ? t('unlimited') : '${o['data_gb']} GB'}'
                  ' · ${t('n_days', [o['days']])}',
                  style: const TextStyle(color: Brand.muted),
                ),
                trailing: Text('${o['price']} F',
                    style: const TextStyle(
                        color: Brand.gold, fontWeight: FontWeight.bold, fontSize: 16)),
                onTap: () => Navigator.push(context, MaterialPageRoute(
                    builder: (_) => PaymentScreen(app: app, offer: o))),
              ),
            ),
          ),
        if ((app.remote?['pending_payments'] as num? ?? 0) > 0)
          Padding(
            padding: const EdgeInsets.only(top: 4),
            child: Text(t('payment_pending'),
                style: const TextStyle(color: Brand.gold)),
          ),
        SectionTitle(t('my_seller')),
        CardBox(
          child: app.seller != null
              ? Row(children: [
                  const Icon(Icons.storefront, color: Brand.gold),
                  const SizedBox(width: 12),
                  Expanded(
                      child: Text(t('your_seller_is', [
                    (app.seller!['name'] as String?)?.isNotEmpty == true
                        ? app.seller!['name']
                        : app.seller!['id']
                  ]))),
                ])
              : Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(t('seller_code_question')),
                  const SizedBox(height: 8),
                  OutlinedButton(
                    onPressed: () async {
                      final c = await askText(context, t('seller_code'), hint: 'K7P2QX');
                      if (c == null || c.isEmpty) return;
                      await _run(() => app.applyResult(app.backend.joinSeller(c)),
                          done: t('seller_joined'));
                    },
                    child: Text(t('enter_seller_code')),
                  ),
                ]),
        ),
        const SizedBox(height: 12),
        _IdCard(app: app),
        if (contact.isNotEmpty) ...[
          SectionTitle(t('help')),
          Wrap(spacing: 8, runSpacing: 8, children: contact),
        ],
        SectionTitle(t('reseller_space')),
        if (app.reseller != null)
          _ResellerPanel(app: app, run: _run)
        else
          CardBox(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t('reseller_login_desc'), style: const TextStyle(color: Brand.muted)),
              const SizedBox(height: 10),
              FilledButton.icon(
                icon: const Icon(Icons.login),
                label: Text(t('reseller_login')),
                onPressed: _busy ? null : _resellerLogin,
              ),
            ]),
          ),
      ]),
    );
  }

  Future<void> _resellerLogin() async {
    final user = TextEditingController();
    final pass = TextEditingController();
    var show = false;
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(
        builder: (c, set) => AlertDialog(
          title: Text(t('reseller_login')),
          content: Column(mainAxisSize: MainAxisSize.min, children: [
            TextField(
              controller: user,
              autocorrect: false,
              decoration: InputDecoration(labelText: t('username')),
            ),
            TextField(
              controller: pass,
              obscureText: !show,
              decoration: InputDecoration(
                labelText: t('password'),
                suffixIcon: IconButton(
                  icon: Icon(show ? Icons.visibility_off : Icons.visibility),
                  onPressed: () => set(() => show = !show),
                ),
              ),
            ),
          ]),
          actions: [
            TextButton(onPressed: () => Navigator.pop(c, false), child: Text(t('cancel'))),
            FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(t('log_in'))),
          ],
        ),
      ),
    );
    if (ok != true || user.text.trim().isEmpty || pass.text.isEmpty) return;
    await _run(() => app.applyResult(app.backend.resellerLogin(user.text.trim(), pass.text)),
        done: t('reseller_logged_in'));
  }

  List<Widget> _contactLinks() {
    final s = app.settings;
    final wa = app.contactWhatsapp;
    final tg = '${s['telegram'] ?? ''}'.replaceAll('@', '');
    final msg = Uri.encodeComponent(t('help_message', [app.storage.deviceId]));
    return [
      if (wa.isNotEmpty)
        OutlinedButton.icon(
          icon: const Icon(Icons.chat),
          label: const Text('WhatsApp'),
          onPressed: () => openUrl(context, 'https://wa.me/$wa?text=$msg'),
        ),
      if (tg.isNotEmpty)
        OutlinedButton.icon(
          icon: const Icon(Icons.send),
          label: const Text('Telegram'),
          onPressed: () => openUrl(context, 'https://t.me/$tg'),
        ),
    ];
  }
}

class _IdCard extends StatelessWidget {
  const _IdCard({required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) => CardBox(
        child: Row(children: [
          const Icon(Icons.badge_outlined, color: Brand.gold),
          const SizedBox(width: 12),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t('my_id'), style: const TextStyle(color: Brand.muted, fontSize: 12)),
              SelectableText(app.storage.deviceId,
                  style: const TextStyle(
                      fontSize: 18, fontWeight: FontWeight.bold, letterSpacing: 1.5)),
              Text(t('my_id_desc'),
                  style: const TextStyle(color: Brand.muted, fontSize: 12)),
            ]),
          ),
          IconButton(
            icon: const Icon(Icons.copy),
            onPressed: () => copyText(context, app.storage.deviceId),
          ),
        ]),
      );
}

class _PlanCard extends StatelessWidget {
  const _PlanCard({required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) {
    final p = app.plan;
    if (p == null) {
      return CardBox(
          child: Text(t('no_plan_yet'), style: const TextStyle(color: Brand.muted)));
    }
    final limit = (p['data_limit'] as num?)?.toInt() ?? 0;
    final used = app.planUsedBytes;
    final exp = DateTime.tryParse('${p['expires_at']}');
    final active = p['active'] == true;
    final ratio = limit == 0 ? 0.0 : min(1.0, used / limit);
    return CardBox(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(
              child: Text('${p['name']}',
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold))),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
            decoration: BoxDecoration(
              color: (active ? Brand.green : Brand.red).withValues(alpha: 0.15),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Text(active ? t('active') : t('ended'),
                style: TextStyle(color: active ? Brand.green : Brand.red)),
          ),
        ]),
        const SizedBox(height: 14),
        if (limit > 0) ...[
          ClipRRect(
            borderRadius: BorderRadius.circular(6),
            child: LinearProgressIndicator(
              value: ratio,
              minHeight: 10,
              backgroundColor: Brand.surface2,
              color: ratio > 0.9 ? Brand.red : Brand.gold,
            ),
          ),
          const SizedBox(height: 8),
          Text(t('data_used_of', [formatBytes(used), formatBytes(limit)]),
              style: const TextStyle(fontWeight: FontWeight.w500)),
          Text(t('data_left_of', [formatBytes(max(0, limit - used)), formatBytes(limit)]),
              style: const TextStyle(color: Brand.muted, fontSize: 12)),
        ] else
          Text(t('data_used_unlimited', [formatBytes(used)])),
        if (exp != null) ...[
          const SizedBox(height: 6),
          Text(
            '${active ? t('expires_on') : t('expired_on')} ${formatDate(exp)}',
            style: const TextStyle(color: Brand.muted),
          ),
        ],
      ]),
    );
  }
}

class _ResellerPanel extends StatelessWidget {
  const _ResellerPanel({required this.app, required this.run});
  final AppState app;
  final Future<void> Function(Future<void> Function() f, {String? done}) run;

  @override
  Widget build(BuildContext context) {
    final r = app.reseller!;
    final enabled = r['enabled'] == true;
    return CardBox(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        if (!enabled)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Text(t('reseller_disabled'), style: const TextStyle(color: Brand.red)),
          ),
        if (r['username'] != null)
          Row(children: [
            Expanded(
              child: Text(t('reseller_logged_as', [r['username']]),
                  style: const TextStyle(color: Brand.muted)),
            ),
            TextButton(
              onPressed: () async {
                if (!await confirm(context, t('log_out'), t('reseller_logout_confirm'))) return;
                await run(() => app.applyResult(app.backend.resellerLogout()));
              },
              child: Text(t('log_out')),
            ),
          ]),
        Text(t('stock_left', [formatBytes((r['stock_bytes'] as num?) ?? 0)]),
            style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
        const SizedBox(height: 4),
        Text(t('clients_count', [r['clients'] ?? 0]),
            style: const TextStyle(color: Brand.muted)),
        const SizedBox(height: 12),
        Row(children: [
          Expanded(
            child: Text(t('your_invite_code', [r['invite_code']])),
          ),
          IconButton(
            icon: const Icon(Icons.copy),
            onPressed: () => copyText(context, '${r['invite_code']}'),
          ),
        ]),
        Text(t('invite_code_desc'),
            style: const TextStyle(color: Brand.muted, fontSize: 12)),
        const SizedBox(height: 12),
        FilledButton.icon(
          icon: const Icon(Icons.note_add_outlined),
          label: Text(t('config_make_files')),
          onPressed: enabled
              ? () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => ConfigScreen(app: app, admin: app.isAdmin)))
              : null,
        ),
        const SizedBox(height: 8),
        OutlinedButton.icon(
          icon: const Icon(Icons.person_add_alt),
          label: Text(t('activate_client')),
          onPressed: enabled ? () => _activate(context) : null,
        ),
      ]),
    );
  }

  Future<void> _activate(BuildContext context) async {
    final res = await showDialog<_PlanInput>(
        context: context, builder: (_) => const PlanInputDialog(askClient: true));
    if (res == null) return;
    await run(() async {
      await app.backend.resellerActivate(
          client: res.client, name: res.name, gb: res.gb, days: res.days);
      await app.refresh();
    }, done: t('client_activated'));
  }
}

class _PlanInput {
  _PlanInput(this.client, this.name, this.gb, this.days, this.count);
  final String client;
  final String name;
  final double gb;
  final int days;
  final int count;
}

/// Dialog asking for a plan (name, GB, days) and optionally a client ID
/// or a number of codes. Used by resellers and the admin.
class PlanInputDialog extends StatefulWidget {
  const PlanInputDialog({super.key, this.askClient = false, this.askCount = false});
  final bool askClient;
  final bool askCount;

  static Future<({String client, String name, double gb, int days, int count})?> show(
      BuildContext context,
      {bool askClient = false,
      bool askCount = false}) async {
    final r = await showDialog<_PlanInput>(
        context: context,
        builder: (_) => PlanInputDialog(askClient: askClient, askCount: askCount));
    if (r == null) return null;
    return (client: r.client, name: r.name, gb: r.gb, days: r.days, count: r.count);
  }

  @override
  State<PlanInputDialog> createState() => _PlanInputDialogState();
}

class _PlanInputDialogState extends State<PlanInputDialog> {
  final _client = TextEditingController();
  final _name = TextEditingController();
  final _gb = TextEditingController(text: '10');
  final _days = TextEditingController(text: '30');
  final _count = TextEditingController(text: '1');

  @override
  Widget build(BuildContext context) => AlertDialog(
        title: Text(widget.askClient ? t('activate_client') : t('plan_details')),
        content: SingleChildScrollView(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            if (widget.askClient)
              TextField(
                controller: _client,
                textCapitalization: TextCapitalization.characters,
                decoration: InputDecoration(labelText: t('client_id'), hintText: 'MK-XXXX-XXXX'),
              ),
            TextField(
              controller: _name,
              decoration: InputDecoration(labelText: t('plan_name'), hintText: t('plan_name_hint')),
            ),
            TextField(
              controller: _gb,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: InputDecoration(labelText: t('data_gb_zero_unlimited')),
            ),
            TextField(
              controller: _days,
              keyboardType: TextInputType.number,
              decoration: InputDecoration(labelText: t('days')),
            ),
            if (widget.askCount)
              TextField(
                controller: _count,
                keyboardType: TextInputType.number,
                decoration: InputDecoration(labelText: t('how_many_codes')),
              ),
          ]),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: Text(t('cancel'))),
          FilledButton(
            onPressed: () {
              final gb = double.tryParse(_gb.text.replaceAll(',', '.'));
              final days = int.tryParse(_days.text);
              final count = int.tryParse(_count.text) ?? 1;
              if (gb == null || days == null || days < 1 ||
                  (widget.askClient && _client.text.trim().isEmpty)) {
                toast(context, t('check_fields'), error: true);
                return;
              }
              final name = _name.text.trim().isEmpty
                  ? (gb == 0 ? t('unlimited') : '${_gb.text} GB · $days j')
                  : _name.text.trim();
              Navigator.pop(context,
                  _PlanInput(_client.text.trim().toUpperCase(), name, gb, days, count));
            },
            child: Text(t('confirm')),
          ),
        ],
      );
}

/// Mobile Money payment: shows where to send the money, then collects the
/// payer's number and the transaction ID from the SMS for the admin to check.
class PaymentScreen extends StatefulWidget {
  const PaymentScreen({super.key, required this.app, required this.offer});
  final AppState app;
  final Map<String, dynamic> offer;

  @override
  State<PaymentScreen> createState() => _PaymentScreenState();
}

class _PaymentScreenState extends State<PaymentScreen> {
  String _method = 'orange';
  final _phone = TextEditingController();
  final _txn = TextEditingController();
  Uint8List? _shot; // screenshot of the payment message (small JPEG)
  bool _busy = false;

  Future<void> _pick() async {
    try {
      final jpg = await pickScreenshot();
      if (jpg != null && mounted) setState(() => _shot = jpg);
    } catch (e) {
      if (mounted) toastError(context, e);
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.app.settings;
    final number = '${s[_method == 'orange' ? 'orange_number' : 'mtn_number'] ?? ''}';
    final o = widget.offer;
    return Scaffold(
      appBar: AppBar(title: Text(t('buy_plan'))),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        CardBox(
          child: Row(children: [
            const Icon(Icons.bolt, color: Brand.gold),
            const SizedBox(width: 12),
            Expanded(
                child: Text('${o['name']} · ${t('n_days', [o['days']])}',
                    style: const TextStyle(fontWeight: FontWeight.w600))),
            Text('${o['price']} F',
                style: const TextStyle(color: Brand.gold, fontSize: 18,
                    fontWeight: FontWeight.bold)),
          ]),
        ),
        SectionTitle(t('step1_choose_method')),
        SegmentedButton<String>(
          segments: const [
            ButtonSegment(value: 'orange', label: Text('Orange Money')),
            ButtonSegment(value: 'mtn', label: Text('MTN MoMo')),
          ],
          selected: {_method},
          onSelectionChanged: (v) => setState(() => _method = v.first),
        ),
        SectionTitle(t('step2_send_money')),
        CardBox(
          child: number.isEmpty
              ? Text(t('no_payment_number'), style: const TextStyle(color: Brand.red))
              : Row(children: [
                  Expanded(
                    child: Text(t('send_x_to_y', [o['price'], number, s['merchant_name'] ?? '']),
                        style: const TextStyle(fontSize: 15)),
                  ),
                  IconButton(
                      icon: const Icon(Icons.copy),
                      onPressed: () => copyText(context, number)),
                ]),
        ),
        SectionTitle(t('step3_send_proof')),
        CardBox(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(t('payment_screenshot_desc'), style: const TextStyle(color: Brand.muted)),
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
              label: Text(_shot == null ? t('payment_pick_screenshot') : t('share_pick_other')),
              onPressed: _busy ? null : _pick,
            ),
          ]),
        ),
        const SizedBox(height: 12),
        TextField(
          controller: _phone,
          keyboardType: TextInputType.phone,
          decoration: InputDecoration(labelText: t('number_that_paid'), hintText: '6XXXXXXXX'),
        ),
        const SizedBox(height: 12),
        TextField(
          controller: _txn,
          decoration: InputDecoration(
              labelText: t('transaction_id_optional'), helperText: t('transaction_id_help')),
        ),
        const SizedBox(height: 20),
        FilledButton(
          onPressed: _busy || number.isEmpty ? null : _submit,
          child: _busy
              ? const SizedBox(
                  height: 18, width: 18, child: CircularProgressIndicator(strokeWidth: 2))
              : Text(t('send_proof')),
        ),
        const SizedBox(height: 12),
        Text(t('never_share_pin'),
            style: const TextStyle(color: Brand.muted, fontSize: 12)),
      ]),
    );
  }

  Future<void> _submit() async {
    final shot = _shot;
    if (shot == null) {
      toast(context, t('payment_no_image'), error: true);
      return;
    }
    final txn = _txn.text.trim();
    if (_phone.text.replaceAll(RegExp(r'[^0-9]'), '').length < 8 ||
        (txn.isNotEmpty && txn.length < 4)) {
      toast(context, t('check_fields'), error: true);
      return;
    }
    setState(() => _busy = true);
    try {
      await widget.app.applyResult(widget.app.backend.paymentRequest(
        offerId: '${widget.offer['id']}',
        method: _method,
        phone: _phone.text.trim(),
        txnId: txn,
        imageBase64: base64Encode(shot),
      ));
      if (!mounted) return;
      toast(context, t('proof_sent'));
      Navigator.pop(context);
    } catch (e) {
      if (mounted) toastError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }
}
