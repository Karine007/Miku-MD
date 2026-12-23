// ignore_for_file: avoid_print
// Live test against a local sshd (port 2222), a payload proxy (8888) and a
// TLS front (4443). Skipped unless MRK_LIVE_SSH=1.
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/services/links.dart';
import 'package:mr_k_vpn/services/ssh_tunnel.dart';

void main() {
  final live = Platform.environment['MRK_LIVE_SSH'] == '1';
  final base = SshSettings.parse(SshSettings.build(
      name: 't', host: '127.0.0.1', port: 2222, user: 'testu', password: 'Test-pass-123'));

  Future<void> run(SshSettings s) async {
    final t = SshTunnel(s, onLog: (l) => print('  $l'));
    await t.start();
    expect(t.isUp, isTrue);
    await t.stop();
  }

  test('plain SSH', () => run(base), skip: !live);
  test('payload through proxy', () async {
    await run(base.withPayload(
        'CONNECT [host_port] HTTP/1.1[crlf]Host: front.example[crlf]X-Online-Host: [host][crlf][crlf]',
        proxy: '127.0.0.1:8888'));
  }, skip: !live);
  test('SNI over TLS front', () async {
    final s = SshSettings.parse(SshSettings.build(
            name: 't', host: '127.0.0.1', port: 4443, user: 'testu', password: 'Test-pass-123'))
        .withSni('my.sni.example');
    await run(s);
  }, skip: !live);
  test('preset parsing', () {
    final p = VpnServer.preset({
      'id': 'x', 'name': 'P', 'mode': 'payload', 'payload': 'GET /', 'proxy': '1.2.3.4:80',
      'sni': 'tls.name', 'tls': true, 'free': true, 'link': 'ssh://u:p@h:22#n',
    });
    expect(p.id, 'preset-x');
    expect(p.fromPlan, isFalse);
    expect(p.sni, 'tls.name'); // kept as the TLS name for payload + SSL
    expect(p.tls, isTrue);
    expect(p.payload, 'GET /');
    expect(p.proxy, '1.2.3.4:80');
    expect(() => base.withPayload('x', proxy: 'bad'), throwsFormatException);
  });
}
