import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../widgets/common.dart';

/// "X used of Y" for a plan, or "X used · Unlimited". Empty without a plan.
String planUsageText(Map<String, dynamic> u) {
  if (u['plan'] == null) return '';
  final used = (u['data_used'] as num?) ?? 0;
  final limit = (u['data_limit'] as num?) ?? 0;
  return limit > 0
      ? t('data_used_of', [formatBytes(used), formatBytes(limit)])
      : t('data_used_unlimited', [formatBytes(used)]);
}

/// Admin "Users" tab: every phone with its plan, data used and last visit.
class AdminUsersTab extends StatefulWidget {
  const AdminUsersTab({super.key, required this.app});
  final AppState app;

  @override
  State<AdminUsersTab> createState() => _AdminUsersTabState();
}

class _AdminUsersTabState extends State<AdminUsersTab>
    with AutomaticKeepAliveClientMixin {
  List<Map<String, dynamic>>? _users;
  String _sort = 'recent';
  String _search = '';
  String? _error;
  Timer? _debounce;

  @override
  bool get wantKeepAlive => true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _debounce?.cancel();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final list = await widget.app.backend.adminUsers(_search, _sort);
      if (mounted) setState(() { _users = list; _error = null; });
    } catch (e) {
      if (mounted) setState(() => _error = '$e');
    }
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final users = _users;
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(padding: const EdgeInsets.all(12), children: [
        TextField(
          decoration: InputDecoration(
              prefixIcon: const Icon(Icons.search),
              hintText: t('users_search'),
              isDense: true),
          onChanged: (v) {
            _search = v;
            _debounce?.cancel();
            _debounce = Timer(const Duration(milliseconds: 500), _load);
          },
        ),
        const SizedBox(height: 8),
        Wrap(spacing: 8, children: [
          for (final s in const ['recent', 'usage', 'connected'])
            ChoiceChip(
              label: Text(t('users_sort_$s')),
              selected: _sort == s,
              onSelected: (_) {
                setState(() => _sort = s);
                _load();
              },
            ),
        ]),
        const SizedBox(height: 8),
        Text(t('users_desc'), style: const TextStyle(color: Brand.muted, fontSize: 12)),
        const SizedBox(height: 8),
        if (_error != null) Text(_error!, style: const TextStyle(color: Brand.red)),
        if (users == null && _error == null)
          const Center(child: Padding(
              padding: EdgeInsets.all(24), child: CircularProgressIndicator())),
        if (users != null && users.isEmpty) Text(t('users_none')),
        for (final u in users ?? const <Map<String, dynamic>>[]) _user(u),
      ]),
    );
  }

  Widget _user(Map<String, dynamic> u) {
    final connected = u['connected'] == true;
    final used = (u['data_used'] as num?) ?? 0;
    final limit = (u['data_limit'] as num?) ?? 0;
    final seen = DateTime.tryParse('${u['last_seen']}');
    final hasPlan = u['plan'] != null;
    final active = u['active'] == true;
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: CardBox(
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Icon(Icons.circle, size: 10, color: connected ? Brand.green : Brand.muted),
            const SizedBox(width: 8),
            Expanded(
              child: Text('${u['device_id']}',
                  style: const TextStyle(fontWeight: FontWeight.bold)),
            ),
            IconButton(
              visualDensity: VisualDensity.compact,
              icon: const Icon(Icons.copy, size: 18),
              onPressed: () => copyText(context, '${u['device_id']}'),
            ),
          ]),
          if (connected && u['server'] != null)
            Text('🟢 ${u['server']}', style: const TextStyle(color: Brand.green, fontSize: 12)),
          const SizedBox(height: 4),
          if (hasPlan) ...[
            Text('${u['plan']}${active ? '' : ' · ${t('users_plan_over')}'}',
                style: TextStyle(color: active ? Brand.gold : Brand.muted)),
            const SizedBox(height: 4),
            if (limit > 0)
              ClipRRect(
                borderRadius: BorderRadius.circular(4),
                child: LinearProgressIndicator(
                  value: (used / limit).clamp(0, 1).toDouble(),
                  minHeight: 6,
                  backgroundColor: Brand.surface2,
                  color: used >= limit ? Brand.red : Brand.gold,
                ),
              ),
            const SizedBox(height: 4),
            Text(planUsageText(u), style: const TextStyle(fontSize: 13)),
          ] else
            Text(t('users_no_plan'), style: const TextStyle(color: Brand.muted)),
          const SizedBox(height: 4),
          Text(
            '${t('users_total', [formatBytes((u['total_used'] as num?) ?? 0)])}'
            ' · ${t('users_seen', [seen == null ? '-' : formatDate(seen.toLocal())])}'
            '${u['app_version'] != null ? ' · v${u['app_version']}' : ''}'
            '${((u['referrals'] as num?) ?? 0) > 0 ? ' · ${t('users_referrals', ['${u['referrals']}'])}' : ''}'
            '${u['referred_by'] != null ? ' · ${t('users_referred_by', ['${u['referred_by']}'])}' : ''}',
            style: const TextStyle(color: Brand.muted, fontSize: 12),
          ),
        ]),
      ),
    );
  }
}
