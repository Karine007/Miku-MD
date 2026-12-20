import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/services/links.dart';
import 'package:mr_k_vpn/services/ssh_tunnel.dart';

void main() {
  test('SNI on a plain SSH port gives a clear error', () async {
    final server = await ServerSocket.bind(InternetAddress.loopbackIPv4, 0);
    server.listen((s) {
      s.write('SSH-2.0-OpenSSH_9.6\r\n');
      s.listen((_) {}, onError: (_) {}, onDone: s.destroy);
    });
    final t = SshTunnel(SshSettings(host: '127.0.0.1', port: server.port, user: 'u', password: 'p')
        .withSni('example.com'));
    Object? err;
    try {
      await t.start();
    } catch (e) {
      err = e;
    }
    expect('$err', contains('ssh_port_no_tls'));
    await server.close();
  });
}
