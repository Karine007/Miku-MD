import 'dart:async';
import 'dart:ui' show PlatformDispatcher;

import 'package:material_ui/material_ui.dart';

import 'config.dart';
import 'i18n.dart';
import 'screens/home_screen.dart';
import 'screens/plan_screen.dart';
import 'screens/servers_screen.dart';
import 'screens/settings_screen.dart';
import 'services/ads.dart';
import 'services/app_state.dart';
import 'services/backend.dart';
import 'widgets/common.dart';
import 'screens/config_screen.dart';
import 'services/files.dart';

Future<void> main() async {
  runZonedGuarded(_start, (e, st) => debugPrint('Uncaught: $e'));
}

Future<void> _start() async {
  WidgetsFlutterBinding.ensureInitialized();
  try {
    // Never let the backend hold up start-up: without it the app still
    // works with the user's own links, and it retries later.
    await Backend.init().timeout(const Duration(seconds: 8));
  } catch (_) {}
  try {
    final app = await AppState.create().timeout(const Duration(seconds: 15));
    runApp(MrKApp(app: app));
  } catch (e, st) {
    runApp(_StartupError(message: '$e\n\n$st'));
  }
}

/// Shown instead of a blank screen if start-up fails, so the user can
/// send a screenshot.
class _StartupError extends StatelessWidget {
  const _StartupError({required this.message});
  final String message;

  @override
  Widget build(BuildContext context) => MaterialApp(
        debugShowCheckedModeBanner: false,
        home: Scaffold(
          backgroundColor: Brand.bg,
          body: SafeArea(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(20),
              child: SelectableText(
                'Mr. K VPN could not start.\nPlease send a screenshot of this screen.\n\n$message',
                style: const TextStyle(color: Colors.white),
              ),
            ),
          ),
        ),
      );
}

class MrKApp extends StatelessWidget {
  const MrKApp({super.key, required this.app});
  final AppState app;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: app,
        builder: (context, _) {
          final pref = app.storage.language;
          I18n.lang = pref.isNotEmpty
              ? pref
              : (PlatformDispatcher.instance.locale.languageCode == 'fr' ? 'fr' : 'en');
          return MaterialApp(
            title: AppConfig.appName,
            debugShowCheckedModeBanner: false,
            theme: _theme(),
            home: HomeShell(app: app),
          );
        },
      );

  ThemeData _theme() {
    final scheme = ColorScheme.fromSeed(
      seedColor: Brand.gold,
      brightness: Brightness.dark,
      primary: Brand.gold,
      onPrimary: Colors.black,
      surface: Brand.bg,
    );
    return ThemeData(
      colorScheme: scheme,
      scaffoldBackgroundColor: Brand.bg,
      appBarTheme: const AppBarTheme(
          backgroundColor: Brand.bg, surfaceTintColor: Colors.transparent),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: Brand.surface,
        indicatorColor: Brand.gold.withValues(alpha: 0.2),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: Brand.surface2,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide.none,
        ),
      ),
      dialogTheme: const DialogThemeData(backgroundColor: Brand.surface),
    );
  }
}

class HomeShell extends StatefulWidget {
  const HomeShell({super.key, required this.app});
  final AppState app;

  @override
  State<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends State<HomeShell> {
  int _tab = 0;

  @override
  void initState() {
    super.initState();
    // Consent form (EU/UK only) and AdMob start once the screen is up.
    WidgetsBinding.instance.addPostFrameCallback((_) {
      Ads.instance.start(widget.app).catchError((_) {});
      // Config files (.mkr) opened with the app.
      AppFiles.listen(_openFile);
      AppFiles.takePending().then((t) {
        if (t != null) _openFile(t);
      });
    });
  }

  Future<void> _openFile(String text) async {
    if (!mounted) return;
    if (text.trim().isEmpty) return toast(context, t('mkr_not_ours'), error: true);
    await openMkrText(context, widget.app, text);
    if (mounted) setState(() => _tab = 0);
  }

  @override
  Widget build(BuildContext context) {
    final app = widget.app;
    final pages = [
      HomeScreen(app: app, onOpenTab: (i) => setState(() => _tab = i)),
      ServersScreen(app: app),
      PlanScreen(app: app),
      SettingsScreen(app: app),
    ];
    return Scaffold(
      appBar: AppBar(
        titleSpacing: 16,
        title: Row(children: [
          const _Logo(size: 32),
          const SizedBox(width: 10),
          Text(AppConfig.appName,
              style: const TextStyle(fontWeight: FontWeight.bold, letterSpacing: 0.5)),
        ]),
        actions: [
          if (app.state == VpnState.connected)
            const Padding(
              padding: EdgeInsets.only(right: 16),
              child: Icon(Icons.shield, color: Brand.green),
            ),
        ],
      ),
      body: SafeArea(child: IndexedStack(index: _tab, children: pages)),
      bottomNavigationBar: Column(mainAxisSize: MainAxisSize.min, children: [
        if (_tab == 0) AdBanner(app: app, onHouseTap: () => setState(() => _tab = 2)),
        NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) => setState(() => _tab = i),
        destinations: [
          NavigationDestination(
              icon: const Icon(Icons.power_settings_new), label: t('tab_home')),
          NavigationDestination(icon: const Icon(Icons.dns_outlined), label: t('tab_servers')),
          NavigationDestination(
              icon: const Icon(Icons.workspace_premium_outlined), label: t('tab_plan')),
          NavigationDestination(
              icon: const Icon(Icons.settings_outlined), label: t('tab_settings')),
        ],
      ),
      ]),
    );
  }
}

class _Logo extends StatelessWidget {
  const _Logo({required this.size});
  final double size;

  @override
  Widget build(BuildContext context) => Container(
        width: size,
        height: size,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(size * 0.28),
          gradient: const LinearGradient(
            colors: [Color(0xFFFFD54F), Brand.gold],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),
        ),
        alignment: Alignment.center,
        child: Text('K',
            style: TextStyle(
                color: Colors.black,
                fontWeight: FontWeight.w900,
                fontSize: size * 0.6)),
      );
}
