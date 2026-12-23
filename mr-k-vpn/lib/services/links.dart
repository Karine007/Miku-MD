import 'dart:io' show InternetAddress;
import 'dart:convert';

import 'package:flutter_v2ray_client/flutter_v2ray.dart';

import '../config.dart';

/// One server the app can connect to: either added by the user ("mine")
/// or delivered by the Mr. K backend with an active plan ("plan").
class VpnServer {
  VpnServer({
    required this.id,
    required this.name,
    required this.link,
    this.country = '',
    this.fromPlan = false,
    this.configId,
    this.presetMode,
    this.sni,
    this.payload,
    this.proxy,
    this.payloadPort,
    this.tls,
  });

  /// Payload mode: server port that receives the payload (0 = own port).
  final int? payloadPort;

  /// A ready configuration from the admin ("Ready" in the MTN tab):
  /// 'ssh', 'sni' or 'payload', with the settings below applied on connect.
  final String? presetMode;
  final String? sni;
  final String? payload;
  final String? proxy; // host:port, payload mode only
  final bool? tls;      // payload mode: wrap in SSL/TLS before the payload

  bool get isPreset => presetMode != null;

  /// Builds a ready configuration from get_status 'presets'.
  factory VpnServer.preset(Map<String, dynamic> j) {
    final mode = '${j['mode'] ?? 'ssh'}';
    String? opt(String k) => '${j[k] ?? ''}'.trim().isEmpty ? null : '${j[k]}';
    return VpnServer(
      id: 'preset-${j['id']}',
      name: '${j['name'] ?? ''}',
      link: '${j['link'] ?? ''}',
      country: '${j['country'] ?? ''}',
      fromPlan: j['free'] != true,
      presetMode: mode,
      // sni is the custom SNI (sni mode) or the TLS name (payload + SSL).
      sni: mode == 'sni' || mode == 'payload' ? opt('sni') : null,
      payload: mode == 'payload' ? opt('payload') : null,
      proxy: mode == 'payload' ? opt('proxy') : null,
      payloadPort: mode == 'payload' ? (j['port'] as num?)?.toInt() ?? 0 : null,
      tls: mode == 'payload' ? j['tls'] == true : null,
    );
  }

  final String id;
  final String name;
  final String link;
  final String country;
  final bool fromPlan;

  /// Set for servers that come from an imported config file (.mkr): their
  /// settings are locked (no edit, no copy).
  final String? configId;

  String get protocol => Links.protocolOf(link);

  Map<String, dynamic> toJson() =>
      {'id': id, 'name': name, 'link': link, 'country': country};

  factory VpnServer.fromJson(Map<String, dynamic> j, {bool fromPlan = false}) =>
      VpnServer(
        id: '${j['id']}',
        name: '${j['name'] ?? ''}',
        link: '${j['link'] ?? ''}',
        country: '${j['country'] ?? ''}',
        fromPlan: fromPlan,
      );
}

/// Settings for an SSH tunnel, read from an ssh:// link:
///
///   ssh://user:password@host:22?proxy=1.2.3.4:80&payload=BASE64URL&sni=x.com&tls=1#Name
///
/// * proxy   – connect through this HTTP proxy / CDN front first (optional)
/// * payload – HTTP request sent before SSH starts (base64url, optional).
///             Placeholders: [host] [port] [host_port] [crlf] [cr] [lf] [ua]
/// * sni     – wrap the connection in TLS with this server name (SSL/TLS mode)
/// * tls=1   – use TLS even without a custom SNI
/// * key     – OpenSSH private key (base64url) instead of a password
class SshSettings {
  SshSettings({
    required this.host,
    required this.port,
    required this.user,
    this.password = '',
    this.privateKey = '',
    this.proxyHost = '',
    this.proxyPort = 0,
    this.payload = '',
    this.sni = '',
    this.tls = false,
  });

  final String host;
  final int port;
  final String user;
  final String password;
  final String privateKey;
  final String proxyHost;
  final int proxyPort;
  final String payload;
  final String sni;
  final bool tls;

  bool get useProxy => proxyHost.isNotEmpty && proxyPort > 0;

  /// Same settings, wrapped in TLS with this server name (SNI).
  SshSettings withSni(String serverName) => SshSettings(
        host: host,
        port: port,
        user: user,
        password: password,
        privateKey: privateKey,
        proxyHost: proxyHost,
        proxyPort: proxyPort,
        payload: payload,
        sni: serverName,
        tls: true,
      );

  /// Same settings, with an HTTP payload sent first, through [proxy]
  /// (host:port) when given, else straight to the server.
  /// [port] (when > 0) replaces the server port: the payload and SSH go to
  /// that port of the server (e.g. 443, 80, 8080).
  SshSettings withPayload(String text, {String proxy = '', int port = 0}) {
    final newPort = port > 0 && port <= 65535 ? port : this.port;
    var ph = proxyHost;
    var pp = proxyPort;
    final p = proxy.trim();
    if (p.isNotEmpty) {
      final i = p.lastIndexOf(':');
      final pPort = i > 0 ? int.tryParse(p.substring(i + 1)) ?? 0 : 0;
      if (i <= 0 || pPort <= 0 || pPort > 65535) throw const FormatException('ssh_bad_proxy');
      ph = p.substring(0, i);
      pp = pPort;
    }
    return SshSettings(
      host: host,
      port: newPort,
      user: user,
      password: password,
      privateKey: privateKey,
      proxyHost: ph,
      proxyPort: pp,
      payload: text,
      sni: sni,
      tls: tls,
    );
  }

  static SshSettings parse(String link) {
    final uri = Uri.tryParse(link.trim());
    if (uri == null || uri.scheme != 'ssh') {
      throw const FormatException('ssh_bad_link');
    }
    if (uri.host.isEmpty) throw const FormatException('missing_address');
    final userInfo = uri.userInfo.split(':');
    final user = Uri.decodeComponent(userInfo.first);
    if (user.isEmpty) throw const FormatException('ssh_missing_user');
    final password =
        userInfo.length > 1 ? Uri.decodeComponent(userInfo.sublist(1).join(':')) : '';
    final q = uri.queryParameters;
    final key = _b64(q['key']);
    if (password.isEmpty && key.isEmpty) {
      throw const FormatException('ssh_missing_auth');
    }
    var proxyHost = '';
    var proxyPort = 0;
    final proxy = q['proxy'] ?? '';
    if (proxy.isNotEmpty) {
      final i = proxy.lastIndexOf(':');
      if (i <= 0) throw const FormatException('ssh_bad_proxy');
      proxyHost = proxy.substring(0, i);
      proxyPort = int.tryParse(proxy.substring(i + 1)) ?? 0;
      if (proxyPort <= 0) throw const FormatException('ssh_bad_proxy');
    }
    return SshSettings(
      host: uri.host,
      port: uri.hasPort ? uri.port : 22,
      user: user,
      password: password,
      privateKey: key,
      proxyHost: proxyHost,
      proxyPort: proxyPort,
      payload: _b64(q['payload']),
      sni: q['sni'] ?? '',
      tls: q['tls'] == '1' || (q['sni'] ?? '').isNotEmpty,
    );
  }

  /// Builds an ssh:// link from the form in the app.
  static String build({
    required String name,
    required String host,
    required int port,
    required String user,
    String password = '',
    String privateKey = '',
    String proxy = '',
    String payload = '',
    String sni = '',
    bool tls = false,
  }) {
    final q = <String, String>{};
    if (proxy.trim().isNotEmpty) q['proxy'] = proxy.trim();
    if (payload.trim().isNotEmpty) q['payload'] = _enc(payload);
    if (privateKey.trim().isNotEmpty) q['key'] = _enc(privateKey.trim());
    if (sni.trim().isNotEmpty) q['sni'] = sni.trim();
    if (tls) q['tls'] = '1';
    final auth = password.isEmpty
        ? Uri.encodeComponent(user)
        : '${Uri.encodeComponent(user)}:${Uri.encodeComponent(password)}';
    final query = q.isEmpty
        ? ''
        : '?${q.entries.map((e) => '${e.key}=${Uri.encodeQueryComponent(e.value)}').join('&')}';
    return 'ssh://$auth@$host:$port$query#${Uri.encodeComponent(name)}';
  }

  static String _enc(String s) =>
      base64Url.encode(utf8.encode(s)).replaceAll('=', '');

  static String _b64(String? s) {
    if (s == null || s.isEmpty) return '';
    try {
      return utf8.decode(base64Url.decode(base64Url.normalize(s)));
    } catch (_) {
      throw const FormatException('ssh_bad_payload');
    }
  }
}

class Links {
  static const supported = ['vless', 'vmess', 'trojan', 'ss', 'ssh'];

  static String protocolOf(String link) {
    final t = link.trim();
    if (t.startsWith('{')) return 'json';
    final i = t.indexOf('://');
    return i > 0 ? t.substring(0, i).toLowerCase() : '';
  }

  /// Finds every supported link in a block of text (e.g. a pasted message).
  static List<String> extract(String text) {
    final t = text.trim();
    if (t.startsWith('{')) return [t];
    final re = RegExp(r'(vless|vmess|trojan|ss|ssh)://[^\s]+', caseSensitive: false);
    return re.allMatches(t).map((m) => m.group(0)!).toList();
  }

  /// Returns the display name in the link, or a generic one.
  static String nameOf(String link) {
    final p = protocolOf(link);
    if (p == 'json') return 'JSON';
    if (p == 'ssh') {
      final uri = Uri.tryParse(link);
      final frag = uri?.fragment ?? '';
      return frag.isNotEmpty ? Uri.decodeComponent(frag) : 'SSH ${uri?.host ?? ''}';
    }
    try {
      final r = V2ray.parseFromURL(link).remark;
      if (r.isNotEmpty) return r;
    } catch (_) {}
    return p.toUpperCase();
  }

  /// Throws a [FormatException] (message = i18n key) if the link is unusable.
  static void validate(String link) {
    final p = protocolOf(link);
    if (!supported.contains(p) && p != 'json') {
      throw const FormatException('unsupported_link');
    }
    buildXrayConfig(link);
  }

  /// Turns a link into a complete Xray configuration for the VPN service.
  ///
  /// [hotspot] adds HTTP/SOCKS proxies on all interfaces so that devices on
  /// this phone's hotspot can use the tunnel.
  /// [sni] replaces the TLS server name (custom SNI mode). For VLESS /
  /// VMess / Trojan it needs a server that uses TLS.
  /// [vpn]: the config runs the phone's VPN (adds the TUN inbound); false
  /// for server tests.
  static String buildXrayConfig(String link,
      {bool hotspot = false, String? sni, bool vpn = false, int? forwardPort}) {
    final p = protocolOf(link);
    Map<String, dynamic> cfg;
    switch (p) {
      case 'ssh':
        SshSettings.parse(link); // validates
        cfg = _sshConfig();
        break;
      case 'json':
        cfg = _jsonConfig(link);
        break;
      case 'vless':
      case 'vmess':
      case 'trojan':
      case 'ss':
        final V2RayURL url;
        try {
          url = V2ray.parseFromURL(link.trim());
        } catch (_) {
          throw const FormatException('damaged_link');
        }
        if (url.address.isEmpty) throw const FormatException('missing_address');
        cfg = jsonDecode(url.getFullConfiguration()) as Map<String, dynamic>;
        break;
      default:
        throw const FormatException('unsupported_link');
    }
    if (sni != null && sni.isNotEmpty && p != 'ssh') _applySni(cfg, sni);
    _fixWsPath(cfg);
    if (forwardPort != null && p != 'ssh') _applyForward(cfg, forwardPort);
    _common(cfg, hotspot: hotspot, vpn: vpn);
    return jsonEncode(cfg);
  }

  /// The link parser writes a missing WebSocket path as ["/"]; Xray wants
  /// a single string and would refuse to start.
  static void _fixWsPath(Map<String, dynamic> cfg) {
    for (final out in (cfg['outbounds'] as List? ?? const [])) {
      final stream = out is Map ? out['streamSettings'] : null;
      if (stream is! Map) continue;
      for (final k in ['wsSettings', 'httpupgradeSettings']) {
        final m = stream[k];
        if (m is Map && m['path'] is List) {
          final l = m['path'] as List;
          m['path'] = l.isEmpty ? '/' : '${l.first}';
        }
      }
    }
  }

  /// True if [link] can use a custom SNI (SSH always; others need TLS).
  static bool supportsSni(String link) {
    final p = protocolOf(link);
    if (p == 'ssh') return true;
    try {
      final cfg = jsonDecode(buildXrayConfig(link)) as Map<String, dynamic>;
      final stream = ((cfg['outbounds'] as List).first as Map)['streamSettings'] as Map?;
      return stream?['security'] == 'tls';
    } catch (_) {
      return false;
    }
  }

  /// The name on the server's certificate: its SNI, else its HTTP host,
  /// else its address (null for a bare IP address).
  static String? _realTlsName(
      Map<String, dynamic> out, Map<String, dynamic> stream, Map<String, dynamic> tls) {
    bool ok(Object? v) => v is String && v.trim().isNotEmpty && !_isIp(v.trim());
    if (ok(tls['serverName'])) return (tls['serverName'] as String).trim();
    for (final k in ['wsSettings', 'httpupgradeSettings', 'xhttpSettings', 'splithttpSettings']) {
      final m = stream[k];
      if (m is Map) {
        final h = m['host'] ?? (m['headers'] is Map ? (m['headers'] as Map)['Host'] : null);
        if (ok(h)) return (h as String).trim();
      }
    }
    final settings = out['settings'];
    if (settings is Map) {
      for (final k in ['vnext', 'servers']) {
        final l = settings[k];
        if (l is List && l.isNotEmpty && l.first is Map && ok((l.first as Map)['address'])) {
          return ((l.first as Map)['address'] as String).trim();
        }
      }
    }
    return null;
  }

  static bool _isIp(String v) => InternetAddress.tryParse(v) != null;

  /// Payload mode for VLESS / VMess / Trojan / SS: the engine connects to
  /// the app's local payload forwarder, which sends the payload and then
  /// carries the connection to the real server. The real name is kept for
  /// TLS and WebSocket so the server sees no difference.
  static void _applyForward(Map<String, dynamic> cfg, int port) {
    final outs = List<dynamic>.from(cfg['outbounds'] as List);
    final out0 = Map<String, dynamic>.from(outs.first as Map);
    final settings = Map<String, dynamic>.from((out0['settings'] as Map?) ?? {});
    final key = settings['vnext'] is List ? 'vnext' : 'servers';
    final list = List<dynamic>.from((settings[key] as List?) ?? const []);
    if (list.isEmpty) throw const FormatException('missing_address');
    final srv = Map<String, dynamic>.from(list.first as Map);
    final realHost = '${srv['address']}';
    srv['address'] = '127.0.0.1';
    srv['port'] = port;
    list[0] = srv;
    settings[key] = list;
    out0['settings'] = settings;
    final stream = Map<String, dynamic>.from((out0['streamSettings'] as Map?) ?? {});
    for (final k in ['tlsSettings', 'realitySettings']) {
      final m = stream[k];
      if (m is Map && '${m['serverName'] ?? ''}'.isEmpty) {
        stream[k] = {...Map<String, dynamic>.from(m), 'serverName': realHost};
      }
    }
    if (stream['security'] == 'tls' && stream['tlsSettings'] == null) {
      stream['tlsSettings'] = {'serverName': realHost};
    }
    final ws = stream['wsSettings'];
    if (ws is Map) {
      final headers = Map<String, dynamic>.from((ws['headers'] as Map?) ?? {});
      final host = '${ws['host'] ?? ''}'.isNotEmpty ? '${ws['host']}' : '${headers['Host'] ?? ''}';
      if (host.isEmpty) headers['Host'] = realHost;
      stream['wsSettings'] = {...Map<String, dynamic>.from(ws), 'headers': headers};
    }
    for (final k in ['httpupgradeSettings', 'xhttpSettings', 'splithttpSettings']) {
      final m = stream[k];
      if (m is Map && '${m['host'] ?? ''}'.isEmpty) {
        stream[k] = {...Map<String, dynamic>.from(m), 'host': realHost};
      }
    }
    out0['streamSettings'] = stream;
    outs[0] = out0;
    cfg['outbounds'] = outs;
  }

  /// Address and port the link connects to (for payload forwarding).
  static (String, int) addressOf(String link) {
    final cfg = jsonDecode(buildXrayConfig(link)) as Map<String, dynamic>;
    final settings = ((cfg['outbounds'] as List).first as Map)['settings'] as Map;
    final list = (settings['vnext'] ?? settings['servers']) as List;
    final srv = list.first as Map;
    return ('${srv['address']}', (srv['port'] as num).toInt());
  }

  static void _applySni(Map<String, dynamic> cfg, String sni) {
    final out0 = Map<String, dynamic>.from((cfg['outbounds'] as List).first as Map);
    final stream = Map<String, dynamic>.from((out0['streamSettings'] as Map?) ?? {});
    if (stream['security'] != 'tls') throw const FormatException('sni_needs_tls');
    final tls = Map<String, dynamic>.from((stream['tlsSettings'] as Map?) ?? {});
    // The engine's Xray core no longer has allowInsecure: check the server's
    // certificate against its real name while sending the custom SNI.
    final real = _realTlsName(out0, stream, tls);
    tls.remove('allowInsecure');
    if (real != null && real.toLowerCase() != sni.toLowerCase()) {
      tls['verifyPeerCertByName'] = real;
    }
    tls['serverName'] = sni;
    stream['tlsSettings'] = tls;
    out0['streamSettings'] = stream;
    final outs = List<dynamic>.from(cfg['outbounds'] as List);
    outs[0] = out0;
    cfg['outbounds'] = outs;
  }

  /// SSH: Xray sends everything to the app's local SOCKS server, which
  /// carries it through the SSH connection (see ssh_tunnel.dart).
  static Map<String, dynamic> _sshConfig() => {
        'log': {'loglevel': 'warning'},
        'inbounds': <dynamic>[],
        'outbounds': [
          {
            'tag': 'proxy',
            'protocol': 'socks',
            'settings': {
              'servers': [
                {'address': '127.0.0.1', 'port': AppConfig.sshSocksPort}
              ]
            }
          },
          {'tag': 'direct', 'protocol': 'freedom'},
          {'tag': 'blackhole', 'protocol': 'blackhole'},
        ],
        // SSH cannot carry UDP: answer DNS ourselves over HTTPS (TCP).
        'dns': {
          'servers': ['https://1.1.1.1/dns-query', 'https://8.8.8.8/dns-query']
        },
        'routing': {
          'domainStrategy': 'AsIs',
          'rules': <dynamic>[],
        },
        '_ssh': true,
      };

  static Map<String, dynamic> _jsonConfig(String text) {
    final Map<String, dynamic> cfg;
    try {
      cfg = jsonDecode(text) as Map<String, dynamic>;
    } catch (_) {
      throw const FormatException('bad_json');
    }
    final outs = [
      for (final o in (cfg['outbounds'] as List?) ?? const [])
        if (o is Map) Map<String, dynamic>.from(o)
    ];
    const ok = ['vless', 'vmess', 'trojan', 'shadowsocks', 'socks', 'http'];
    final proxyIdx = outs.indexWhere((o) => ok.contains(o['protocol']));
    if (proxyIdx < 0) throw const FormatException('json_no_outbound');
    // The VPN service expects the proxy to be the first outbound.
    final proxy = outs.removeAt(proxyIdx);
    proxy['tag'] = proxy['tag'] ?? 'proxy';
    outs.insert(0, proxy);
    cfg['outbounds'] = outs;
    // Replace inbounds with ours; keep the rest of the user's setup.
    cfg['inbounds'] = <dynamic>[];
    return cfg;
  }

  static const _privateNets = [
    '0.0.0.0/8', '10.0.0.0/8', '100.64.0.0/10', '127.0.0.0/8', '169.254.0.0/16',
    '172.16.0.0/12', '192.168.0.0/16', '224.0.0.0/4', '255.255.255.255/32',
    '::1/128', 'fc00::/7', 'fe80::/10',
  ];

  static void _common(Map<String, dynamic> cfg, {required bool hotspot, bool vpn = false}) {
    final isSsh = cfg.remove('_ssh') == true;
    final outs = [
      for (final o in cfg['outbounds'] as List) Map<String, dynamic>.from(o as Map)
    ];
    if (!outs.any((o) => o['protocol'] == 'dns')) {
      outs.add({'tag': 'dns-out', 'protocol': 'dns'});
    }
    cfg['outbounds'] = outs;
    final routing = (cfg['routing'] as Map<String, dynamic>?) ?? {};
    final rules = ((routing['rules'] as List?) ?? []).cast<dynamic>().toList();
    rules.insertAll(0, [
      // DNS from the phone (VPN "tun" inbound) and hotspot goes to Xray's
      // resolver, which asks over HTTPS through the tunnel. Users without
      // normal mobile data can't reach DNS outside the tunnel.
      {'type': 'field', 'inboundTag': ['tun', 'in_proxy', 'hotspot_socks', 'hotspot_http'],
       'port': '53', 'outboundTag': 'dns-out'},
      // Never send private networks through the tunnel (no geoip file needed).
      {'type': 'field', 'ip': _privateNets, 'outboundTag': 'direct'},
      // DNS answers are IPv4 only; refuse leftover IPv6 at once so apps
      // switch to IPv4 instead of waiting.
      {'type': 'field', 'ip': ['::/0'], 'outboundTag': 'blackhole'},
      // QUIC (UDP 443) is slow or broken on most tunnels: refuse it so apps
      // (YouTube, Google, Instagram…) use normal TCP straight away.
      {'type': 'field', 'network': 'udp', 'port': '443', 'outboundTag': 'blackhole'},
      if (isSsh) {'type': 'field', 'network': 'udp', 'outboundTag': 'blackhole'},
    ]);
    // The engine otherwise adds rules sending all DNS outside the tunnel
    // (port 53/853 and 1.1.1.1/8.8.8.8 direct). It skips them when a direct
    // rule for port 853 exists: this one never matches anything.
    rules.add({'type': 'field', 'inboundTag': ['mrk-none'], 'port': '853',
               'outboundTag': 'direct'});
    routing['rules'] = rules;
    routing['domainStrategy'] = 'AsIs';
    cfg['routing'] = routing;
    // DNS over HTTPS (TCP), which works through every server type, SSH too.
    cfg['dns'] = {
      'servers': ['https://1.1.1.1/dns-query', 'https://8.8.8.8/dns-query'],
      'queryStrategy': 'UseIPv4',
    };
    if (!outs.any((o) => o['tag'] == 'direct')) {
      outs.add({'tag': 'direct', 'protocol': 'freedom'});
    }
    if (!outs.any((o) => o['tag'] == 'blackhole')) {
      outs.add({'tag': 'blackhole', 'protocol': 'blackhole'});
    }

    final inbounds = <Map<String, dynamic>>[
      // The phone's VPN traffic. routeOnly: the sniffed site name is used
      // for routing only, never to replace the address the app asked for
      // (that broke apps that connect by IP, like WhatsApp and banking).
      if (vpn)
        {
          'tag': 'tun',
          'protocol': 'tun',
          'settings': {'name': 'xray0', 'MTU': 1500, 'userLevel': 8},
          'sniffing': {
            'enabled': true,
            'destOverride': ['http', 'tls'],
            'routeOnly': true,
          },
        },
      // Hotspot inbounds first: the VPN service uses the LAST socks inbound.
      if (hotspot) ...[
        {
          'tag': 'hotspot_http',
          'port': AppConfig.hotspotHttpPort,
          'listen': '0.0.0.0',
          'protocol': 'http',
          'settings': {'allowTransparent': false},
        },
        {
          'tag': 'hotspot_socks',
          'port': AppConfig.hotspotSocksPort,
          'listen': '0.0.0.0',
          'protocol': 'socks',
          'settings': {'auth': 'noauth', 'udp': !isSsh},
        },
      ],
      // The app itself is left out of the VPN; its backend calls (usage,
      // "connected now") use this local proxy, so they work even when the
      // phone has internet only through the server.
      if (vpn)
        {
          'tag': 'in_app_http',
          'port': AppConfig.appHttpPort,
          'listen': '127.0.0.1',
          'protocol': 'http',
          'settings': {'allowTransparent': false},
        },
      {
        'tag': 'in_proxy',
        'port': 10807,
        'listen': '127.0.0.1',
        'protocol': 'socks',
        'settings': {'auth': 'noauth', 'udp': true, 'userLevel': 8},
        'sniffing': {
          'enabled': true,
          'destOverride': ['http', 'tls'],
          'routeOnly': true,
        },
      },
    ];
    cfg['inbounds'] = inbounds;
    cfg['log'] = {'loglevel': 'warning'};
  }
}
