// ignore_for_file: avoid_print
// Payload tests. The live ones need local test servers (MRK_LIVE_SSH=1):
// sshd on 2222, payload proxy on 8888, WebSocket-like front on 8081,
// front answering with a page on 8082, CONNECT front to an echo server on 8083.
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/services/links.dart';
import 'package:mr_k_vpn/services/payload.dart';
import 'package:mr_k_vpn/services/ssh_tunnel.dart';

void main() {
  final live = Platform.environment['MRK_LIVE_SSH'] == '1';
  SshSettings ssh(int port) => SshSettings.parse(SshSettings.build(
      name: 't', host: '127.0.0.1', port: port, user: 'testu', password: 'Test-pass-123'));
  const ws = 'GET / HTTP/1.1[crlf]Host: front.example[crlf]Upgrade: websocket[crlf][crlf]';

  Future<SshTunnel> run(SshSettings s) async {
    final t = SshTunnel(s, onLog: (l) => print('  $l'));
    await t.start();
    expect(t.isUp, isTrue);
    await t.stop();
    return t;
  }

  test('placeholders', () {
    expect(Payload.expand('[method] [host_port] [protocol][crlf]Host: [host][crlf][crlf]', 'h', 22),
        'CONNECT h:22 HTTP/1.1\r\nHost: h\r\n\r\n');
    expect(Payload.expand('[raw][split]x', 'h', 1), 'CONNECT h:1 HTTP/1.1\r\n\r\n[split]x');
  });

  test('stripper drops answers, pages and 101, keeps data', () {
    final out = BytesBuilder();
    final s = HttpAnswerStripper(out.add);
    for (final chunk in [
      'HTTP/1.1 200 OK\r\nContent-Le', 'ngth: 5\r\n\r\nhel', 'loHTTP/1.1 101 Switching\r\n\r\n',
      '\x16\x03\x01DATA'
    ]) {
      s.add(Uint8List.fromList(latin1.encode(chunk)));
    }
    expect(latin1.decode(out.toBytes()), '\x16\x03\x01DATA');
  });

  test('xray forward keeps the real name', () {
    final c = jsonDecode(Links.buildXrayConfig(
        'vless://11111111-1111-1111-1111-111111111111@ex.com:443?type=ws&security=tls&path=%2Fws#a',
        forwardPort: 4567)) as Map;
    final o = (c['outbounds'] as List).first as Map;
    final v = ((o['settings'] as Map)['vnext'] as List).first as Map;
    expect(v['address'], '127.0.0.1');
    expect(v['port'], 4567);
    expect(((o['streamSettings'] as Map)['tlsSettings'] as Map)['serverName'], 'ex.com');
    expect((((o['streamSettings'] as Map)['wsSettings'] as Map)['headers'] as Map)['Host'], 'ex.com');
    expect(Links.addressOf('trojan://pw@t.com:8443?security=tls#c'), ('t.com', 8443));
  });

  test('payload to a plain SSH port: refused, clear error', () async {
    Object? err;
    try {
      await run(ssh(2222).withPayload(ws));
    } catch (e) {
      err = e;
    }
    expect('$err', 'payload_port_plain_ssh');
  }, skip: !live);
  test('payload port replaces the server port', () async {
    // Server link says 2222 (plain SSH); payload port 8081 is the front.
    final s = ssh(2222).withPayload(ws, port: 8081);
    expect(s.port, 8081);
    await run(s);
  }, skip: !live);
  test('closed payload port', () async {
    Object? err;
    try {
      await run(ssh(2222).withPayload(ws, port: 1));
    } catch (e) {
      err = e;
    }
    expect('$err', 'payload_port_closed');
  }, skip: !live);
  test('payload through a proxy', () => run(ssh(2222).withPayload('[raw]', proxy: '127.0.0.1:8888')),
      skip: !live);
  test('payload to a WebSocket front (101)', () => run(ssh(8081).withPayload(ws)), skip: !live);
  test('payload to a front answering with a page', () => run(ssh(8082).withPayload(ws)),
      skip: !live);

  test('forwarder (any server): payload first, answer removed, data piped', () async {
    final f = PayloadForwarder(
        host: 'real.example', port: 443, payload: 'CONNECT [host_port] HTTP/1.1[crlf]Host: bug.example[crlf][crlf]',
        proxy: '127.0.0.1:8083', onLog: (l) => print('  $l'));
    await f.start();
    final s = await Socket.connect('127.0.0.1', f.localPort);
    s.add(utf8.encode('ping-123'));
    final got = await s.first.timeout(const Duration(seconds: 5));
    expect(utf8.decode(got), 'ping-123');
    s.destroy();
    await f.stop();
  }, skip: !live);
}

