import 'package:material_ui/material_ui.dart';

import '../i18n.dart';
import '../services/app_state.dart';
import '../services/updater.dart';
import 'common.dart';

/// "New version available" card with the in-app download and install.
class UpdateCard extends StatelessWidget {
  const UpdateCard({super.key, required this.app, this.always = false});
  final AppState app;

  /// Show even when there is no update (in the update sheet).
  final bool always;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Updater.instance,
        builder: (context, _) {
          final u = Updater.instance;
          if (!u.available && !always) return const SizedBox.shrink();
          final notes = I18n.lang == 'fr' && u.notesFr.isNotEmpty ? u.notesFr : u.notesEn;
          return Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: CardBox(
              color: Brand.gold.withValues(alpha: 0.12),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(children: [
                  const Icon(Icons.system_update, color: Brand.gold),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      u.available
                          ? t('update_available', [u.latest])
                          : t('update_none', [app.appVersion]),
                      style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                    ),
                  ),
                ]),
                if (u.available && notes.isNotEmpty) ...[
                  const SizedBox(height: 6),
                  Text(notes, style: const TextStyle(color: Brand.muted, fontSize: 13)),
                ],
                if (u.available) ...[
                  const SizedBox(height: 10),
                  ..._body(context, u),
                ],
              ]),
            ),
          );
        },
      );

  List<Widget> _body(BuildContext context, Updater u) {
    switch (u.step) {
      case UpdateStep.downloading:
        return [
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: u.total > 0 ? u.progress : null,
              minHeight: 8,
              backgroundColor: Brand.surface2,
              color: Brand.gold,
            ),
          ),
          const SizedBox(height: 6),
          Text(
            u.total > 0
                ? t('update_downloading', ['${(u.progress * 100).round()}',
                    '${formatBytes(u.downloaded)} / ${formatBytes(u.total)}'])
                : t('update_downloading', ['…', formatBytes(u.downloaded)]),
            style: const TextStyle(fontSize: 13),
          ),
        ];
      case UpdateStep.ready:
        return [
          FilledButton.icon(
            icon: const Icon(Icons.install_mobile),
            label: Text(t('update_install')),
            onPressed: u.install,
          ),
          if (u.message != null) _message(u.message!),
        ];
      case UpdateStep.idle:
      case UpdateStep.failed:
        return [
          FilledButton.icon(
            icon: const Icon(Icons.download),
            label: Text(u.step == UpdateStep.failed ? t('retry') : t('update_now')),
            onPressed: u.download,
          ),
          if (u.message != null) _message(u.message!),
          if (u.step == UpdateStep.failed)
            TextButton(
              onPressed: () => openUrl(context, u.url),
              child: Text(t('update_open_browser')),
            ),
        ];
    }
  }

  Widget _message(String key) => Padding(
        padding: const EdgeInsets.only(top: 8),
        child: Text(t(key),
            style: TextStyle(
                fontSize: 12,
                color: key.endsWith('failed') ? Brand.red : Brand.muted)),
      );
}

/// Settings → Version: checks now and shows the update card.
Future<void> showUpdateSheet(BuildContext context, AppState app) async {
  final check = app.checkUpdate(force: true);
  await showModalBottomSheet<void>(
    context: context,
    backgroundColor: Brand.surface,
    isScrollControlled: true,
    builder: (c) => SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
        child: FutureBuilder<void>(
          future: check,
          builder: (c, snap) => snap.connectionState != ConnectionState.done
              ? Padding(
                  padding: const EdgeInsets.all(24),
                  child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                    const SizedBox(
                        width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2)),
                    const SizedBox(width: 12),
                    Text(t('update_checking')),
                  ]),
                )
              : UpdateCard(app: app, always: true),
        ),
      ),
    ),
  );
}
