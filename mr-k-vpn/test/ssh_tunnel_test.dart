// Runs the SSH tunnel against a real SSH server.
// Needs: SSH_TEST_HOST (default 127.0.0.1), SSH_TEST_PORT, SSH_TEST_USER,
// SSH_TEST_PASS, and optional gateways (see README "Testing").
// Skipped when SSH_TEST_USER is not set.
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/config.dart';
import 'package:mr_k_vpn/services/links.dart';
import 'package:mr_k_vpn/services/ssh_tunnel.dart';

final env = Platform.environment;
final user = env['SSH_TEST_USER'];
final pass = env['SSH_TEST_PASS'] ?? '';
final sshPort = int.parse(env['SSH_TEST_PORT'] ?? '22');
final targetPort = int.parse(env['SSH_TEST_TARGET_PORT'] ?? '9000');

/// Fetches http://127.0.0.1:[targetPort]/ through the local SOCKS5 server.
Future<String> fetchThroughSocks() async {
  final s = await Socket.connect('127.0.0.1', AppConfig.sshSocksPort);
  final chunks = <int>[];
  final done = s.listen(chunks.addAll).asFuture<void>();
  Future<void> waitFor(int n) async {
    for (var i = 0; i < 100 && chunks.length < n; i++) {
      await Future<void>.delayed(const Duration(milliseconds: 20));
    }
  }

  s.add([5, 1, 0]);
  await waitFor(2);
  expect(chunks.sublist(0, 2), [5, 0]);
  chunks.clear();
  s.add([5, 1, 0, 3, 9, ...ascii.encode('127.0.0.1'), targetPort >> 8, targetPort & 255]);
  await waitFor(10);
  expect(chunks[1], 0, reason: 'SOCKS CONNECT should succeed');
  chunks.clear();
  s.add(ascii.encode('GET / HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n'));
  await done.timeout(const Duration(seconds: 10));
  return latin1.decode(chunks);
}

Future<void> runCase(SshSettings settings) async {
  final logs = <String>[];
  final tunnel = SshTunnel(settings, onLog: logs.add);
  try {
    await tunnel.start();
    final body = await fetchThroughSocks();
    expect(body, startsWith('HTTP/1.0 200'), reason: logs.join('\n'));
    // A second request on the same SSH connection.
    expect(await fetchThroughSocks(), startsWith('HTTP/1.0 200'));
  } finally {
    await tunnel.stop();
  }
}

void main() {
  final skip = user == null ? 'Set SSH_TEST_USER to run' : null;

  test('direct SSH', () async {
    await runCase(SshSettings(host: '127.0.0.1', port: sshPort, user: user!, password: pass));
  }, skip: skip);

  test('SSH through an HTTP payload gateway', () async {
    await runCase(SshSettings.parse(SshSettings.build(
      name: 'p',
      host: '127.0.0.1',
      port: sshPort,
      user: user!,
      password: pass,
      proxy: '127.0.0.1:${env['SSH_TEST_PAYLOAD_PORT'] ?? '8888'}',
      payload: 'GET /ws HTTP/1.1[crlf]Host: [host][crlf]Upgrade: websocket[crlf]'
          'Connection: Upgrade[crlf]User-Agent: [ua][crlf][crlf]',
    )));
  }, skip: skip ?? (env['SSH_TEST_PAYLOAD_PORT'] == null ? 'no payload gateway' : null));

  test('SSH over TLS with SNI', () async {
    await runCase(SshSettings.parse(SshSettings.build(
      name: 't',
      host: '127.0.0.1',
      port: int.parse(env['SSH_TEST_TLS_PORT'] ?? '8443'),
      user: user!,
      password: pass,
      sni: 'cdn.example.com',
      tls: true,
    )));
  }, skip: skip ?? (env['SSH_TEST_TLS_PORT'] == null ? 'no TLS gateway' : null));

  test('SSH over TLS + payload', () async {
    await runCase(SshSettings.parse(SshSettings.build(
      name: 'tp',
      host: '127.0.0.1',
      port: int.parse(env['SSH_TEST_TLS_PAYLOAD_PORT'] ?? '8444'),
      user: user!,
      password: pass,
      payload: 'GET / HTTP/1.1[crlf]Host: [host][crlf][split][crlf]',
      tls: true,
    )));
  }, skip: skip ?? (env['SSH_TEST_TLS_PAYLOAD_PORT'] == null ? 'no TLS gateway' : null));

  test('wrong password is reported', () async {
    final t = SshTunnel(SshSettings(host: '127.0.0.1', port: sshPort, user: user!, password: 'wrong'));
    await expectLater(t.start(), throwsA(isA<SshTunnelException>()));
    await t.stop();
  }, skip: skip);
}
