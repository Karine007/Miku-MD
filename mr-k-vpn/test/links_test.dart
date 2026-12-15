import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/services/links.dart';

Map<String, dynamic> cfg(String link, {bool hotspot = false}) =>
    jsonDecode(Links.buildXrayConfig(link, hotspot: hotspot)) as Map<String, dynamic>;

void main() {
  const vless =
      'vless://11111111-2222-3333-4444-555555555555@example.com:443?type=ws&security=tls&path=%2Fws&host=example.com&sni=example.com#My%20VLESS';
  const trojan = 'trojan://secret@tr.example.com:443?security=tls&sni=tr.example.com#TR';
  const ss = 'ss://YWVzLTI1Ni1nY206cGFzcw@ss.example.com:8388#SS';
  final vmess = 'vmess://${base64.encode(utf8.encode(jsonEncode({
        'v': '2', 'ps': 'VM', 'add': 'vm.example.com', 'port': '443',
        'id': '11111111-2222-3333-4444-555555555555', 'aid': '0',
        'net': 'ws', 'type': 'none', 'host': 'vm.example.com', 'path': '/',
        'tls': 'tls'
      })))}';

  test('v2ray links build a config the VPN service accepts', () {
    for (final l in [vless, trojan, ss, vmess]) {
      final c = cfg(l);
      final out0 = (c['outbounds'] as List).first as Map;
      final settings = out0['settings'] as Map;
      expect(settings['vnext'] ?? settings['servers'], isNotNull, reason: l);
      final inbounds = c['inbounds'] as List;
      expect((inbounds.last as Map)['protocol'], 'socks');
      expect((inbounds.last as Map)['port'], 10807);
      expect((c['outbounds'] as List).any((o) => o['protocol'] == 'dns'), isTrue);
    }
  });

  test('names come from the link', () {
    expect(Links.nameOf(vless), 'My VLESS');
    expect(Links.nameOf(vmess), 'VM');
  });

  test('hotspot adds LAN proxies before the main socks inbound', () {
    final inbounds = cfg(vless, hotspot: true)['inbounds'] as List;
    expect(inbounds.length, 3);
    expect(inbounds[0]['listen'], '0.0.0.0');
    expect(inbounds.last['port'], 10807);
  });

  test('extract finds several links in a message', () {
    final found = Links.extract('Hello!\n$vless\nand $trojan bye');
    expect(found, [vless, trojan]);
  });

  test('bad links are refused with a clear code', () {
    expect(() => Links.validate('http://nope'), throwsA(isA<FormatException>()));
    expect(() => Links.validate('{"outbounds":[{"protocol":"freedom"}]}'),
        throwsA(predicate((e) => e is FormatException && e.message == 'json_no_outbound')));
  });

  test('JSON configs keep their outbound and get our inbounds', () {
    final json = jsonEncode({
      'outbounds': [
        {'protocol': 'freedom', 'tag': 'direct'},
        {
          'protocol': 'vless',
          'settings': {
            'vnext': [
              {'address': 'a.com', 'port': 443, 'users': [{'id': 'x', 'encryption': 'none'}]}
            ]
          }
        }
      ]
    });
    final c = cfg(json);
    expect((c['outbounds'] as List).first['protocol'], 'vless');
    expect((c['inbounds'] as List).last['port'], 10807);
  });

  test('ssh links round-trip through the form builder', () {
    const payload = 'GET / HTTP/1.1[crlf]Host: [host][crlf][crlf]';
    final link = SshSettings.build(
      name: 'Test SSH',
      host: 'ssh.example.com',
      port: 443,
      user: 'bob',
      password: 'p@ss:word',
      proxy: '1.2.3.4:80',
      payload: payload,
      sni: 'cdn.example.com',
      tls: true,
    );
    final s = SshSettings.parse(link);
    expect(s.host, 'ssh.example.com');
    expect(s.port, 443);
    expect(s.user, 'bob');
    expect(s.password, 'p@ss:word');
    expect(s.proxyHost, '1.2.3.4');
    expect(s.proxyPort, 80);
    expect(s.payload, payload);
    expect(s.sni, 'cdn.example.com');
    expect(s.tls, isTrue);
    expect(Links.nameOf(link), 'Test SSH');

    final c = cfg(link);
    final out0 = (c['outbounds'] as List).first;
    expect(out0['protocol'], 'socks');
    expect(out0['settings']['servers'][0]['port'], 10820);
    // UDP cannot go through SSH.
    expect((c['routing']['rules'] as List)
        .any((r) => r['network'] == 'udp' && r['outboundTag'] == 'blackhole'), isTrue);
  });

  test('ssh links need a user and a password or key', () {
    expect(() => SshSettings.parse('ssh://host.com:22'), throwsA(isA<FormatException>()));
    expect(() => SshSettings.parse('ssh://bob@host.com:22'), throwsA(isA<FormatException>()));
  });

  test('custom SNI replaces the TLS server name', () {
    final c = cfg(vless);
    expect(Links.supportsSni(vless), isTrue);
    final withSni = jsonDecode(Links.buildXrayConfig(vless, sni: 'my.sni.test'))
        as Map<String, dynamic>;
    final tls = (withSni['outbounds'] as List).first['streamSettings']['tlsSettings'];
    expect(tls['serverName'], 'my.sni.test');
    // The real certificate name is still checked (allowInsecure is gone).
    expect(tls['verifyPeerCertByName'], 'example.com');
    expect(tls.containsKey('allowInsecure'), isFalse);
    expect(c['outbounds'][0]['streamSettings']['tlsSettings']['serverName'], 'example.com');
  });

  test('custom SNI is refused for servers without TLS', () {
    const plain = 'vless://11111111-2222-3333-4444-555555555555@p.example.com:80?type=ws#plain';
    expect(Links.supportsSni(plain), isFalse);
    expect(() => Links.buildXrayConfig(plain, sni: 'x.test'),
        throwsA(predicate((e) => e is FormatException && e.message == 'sni_needs_tls')));
  });

  test('SSH withSni turns on TLS with that name', () {
    final s = SshSettings.parse('ssh://u:p@h.example.com:443#x').withSni('my.sni.test');
    expect(s.tls, isTrue);
    expect(s.sni, 'my.sni.test');
    expect(s.host, 'h.example.com');
    expect(Links.supportsSni('ssh://u:p@h.example.com:443#x'), isTrue);
  });

  test('DNS goes through the tunnel and needs no geoip file', () {
    final cfg = jsonDecode(Links.buildXrayConfig(vless)) as Map<String, dynamic>;
    final rules = (cfg['routing'] as Map)['rules'] as List;
    final dnsRule = rules.first as Map;
    expect(dnsRule['outboundTag'], 'dns-out');
    expect(dnsRule['inboundTag'], contains('tun'));
    expect(jsonEncode(cfg).contains('geoip:'), isFalse);
    // A direct port-853 rule stops the engine adding its own direct-DNS rules.
    expect(rules.any((r) => (r as Map)['outboundTag'] == 'direct' &&
        '${r['port']}'.contains('853')), isTrue);
    final servers = (cfg['dns'] as Map)['servers'] as List;
    expect(servers.every((s) => '$s'.startsWith('https://')), isTrue);
  });

  test('WebSocket link without a path gets "/" as a string', () {
    final c = jsonDecode(Links.buildXrayConfig(
        'vless://11111111-2222-3333-4444-555555555555@1.2.3.4:443?security=tls&type=ws&sni=example.com#x',
        vpn: true)) as Map<String, dynamic>;
    final ws = c['outbounds'][0]['streamSettings']['wsSettings'] as Map;
    expect(ws['path'], '/');
    final tags = (c['inbounds'] as List).map((i) => i['tag']).toList();
    expect(tags, contains('in_app_http'));
  });
}
