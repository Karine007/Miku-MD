// ignore_for_file: avoid_print
// SSL + payload live test. Needs: sshd 2222, ws relay 9080->2222,
// TLS front 9443->9080. Skipped unless MRK_LIVE_SSH=1.
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/services/links.dart';
import 'package:mr_k_vpn/services/ssh_tunnel.dart';

void main() {
  final live = Platform.environment['MRK_LIVE_SSH'] == '1';
  const ws = 'GET / HTTP/1.1[crlf]Host: front.example[crlf]Upgrade: websocket[crlf][crlf]';
  SshSettings ssh(int port) => SshSettings.parse(SshSettings.build(
      name: 't', host: '127.0.0.1', port: port, user: 'testu', password: 'Test-pass-123'));

  test('SSL + payload: TLS wrap, then payload, then SSH', () async {
    // withSni turns on TLS; withPayload adds the payload and the port.
    final s = ssh(2222).withSni('my.name.example').withPayload(ws, port: 9443);
    expect(s.tls, isTrue);
    expect(s.port, 9443);
    final t = SshTunnel(s, onLog: (l) => print('  $l'));
    await t.start();
    expect(t.isUp, isTrue);
    await t.stop();
  }, skip: !live);
}
