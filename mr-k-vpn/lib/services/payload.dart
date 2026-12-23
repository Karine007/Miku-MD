import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

/// HTTP payloads ("HTTP injector" style): a request sent first on the
/// connection, to a proxy or to the server's front, before the real
/// protocol (SSH, VLESS, Trojan…) starts.
class Payload {
  static const _ua =
      'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0 Mobile Safari/537.36';

  /// Fills in the placeholders for the real server [host]:[port].
  static String expand(String raw, String host, int port) {
    final hp = '$host:$port';
    return raw
        .replaceAll('[real_raw]', 'CONNECT $hp HTTP/1.1[crlf][crlf]')
        .replaceAll('[raw]', 'CONNECT $hp HTTP/1.1[crlf][crlf]')
        .replaceAll('[netData]', 'CONNECT $hp HTTP/1.1')
        .replaceAll('[method]', 'CONNECT')
        .replaceAll('[host_port]', hp)
        .replaceAll('[ssh]', hp)
        .replaceAll('[host]', host)
        .replaceAll('[port]', '$port')
        .replaceAll('[protocol]', 'HTTP/1.1')
        .replaceAll('[ua]', _ua)
        .replaceAll('[crlf]', '\r\n')
        .replaceAll('[lfcr]', '\n\r')
        .replaceAll('[cr]', '\r')
        .replaceAll('[lf]', '\n')
        .replaceAll('\\r', '\r')
        .replaceAll('\\n', '\n')
        .replaceAll('[delay_split]', '[split]')
        .replaceAll('[instant_split]', '[split]');
  }

  /// Writes the expanded payload; [split] parts go out a moment apart.
  static Future<int> send(Socket socket, String expanded) async {
    final parts = expanded.split('[split]');
    var n = 0;
    for (var i = 0; i < parts.length; i++) {
      final bytes = utf8.encode(parts[i]);
      n += bytes.length;
      if (bytes.isNotEmpty) {
        socket.add(bytes);
        await socket.flush();
      }
      if (i < parts.length - 1) {
        await Future<void>.delayed(const Duration(milliseconds: 300));
      }
    }
    return n;
  }

  /// Parses "host:port". Throws FormatException('ssh_bad_proxy').
  static (String, int) parseHostPort(String v) {
    final p = v.trim();
    final i = p.lastIndexOf(':');
    final port = i > 0 ? int.tryParse(p.substring(i + 1)) ?? 0 : 0;
    if (i <= 0 || port <= 0 || port > 65535) throw const FormatException('ssh_bad_proxy');
    return (p.substring(0, i), port);
  }
}

/// Removes the HTTP answers (status line, headers and a Content-Length
/// body) that a proxy or front sends back to the payload, then passes the
/// rest through untouched.
class HttpAnswerStripper {
  HttpAnswerStripper(this.onData);
  final void Function(Uint8List) onData;
  final _buf = BytesBuilder(copy: false);
  bool _done = false;
  int _skipBody = 0;
  String lastStatus = '';

  void add(Uint8List data) {
    if (_done) {
      onData(data);
      return;
    }
    _buf.add(data);
    while (true) {
      var bytes = _buf.takeBytes();
      if (_skipBody > 0) {
        final n = bytes.length < _skipBody ? bytes.length : _skipBody;
        _skipBody -= n;
        bytes = Uint8List.sublistView(bytes, n);
        if (_skipBody > 0) return;
      }
      if (bytes.isEmpty) return;
      if (bytes.length < 5) {
        if (latin1.decode(bytes) == 'HTTP/'.substring(0, bytes.length)) {
          _buf.add(bytes);
          return;
        }
        _pass(bytes);
        return;
      }
      if (latin1.decode(bytes.sublist(0, 5)) != 'HTTP/') {
        _pass(bytes);
        return;
      }
      final end = indexOf(bytes, const [13, 10, 13, 10]);
      if (end < 0) {
        if (bytes.length > 65536) {
          _pass(bytes);
        } else {
          _buf.add(bytes);
        }
        return;
      }
      final head = latin1.decode(bytes.sublist(0, end));
      lastStatus = head.split('\r\n').first;
      final cl = RegExp(r'^content-length:\s*(\d+)', caseSensitive: false, multiLine: true)
          .firstMatch(head);
      final code = int.tryParse(lastStatus.split(' ').elementAtOrNull(1) ?? '') ?? 0;
      // A 1xx / 101 / CONNECT 200 answer has no body.
      _skipBody = (cl != null && code >= 200 && !lastStatus.contains('established'))
          ? int.parse(cl.group(1)!)
          : 0;
      _buf.add(Uint8List.sublistView(bytes, end + 4));
    }
  }

  void _pass(Uint8List bytes) {
    _done = true;
    if (bytes.isNotEmpty) onData(bytes);
  }

  static int indexOf(Uint8List h, List<int> n) {
    outer:
    for (var i = 0; i <= h.length - n.length; i++) {
      for (var j = 0; j < n.length; j++) {
        if (h[i + j] != n[j]) continue outer;
      }
      return i;
    }
    return -1;
  }
}

/// Local forwarder for non-SSH servers (VLESS, VMess, Trojan…): the VPN
/// engine connects to 127.0.0.1:[port] instead of the server; each
/// connection is opened to the server (or [proxy]), the payload is sent
/// first, the proxy's HTTP answer is removed, and the rest is piped.
class PayloadForwarder {
  PayloadForwarder({
    required this.host,
    required this.port,
    required this.payload,
    this.proxy = '',
    this.tls = false,
    this.sni,
    this.onLog,
  });

  final String host;
  final int port;
  final String payload;
  final String proxy;
  final bool tls;      // wrap the connection to the server/proxy in SSL/TLS
  final String? sni;   // TLS server name; null = the server host
  final void Function(String)? onLog;

  ServerSocket? _server;
  final _open = <Socket>{};
  bool _logged = false;

  int get localPort => _server!.port;

  Future<void> start() async {
    if (proxy.trim().isNotEmpty) Payload.parseHostPort(proxy); // validates
    _server = await ServerSocket.bind(InternetAddress.loopbackIPv4, 0);
    _server!.listen(_handle, onError: (_) {});
  }

  Future<void> stop() async {
    for (final s in _open.toList()) {
      s.destroy();
    }
    _open.clear();
    await _server?.close();
    _server = null;
  }

  Future<void> _handle(Socket local) async {
    _open.add(local);
    Socket? remote;
    try {
      final (h, p) = proxy.trim().isNotEmpty ? Payload.parseHostPort(proxy) : (host, port);
      Socket sock = await Socket.connect(h, p, timeout: const Duration(seconds: 10));
      sock.setOption(SocketOption.tcpNoDelay, true);
      if (tls) {
        sock = await SecureSocket.secure(sock,
            host: (sni != null && sni!.isNotEmpty) ? sni : host,
            onBadCertificate: (_) => true);
      }
      remote = sock;
      _open.add(remote);
      final r = remote;
      final strip = HttpAnswerStripper(local.add);
      r.listen(strip.add,
          onDone: () => local.close().catchError((_) {}),
          onError: (_) => local.destroy());
      final n = await Payload.send(r, Payload.expand(payload, host, port));
      if (!_logged) {
        _logged = true;
        onLog?.call('Payload sent ($n bytes) to $h:$p');
        Future<void>.delayed(const Duration(seconds: 3), () {
          if (strip.lastStatus.isNotEmpty) onLog?.call('Payload answer: ${strip.lastStatus}');
        });
      }
      local.listen(r.add, onDone: () => r.close().catchError((_) {}), onError: (_) => r.destroy());
      await Future.wait([local.done, r.done]).catchError((_) => <dynamic>[]);
    } catch (e) {
      if (!_logged) onLog?.call('Payload connection failed: $e');
      local.destroy();
      remote?.destroy();
    } finally {
      _open.remove(local);
      if (remote != null) _open.remove(remote);
    }
  }
}
