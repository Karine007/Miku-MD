// ignore_for_file: avoid_print
// Full data-path test: SOCKS (local) -> SSH -> destination.
// Needs sshd 2222, an HTTP target on 8099, a ws relay 9080->2222.
// Skipped unless MRK_LIVE_SSH=1.
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:async/async.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/config.dart';
import 'package:mr_k_vpn/services/links.dart';
import 'package:mr_k_vpn/services/ssh_tunnel.dart';

void main() {
  final live = Platform.environment['MRK_LIVE_SSH'] == '1';
  SshSettings ssh(int port) => SshSettings.parse(SshSettings.build(
      name: 't', host: '127.0.0.1', port: port, user: 'testu', password: 'Test-pass-123'));
  const ws = 'GET / HTTP/1.1[crlf]Host: x[crlf]Upgrade: websocket[crlf][crlf]';

  // Makes an HTTP GET to 127.0.0.1:8099 through the local SOCKS5 proxy.
  Future<String> throughSocks() async {
    final s = await Socket.connect('127.0.0.1', AppConfig.sshSocksPort);
    s.add([5, 1, 0]); // greeting, no auth
    await s.flush();
    final q = StreamQueue(s);
    final greet = await q.next;
    expect(greet, [5, 0]);
    // CONNECT 127.0.0.1:8099
    s.add([5, 1, 0, 1, 127, 0, 0, 1, (8099 >> 8), (8099 & 0xff)]);
    await s.flush();
    final reply = await q.next;
    expect(reply[1], 0, reason: 'SOCKS connect failed');
    s.add(utf8.encode('GET / HTTP/1.1\r\nHost: t\r\nConnection: close\r\n\r\n'));
    await s.flush();
    final buf = BytesBuilder();
    while (await q.hasNext) {
      buf.add(await q.next);
      if (utf8.decode(buf.toBytes(), allowMalformed: true).contains('OK')) break;
    }
    await s.close();
    return utf8.decode(buf.toBytes(), allowMalformed: true);
  }

  Future<void> check(SshSettings settings, String label) async {
    final t = SshTunnel(settings, onLog: (l) => print('  [$label] $l'));
    await t.start();
    expect(t.isUp, isTrue);
    final body = await throughSocks().timeout(const Duration(seconds: 20));
    expect(body, contains('OK'), reason: '$label: no data through the tunnel');
    print('  [$label] got data through the tunnel OK');
    await t.stop();
  }

  test('data flows: plain SSH', () => check(ssh(2222), 'plain'), skip: !live);
  test('data flows: payload via relay', () => check(ssh(9080).withPayload(ws), 'payload'),
      skip: !live);
}
