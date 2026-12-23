import 'dart:async';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_v2ray_client/flutter_v2ray.dart';
import 'package:material_ui/material_ui.dart';
import 'package:package_info_plus/package_info_plus.dart';

import '../config.dart';
import '../widgets/common.dart' show CommunityCard;
import 'ads.dart';
import 'backend.dart';
import 'payload.dart';
import 'links.dart';
import 'mkr.dart';
import 'ssh_tunnel.dart';
import 'updater.dart';
import 'storage.dart';

enum VpnState { disconnected, connecting, connected, disconnecting }

/// The app's single source of truth: connection, servers, plan, settings.
class AppState extends ChangeNotifier {
  AppState._(this.storage) : backend = Backend(storage);

  /// For widget tests: no VPN engine, no backend calls.
  factory AppState.forTest(Storage storage) => AppState._(storage);

  final Storage storage;
  final Backend backend;

  static Future<AppState> create() async {
    final s = AppState._(await Storage.open());
    await s._init();
    return s;
  }

  // ------------------------------------------------------------ state

  late final V2ray _v2ray = V2ray(onStatusChanged: _onStatus);
  static const _keepAlive = MethodChannel('mrk/keepalive');
  static const _network = EventChannel('mrk/network');
  String _netId = '';
  Timer? _netTimer;

  VpnState state = VpnState.disconnected;
  V2RayStatus status = V2RayStatus();
  VpnServer? connectedServer;
  String? lastError; // i18n key
  String appVersion = '';
  final logs = <String>[];
  final pings = <String, int>{}; // server id -> ms (-1 = failed)
  bool pinging = false;

  Map<String, dynamic>? remote; // last get_status result
  List<VpnServer> myServers = [];
  List<VpnServer> planServers = [];
  List<ImportedConfig> configs = []; // imported .mkr files

  SshTunnel? _ssh;
  PayloadForwarder? _fwd;

  /// Shown under the START button while connected (i18n key), e.g. when
  /// the payload was not accepted and the app connected without it.
  String? notice;
  Timer? _usageTimer;
  int _lastTotal = 0;
  bool _userStopped = false;
  int _reconnects = 0;

  List<VpnServer> get allServers =>
      [...presetServers, ...planServers, ...configServers, ...myServers];

  /// Ready configurations made by the admin (free ones, plus the plan ones
  /// while a plan is active), from the last status.
  List<VpnServer> get presetServers => ((remote?['presets'] as List?) ?? [])
      .map((e) => VpnServer.preset(Map<String, dynamic>.from(e as Map)))
      .where((s) => s.link.isNotEmpty)
      .toList();

  /// Servers from imported config files (settings locked).
  List<VpnServer> get configServers => [
        for (final c in configs)
          VpnServer(id: c.serverId, name: c.name, link: c.link, configId: c.id),
      ];

  ImportedConfig? configOf(VpnServer? s) {
    final id = s?.configId;
    if (id == null) return null;
    return configs.where((c) => c.id == id).firstOrNull;
  }

  int configUnreported(String id) => storage.configUnreported[id] ?? 0;

  /// Why a config file cannot be used now (error code), or null.
  String? configEndReason(ImportedConfig c) => c.endReason(configUnreported(c.id));

  bool _usable(VpnServer s) {
    if (s.fromPlan && !planActive) return false;
    final c = configOf(s);
    return c == null || configEndReason(c) == null;
  }

  VpnServer? get selectedServer {
    final id = storage.selectedServerId;
    final all = allServers;
    if (all.isEmpty) return null;
    return all.firstWhere((s) => s.id == id, orElse: () => all.first);
  }

  Map<String, dynamic>? get plan => remote?['plan'] as Map<String, dynamic>?;
  bool get planActive => plan?['active'] == true;

  /// Plan data used so far, live: what the server counted plus what this
  /// phone counted since its last report.
  int get planUsedBytes =>
      ((plan?['data_used'] as num?)?.toInt() ?? 0) + storage.unreportedBytes;
  bool get isAdmin => remote?['is_admin'] == true;
  bool get needsAdmin => remote?['needs_admin'] == true;
  Map<String, dynamic>? get reseller => remote?['reseller'] as Map<String, dynamic>?;
  Map<String, dynamic>? get seller => remote?['seller'] as Map<String, dynamic>?;
  Map<String, dynamic> get settings =>
      Map<String, dynamic>.from((remote?['settings'] as Map?) ?? const {});
  List<Map<String, dynamic>> get offers =>
      ((remote?['offers'] as List?) ?? []).cast<Map<String, dynamic>>();

  /// WhatsApp number for the contact button: admin setting, else built-in.
  String get contactWhatsapp {
    final fromAdmin = '${settings['whatsapp'] ?? ''}'.replaceAll(RegExp(r'[^0-9]'), '');
    return fromAdmin.isNotEmpty ? fromAdmin : AppConfig.ownerWhatsapp;
  }

  /// Community links for the home page: admin setting, else built-in.
  /// Links put in every shared message, in this order: WhatsApp channel,
  /// WhatsApp group, Facebook, Telegram, then the download link.
  /// Each entry: (i18n label key, url).
  List<(String, String)> get shareLinks {
    String s(String k) => '${settings[k] ?? ''}'.trim();
    final tg = communityTelegram;
    return [
      if (communityWhatsapp.isNotEmpty) ('share_message_channel', communityWhatsapp),
      if (s('whatsapp_group').isNotEmpty) ('share_message_group', s('whatsapp_group')),
      if (s('facebook_page').isNotEmpty) ('share_message_facebook', s('facebook_page')),
      if (tg.isNotEmpty) ('share_message_telegram', CommunityCard.telegramUrl(tg)),
      ('share_message_download', downloadLink),
    ];
  }

  String get communityWhatsapp {
    final v = '${settings['whatsapp_channel'] ?? ''}'.trim();
    return v.isNotEmpty ? v : AppConfig.ownerWhatsappChannel;
  }

  /// Link people use to download the app (admin "share link", else the
  /// admin "APK link", else the public download page).
  String get downloadLink {
    for (final k in ['share_link', 'apk_url']) {
      final v = '${settings[k] ?? ''}'.trim();
      if (v.startsWith('http')) return v;
    }
    return AppConfig.defaultApkUrl;
  }

  String get communityTelegram {
    final v = '${settings['telegram_community'] ?? ''}'.trim();
    return v.isNotEmpty ? v : AppConfig.ownerTelegram;
  }

  bool get updateAvailable => Updater.instance.available;

  // ------------------------------------------------------------ init

  Future<void> _init() async {
    myServers = storage.myServers;
    configs = storage.configs;
    planServers = storage.cachedPlanServers;
    remote = storage.cachedStatus;
    try {
      appVersion = (await PackageInfo.fromPlatform()).version;
    } catch (_) {}
    try {
      await _v2ray.initialize(
        notificationIconResourceType: 'mipmap',
        notificationIconResourceName: 'ic_launcher',
      );
    } catch (e) {
      log('VPN engine init failed: $e');
    }
    unawaited(checkUpdate());
    if (backend.enabled) {
      unawaited(_registerAndRefresh());
    }
    try {
      _network.receiveBroadcastStream().listen((e) => _onNetwork('$e'),
          onError: (_) {});
    } catch (_) {}
  }

  /// The phone switched network (e.g. Wi-Fi to mobile data). The SSH
  /// tunnel's connection belonged to the old network: rebuild it now
  /// instead of waiting a minute for it to time out.
  void _onNetwork(String event) {
    final id = event.substring(event.indexOf(':') + 1);
    final kind = event.split(':').first;
    if (kind == 'none') return; // wait for the next network
    final changed = _netId.isNotEmpty && id != _netId;
    _netId = id;
    if (!changed || state != VpnState.connected || _userStopped) return;
    log('Network changed ($kind)');
    _netTimer?.cancel();
    _netTimer = Timer(const Duration(milliseconds: 1500), () async {
      final ssh = _ssh;
      if (ssh == null || _userStopped) return;
      try {
        await ssh.reconnect();
        log('SSH moved to the new network');
      } catch (e) {
        log('SSH reconnect after network change failed: $e');
        unawaited(_onSshDropped());
      }
    });
  }

  Future<void> _registerAndRefresh() async {
    try {
      await backend.register(appVersion);
      await refresh();
      await _flushUsage();
    } catch (e) {
      log('Backend: $e');
    }
  }

  /// Reloads plan, servers, offers from the backend.
  Future<void> refresh() async {
    if (!backend.enabled) return;
    final st = await backend.status();
    _applyStatus(st);
    unawaited(_syncConfigs());
    unawaited(checkUpdate());
  }

  /// Looks for a new app version (at most every 30 minutes unless forced).
  Future<void> checkUpdate({bool force = false}) => Updater.instance
      .check(currentVersion: appVersion, settings: settings, force: force);

  // ------------------------------------------------------------ config files

  bool _syncingConfigs = false;

  /// Gets the latest data use, expiry and server settings of every
  /// imported config file.
  Future<void> _syncConfigs() async {
    if (_syncingConfigs) return;
    _syncingConfigs = true;
    try {
      await _flushConfigUsage();
      for (final c in configs.toList()) {
        if (c.dead == 'config_used_elsewhere' || c.dead == 'config_not_found') continue;
        await _syncConfig(c);
      }
    } finally {
      _syncingConfigs = false;
    }
  }

  /// Asks the backend about one config file. Returns false when the backend
  /// could not be reached (nothing changed).
  Future<bool> _syncConfig(ImportedConfig c) async {
    try {
      c.apply(await backend.importConfig(c.id, c.token));
    } on BackendException catch (e) {
      const final_ = {
        'config_not_found',
        'config_revoked',
        'config_used_elsewhere',
        'config_server_gone',
      };
      if (!final_.contains(e.code)) return false;
      c.dead = e.code;
    }
    await storage.saveConfigs(configs);
    notifyListeners();
    return true;
  }

  /// Imports a config file (.mkr text). The backend binds it to this phone.
  /// Offline, a file that carries its server settings is kept and checked
  /// as soon as the VPN is on.
  Future<ImportedConfig> importMkr(String text) async {
    final f = MkrFile.decode(text);
    final existing = configs.where((c) => c.id == f.id).firstOrNull;
    final c = existing ??
        ImportedConfig(
          id: f.id,
          token: f.token,
          name: f.name,
          link: f.link ?? '',
          dataLimit: (f.gb * 1073741824).round(),
          dataUsed: 0,
          days: f.days,
        );
    try {
      if (!backend.enabled) throw const BackendException('network_error');
      c.apply(await backend.importConfig(f.id, f.token));
    } on BackendException catch (e) {
      const offline = {'network_error', 'server_error', 'auth_failed'};
      if (!offline.contains(e.code)) rethrow;
      if (c.link.isEmpty) throw const BackendException('config_needs_internet');
      log('Config ${f.id} imported offline; it will be checked once connected');
    }
    if (existing == null) configs.add(c);
    await storage.saveConfigs(configs);
    storage.connectionMode = 'normal';
    storage.selectedServerId = c.serverId;
    notifyListeners();
    return c;
  }

  Future<void> deleteConfig(ImportedConfig c) async {
    configs.removeWhere((e) => e.id == c.id);
    await storage.saveConfigs(configs);
    final m = storage.configUnreported..remove(c.id);
    storage.configUnreported = m;
    notifyListeners();
  }

  /// A config file imported offline is checked through the tunnel once
  /// connected; if the backend refuses it, the VPN stops.
  Future<void> _confirmConfig(ImportedConfig c) async {
    await Future<void>.delayed(const Duration(seconds: 2));
    if (!await _syncConfig(c)) return;
    final why = configEndReason(c);
    if (why != null && configOf(connectedServer)?.id == c.id &&
        state == VpnState.connected) {
      lastError = why;
      await disconnect();
    }
  }

  Future<void> _flushConfigUsage() async {
    if (!backend.enabled) return;
    for (final id in storage.configUnreported.keys.toList()) {
      final bytes = configUnreported(id);
      final c = configs.where((x) => x.id == id).firstOrNull;
      if (c == null) {
        storage.configUnreported = storage.configUnreported..remove(id);
        continue;
      }
      if (bytes <= 0 || !c.activated) continue;
      try {
        final r = await backend.reportConfigUsage(id, bytes);
        final m = storage.configUnreported;
        final left = (m[id] ?? 0) - bytes;
        if (left > 0) {
          m[id] = left;
        } else {
          m.remove(id);
        }
        storage.configUnreported = m;
        c.apply(r);
      } on BackendException catch (e) {
        if (e.code == 'config_not_found') c.dead = 'config_used_elsewhere';
      }
    }
    await storage.saveConfigs(configs);
    notifyListeners();
  }

  void _applyStatus(Map<String, dynamic> st) {
    remote = st;
    storage.cachedStatus = st;
    planServers = ((st['servers'] as List?) ?? [])
        .map((e) => VpnServer.fromJson(
            Map<String, dynamic>.from(e as Map), fromPlan: true))
        .toList();
    storage.savePlanServers(planServers);
    // A plan that ended disconnects plan servers.
    if (!planActive && connectedServer?.fromPlan == true &&
        state == VpnState.connected) {
      lastError = 'plan_ended';
      unawaited(disconnect());
    }
    notifyListeners();
  }

  /// Runs a backend action that returns a new status.
  Future<void> applyResult(Future<Map<String, dynamic>> f) async =>
      _applyStatus(await f);

  // ------------------------------------------------------------ servers

  void selectServer(VpnServer s) {
    storage.selectedServerId = s.id;
    notifyListeners();
  }

  /// Adds every link found in [text]. Returns how many were added.
  Future<int> addLinks(String text, {String? name}) async {
    final links = Links.extract(text);
    if (links.isEmpty) throw const FormatException('no_link_found');
    var added = 0;
    FormatException? firstError;
    for (final l in links) {
      try {
        Links.validate(l);
      } on FormatException catch (e) {
        firstError ??= e;
        continue;
      }
      myServers.add(VpnServer(
        id: 'my-${DateTime.now().microsecondsSinceEpoch}-$added',
        name: (name != null && name.isNotEmpty && links.length == 1)
            ? name
            : Links.nameOf(l),
        link: l.trim(),
      ));
      added++;
    }
    if (added == 0 && firstError != null) throw firstError;
    await storage.saveMyServers(myServers);
    notifyListeners();
    return added;
  }

  Future<void> updateMyServer(VpnServer s) async {
    final i = myServers.indexWhere((e) => e.id == s.id);
    if (i >= 0) myServers[i] = s;
    await storage.saveMyServers(myServers);
    notifyListeners();
  }

  Future<void> deleteMyServer(VpnServer s) async {
    myServers.removeWhere((e) => e.id == s.id);
    await storage.saveMyServers(myServers);
    notifyListeners();
  }

  /// Measures the delay of every server.
  Future<void> pingAll() async {
    if (pinging) return;
    pinging = true;
    notifyListeners();
    await Future.wait(allServers.map((s) async {
      pings[s.id] = await _ping(s);
      notifyListeners();
    }));
    pinging = false;
    notifyListeners();
  }

  Future<int> _ping(VpnServer s) async {
    try {
      if (s.protocol == 'ssh') {
        final ssh = SshSettings.parse(s.link);
        final sw = Stopwatch()..start();
        final sock = await Socket.connect(
            ssh.useProxy ? ssh.proxyHost : ssh.host,
            ssh.useProxy ? ssh.proxyPort : ssh.port,
            timeout: const Duration(seconds: 5));
        sock.destroy();
        return sw.elapsedMilliseconds;
      }
      return await _v2ray
          .getServerDelay(config: Links.buildXrayConfig(s.link))
          .timeout(const Duration(seconds: 10), onTimeout: () => -1);
    } catch (_) {
      return -1;
    }
  }

  // ------------------------------------------------------------ connect

  Future<void> toggle() async {
    if (state == VpnState.connected || state == VpnState.connecting) {
      await disconnect();
    } else {
      await connect();
    }
  }

  /// The SNI to use for this connection, or null in normal mode.
  String? get activeSni {
    final sni = storage.customSni.trim();
    return storage.connectionMode == 'sni' && sni.isNotEmpty ? sni : null;
  }

  /// The payload to send for this connection (MTN tab, payload mode).
  String? get activePayload {
    final p = storage.customPayload;
    return storage.connectionMode == 'payload' && p.trim().isNotEmpty ? p : null;
  }

  /// What a server would connect with: its own ready settings, else the
  /// SNI / payload typed in the MTN tab.
  /// Wrap this connection in SSL/TLS? (SNI mode always; payload mode when
  /// its SSL switch is on.)
  bool tlsFor(VpnServer s) {
    if (s.isPreset) {
      return s.presetMode == 'sni' || (s.presetMode == 'payload' && (s.tls ?? false));
    }
    if (storage.connectionMode == 'sni') return true;
    return storage.connectionMode == 'payload' && storage.customPayloadTls;
  }

  /// The TLS server name (SNI) for this connection, or null to use the host.
  String? sniFor(VpnServer s) {
    if (s.isPreset) {
      if (s.presetMode == 'sni') return s.sni;
      return s.presetMode == 'payload' && (s.tls ?? false) ? s.sni : null;
    }
    if (storage.connectionMode == 'sni') return activeSni;
    if (storage.connectionMode == 'payload' && storage.customPayloadTls) {
      final v = storage.customPayloadSni.trim();
      return v.isEmpty ? null : v;
    }
    return null;
  }

  String? payloadFor(VpnServer s) => s.isPreset ? s.payload : activePayload;
  String proxyFor(VpnServer s) => s.isPreset ? (s.proxy ?? '') : storage.customProxy;

  /// Server port that receives the payload (0 = the server's own port).
  int payloadPortFor(VpnServer s) => s.isPreset ? (s.payloadPort ?? 0) : storage.customPayloadPort;

  bool _fitsMode(VpnServer s) {
    if (activePayload != null) return true; // payload works with any server
    if (activeSni != null) return Links.supportsSni(s.link);
    return true;
  }

  /// Starts a connection in normal mode or custom SNI mode (from the tabs).
  Future<void> startIn(String mode, VpnServer server) async {
    storage.connectionMode = mode;
    selectServer(server);
    if (state == VpnState.connected || state == VpnState.connecting) {
      await disconnect();
    }
    await connect();
  }

  Future<void> connect() async {
    var first = selectedServer;
    lastError = null;
    if (storage.connectionMode == 'sni' && activeSni == null) {
      lastError = 'enter_sni';
      notifyListeners();
      return;
    }
    if (storage.connectionMode == 'payload' && activePayload == null) {
      lastError = 'enter_payload';
      notifyListeners();
      return;
    }
    if (first != null && !first.isPreset && !_fitsMode(first)) {
      lastError = activePayload != null ? 'payload_needs_ssh' : 'sni_needs_tls';
      notifyListeners();
      return;
    }
    if (first == null) {
      lastError = backend.enabled && !planActive ? 'need_plan' : 'no_server';
      notifyListeners();
      return;
    }
    if (first.fromPlan && !planActive) {
      lastError = 'need_plan';
      notifyListeners();
      return;
    }
    final cfg = configOf(first);
    if (cfg != null) {
      // Freshest limits and settings before connecting (when reachable).
      if (!cfg.activated || cfg.link.isEmpty) await _syncConfig(cfg);
      final why = configEndReason(cfg);
      if (why != null) {
        lastError = why;
        notifyListeners();
        return;
      }
      first = selectedServer!;
    }
    _userStopped = false;
    state = VpnState.connecting;
    notifyListeners();

    if (!await _v2ray.requestPermission()) {
      state = VpnState.disconnected;
      lastError = 'vpn_permission_denied';
      notifyListeners();
      return;
    }

    // Try the chosen server, then (if enabled) the others in order.
    final candidates = <VpnServer>[first];
    if (storage.autoFailover) {
      candidates.addAll(allServers.where((s) =>
          s.id != first!.id &&
          _usable(s) &&
          !s.isPreset &&
          !first.isPreset &&
          _fitsMode(s)));
    }
    notice = null;
    for (final server in candidates) {
      if (_userStopped) break;
      final ok = await _connectTo(server);
      if (ok) {
        if (server.id != first.id) {
          log('Switched automatically to ${server.name}');
        }
        _reconnects = 0;
        _startUsageTimer();
        final c = configOf(server);
        if (c != null && !c.activated) unawaited(_confirmConfig(c));
        Ads.instance.onConnected();
        return;
      }
    }
    if (!_userStopped) {
      state = VpnState.disconnected;
      lastError ??= 'connection_failed';
      notifyListeners();
    }
  }

  Future<bool> _connectTo(VpnServer server) async {
    final sni = sniFor(server);
    final payload = payloadFor(server);
    final pport = payloadPortFor(server);
    final tls = tlsFor(server);
    log('Connecting to ${server.name} (${server.protocol.toUpperCase()})'
        '${tls ? ' SSL' : ''}${sni != null ? ' SNI $sni' : ''}'
        '${payload != null ? ' with payload' : ''}');
    connectedServer = server;
    notifyListeners();
    try {
      int? forward;
      if (payload != null && server.protocol != 'ssh') {
        final (host, linkPort) = Links.addressOf(server.link);
        final fwd = PayloadForwarder(
            host: host,
            port: pport > 0 ? pport : linkPort,
            payload: payload,
            proxy: proxyFor(server),
            tls: tls,
            sni: sni,
            onLog: log);
        await fwd.start();
        _fwd = fwd;
        forward = fwd.localPort;
        // Keeps the app (and so the forwarder) running in the background.
        try {
          await _keepAlive.invokeMethod('start', {'title': AppConfig.appName});
        } catch (_) {}
      }
      final config = Links.buildXrayConfig(server.link,
          hotspot: storage.hotspotSharing, sni: sni, vpn: true, forwardPort: forward);
      if (server.protocol == 'ssh') {
        await _startSsh(server,
            tls: tls,
            sni: sni,
            payload: payload,
            proxy: proxyFor(server),
            payloadPort: pport);
      }
      await _v2ray.startV2Ray(
        remark: '${AppConfig.appName} · ${server.name}',
        config: config,
        blockedApps: storage.bypassApps,
        proxyOnly: false,
        notificationDisconnectButtonName: 'STOP',
      );
      // Wait for the engine, then check that traffic really flows.
      final up = await _waitFor(VpnState.connected, const Duration(seconds: 15));
      if (!up) throw const FormatException('connection_failed');
      // Test that the internet answers through the server. A second test
      // site starts 3 s later if the first is slow; the first answer wins.
      // (Not both at once: the engine keeps one test address at a time.)
      Future<int> test(String url) => _v2ray
          .getConnectedServerDelay(url: url)
          .timeout(const Duration(seconds: 10), onTimeout: () => -1)
          .catchError((_) => -1);
      var answered = false;
      final first = test('https://www.gstatic.com/generate_204')
          .then((v) {
        if (v >= 0) answered = true;
        return v;
      });
      final second = Future<void>.delayed(const Duration(seconds: 3)).then<int>(
          (_) => answered ? Future.value(-1) : test('http://cp.cloudflare.com/generate_204'));
      final delay = await _firstOk([first, second]);
      if (delay < 0) {
        // Tell apart "server unreachable from this network" from
        // "server reached but it gives no internet".
        await _stopEngine();
        final direct = await _ping(server);
        log(direct < 0
            ? 'Server test from this phone: unreachable'
            : 'Server test from this phone: ${direct}ms, but no internet through it');
        throw FormatException(
            direct < 0 ? 'server_unreachable' : 'no_internet_through_server');
      }
      log('Connected: ${delay}ms');
      Backend.throughVpn = true;
      pings[server.id] = delay;
      state = VpnState.connected;
      notifyListeners();
      return true;
    } on SshTunnelException catch (e) {
      lastError = e.code;
    } on FormatException catch (e) {
      lastError = e.message;
    } catch (e) {
      lastError = 'connection_failed';
      log('Error: $e');
    }
    log('Failed: ${server.name} ($lastError)');
    await _stopEngine();
    return false;
  }

  /// The first result >= 0 from [futures], or -1 when all fail.
  static Future<int> _firstOk(List<Future<int>> futures) {
    final done = Completer<int>();
    var left = futures.length;
    for (final f in futures) {
      f.then((v) {
        left--;
        if (v >= 0 && !done.isCompleted) done.complete(v);
        if (left == 0 && !done.isCompleted) done.complete(-1);
      });
    }
    return done.future;
  }

  Future<void> _startSsh(VpnServer server,
      {bool tls = false,
      String? sni,
      String? payload,
      String proxy = '',
      int payloadPort = 0}) async {
    await _ssh?.stop();
    var settings = SshSettings.parse(server.link);
    if (tls) settings = settings.withSni(sni ?? ''); // empty SNI = use host
    if (payload != null) {
      settings = settings.withPayload(payload, proxy: proxy, port: payloadPort);
    }
    final tunnel = SshTunnel(settings,
        onLog: log, onDropped: _onSshDropped);
    await tunnel.start();
    _ssh = tunnel;
    try {
      await _keepAlive.invokeMethod('start', {'title': AppConfig.appName});
    } catch (_) {}
  }

  Future<void> _onSshDropped() async {
    if (_userStopped || !storage.autoReconnect || _ssh == null) return;
    for (_reconnects = 1; _reconnects <= 5; _reconnects++) {
      if (_userStopped || _ssh == null) return;
      log('Reconnecting SSH (try $_reconnects)…');
      await Future<void>.delayed(Duration(seconds: 2 * _reconnects));
      try {
        await _ssh!.reconnect();
        log('SSH back');
        return;
      } catch (e) {
        log('Reconnect failed: $e');
      }
    }
    lastError = 'ssh_lost';
    await disconnect();
  }

  Future<bool> _waitFor(VpnState target, Duration max) async {
    final end = DateTime.now().add(max);
    while (DateTime.now().isBefore(end)) {
      if (_engineState == target) return true;
      await Future<void>.delayed(const Duration(milliseconds: 300));
    }
    return false;
  }

  VpnState _engineState = VpnState.disconnected;

  void _onStatus(V2RayStatus s) {
    status = s;
    final st = s.state.toUpperCase();
    _engineState = st.contains('DISCONNECTED')
        ? VpnState.disconnected
        : st.contains('CONNECTING')
            ? VpnState.connecting
            : st.contains('CONNECTED')
                ? VpnState.connected
                : VpnState.disconnected;
    _countUsage(s);
    // Stopped from the notification or by Android.
    if (_engineState == VpnState.disconnected && state == VpnState.connected) {
      state = VpnState.disconnected;
      unawaited(_cleanup());
    }
    notifyListeners();
  }

  Future<void> disconnect() async {
    _userStopped = true;
    state = VpnState.disconnecting;
    notifyListeners();
    // Sent before the tunnel closes (it may be the only way online).
    await _reportConnection(stopped: true)
        .timeout(const Duration(seconds: 3), onTimeout: () {});
    await _flushUsage().timeout(const Duration(seconds: 3), onTimeout: () {});
    await _stopEngine();
    await _cleanup();
    state = VpnState.disconnected;
    notifyListeners();
  }

  Future<void> _stopEngine() async {
    Backend.throughVpn = false;
    try {
      await _v2ray.stopV2Ray();
    } catch (_) {}
    await _ssh?.stop();
    _ssh = null;
    await _fwd?.stop();
    _fwd = null;
    try {
      await _keepAlive.invokeMethod('stop');
    } catch (_) {}
  }

  Future<void> _cleanup() async {
    _usageTimer?.cancel();
    _usageTimer = null;
    await _ssh?.stop();
    _ssh = null;
    await _fwd?.stop();
    _fwd = null;
    notice = null;
    await _flushUsage();
    connectedServer = null;
    _lastTotal = 0;
  }

  // ------------------------------------------------------------ data usage

  void _countUsage(V2RayStatus s) {
    final total = s.upload + s.download;
    if (total < _lastTotal) _lastTotal = 0; // new session
    final delta = total - _lastTotal;
    _lastTotal = total;
    if (delta > 0 && connectedServer?.fromPlan == true) {
      storage.unreportedBytes = storage.unreportedBytes + delta;
    }
    final cfgId = connectedServer?.configId;
    if (delta > 0 && cfgId != null) {
      final m = storage.configUnreported;
      m[cfgId] = (m[cfgId] ?? 0) + delta;
      storage.configUnreported = m;
    }
  }

  void _startUsageTimer() {
    _usageTimer?.cancel();
    unawaited(_reportConnection());
    _usageTimer = Timer.periodic(const Duration(seconds: 60), (_) async {
      await _flushUsage();
      _checkLocalPlan();
      await _reportConnection();
    });
  }

  /// Lets the admin see this phone in "Connected now" (sent every minute
  /// while connected; an empty name when the VPN stops).
  Future<void> _reportConnection({bool stopped = false}) async {
    if (!backend.enabled) return;
    final s = connectedServer;
    final name = stopped || s == null || state != VpnState.connected
        ? ''
        : '${s.name} · ${s.protocol.toUpperCase()}${s.fromPlan ? '' : ' (own)'}';
    try {
      await backend.reportConnection(name);
    } catch (_) {}
  }

  Future<void> _flushUsage() async {
    await _flushConfigUsage();
    final bytes = storage.unreportedBytes;
    if (bytes <= 0 || !backend.enabled) return;
    try {
      final r = await backend.reportUsage(bytes);
      storage.unreportedBytes = storage.unreportedBytes - bytes;
      if (remote != null && remote!['plan'] != null) {
        final p = Map<String, dynamic>.from(remote!['plan'] as Map);
        p['data_used'] = r['data_used'] ?? p['data_used'];
        p['active'] = r['active'] ?? p['active'];
        remote!['plan'] = p;
        storage.cachedStatus = remote;
      }
      if (r['active'] == false &&
          connectedServer?.fromPlan == true &&
          state == VpnState.connected) {
        lastError = 'plan_ended';
        await disconnect();
      }
      notifyListeners();
    } catch (_) {
      // Offline: try again later; the bytes stay counted on the phone.
    }
  }

  /// Offline safety net: stop plan servers when the plan is over.
  void _checkLocalPlan() {
    final c = configOf(connectedServer);
    if (c != null && state == VpnState.connected) {
      final why = configEndReason(c);
      if (why != null) {
        lastError = why;
        unawaited(disconnect());
      }
      return;
    }
    final p = plan;
    if (p == null || connectedServer?.fromPlan != true) return;
    final expires = DateTime.tryParse('${p['expires_at']}');
    final limit = (p['data_limit'] as num?)?.toInt() ?? 0;
    final used = ((p['data_used'] as num?)?.toInt() ?? 0) + storage.unreportedBytes;
    if ((expires != null && expires.isBefore(DateTime.now())) ||
        (limit > 0 && used >= limit)) {
      lastError = 'plan_ended';
      unawaited(disconnect());
    }
  }

  // ------------------------------------------------------------ misc

  Future<List<String>> engineLogs() async {
    try {
      return await _v2ray.getLogs();
    } catch (_) {
      return [];
    }
  }

  void log(String line) {
    final t = DateTime.now();
    final ts = '${t.hour.toString().padLeft(2, '0')}:'
        '${t.minute.toString().padLeft(2, '0')}:'
        '${t.second.toString().padLeft(2, '0')}';
    logs.add('$ts  $line');
    if (logs.length > 300) logs.removeRange(0, logs.length - 300);
    notifyListeners();
  }

  void setLanguage(String code) {
    storage.language = code;
    notifyListeners();
  }

  void notify() => notifyListeners();

}
