import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:dartssh2/dartssh2.dart';

import '../config.dart';
import 'links.dart';

/// Opens an SSH connection (optionally through an HTTP payload, a proxy
/// and/or TLS with a custom SNI) and serves a local SOCKS5 proxy on
/// 127.0.0.1:[AppConfig.sshSocksPort]. Xray, running the VPN, forwards all
/// traffic to that SOCKS proxy, and each connection becomes an SSH
/// "direct-tcpip" channel.
///
/// This app's own sockets are excluded from the VPN, so the SSH connection
/// itself never loops back into the tunnel.
class SshTunnel {
  SshTunnel(this.settings, {this.onLog, this.onDropped});

  final SshSettings settings;
  final void Function(String line)? onLog;

  /// Called when the SSH connection drops after it was up.
  final void Function()? onDropped;

  SSHClient? _client;
  ServerSocket? _server;
  bool _stopped = false;
  final _open = <Socket>{};

  static const _ua =
      'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0 Mobile Safari/537.36';

  bool get isUp => _client != null && !(_client!.isClosed);

  /// Connects and starts the local SOCKS server. Throws on failure.
  Future<void> start() async {
    _stopped = false;
    await _connect();
    _server = await ServerSocket.bind(
        InternetAddress.loopbackIPv4, AppConfig.sshSocksPort,
        shared: true);
    _server!.listen(_handleSocks, onError: (_) {});
  }

  Future<void> stop() async {
    _stopped = true;
    for (final s in _open.toList()) {
      s.destroy();
    }
    _open.clear();
    await _server?.close();
    _server = null;
    _client?.close();
    _client = null;
  }

  /// Re-opens the SSH connection (used for auto-reconnect).
  Future<void> reconnect() async {
    _client?.close();
    _client = null;
    await _connect();
  }

  /// True if host:port talks plain SSH (sends an "SSH-" banner first).
  Future<bool> _isPlainSsh(String host, int port) async {
    Socket? sock;
    try {
      sock = await Socket.connect(host, port, timeout: const Duration(seconds: 5));
      final first = await sock.first.timeout(const Duration(seconds: 4));
      return String.fromCharCodes(first.take(4)) == 'SSH-';
    } catch (_) {
      return false;
    } finally {
      sock?.destroy();
    }
  }

  Future<void> _connect() async {
    final s = settings;
    final targetHost = s.useProxy ? s.proxyHost : s.host;
    final targetPort = s.useProxy ? s.proxyPort : s.port;
    _log('Connecting to $targetHost:$targetPort'
        '${s.useProxy ? ' (proxy)' : ''}${s.tls ? ' with TLS' : ''}');

    Socket socket;
    try {
      socket = await Socket.connect(targetHost, targetPort,
          timeout: const Duration(seconds: 10));
    } on SocketException {
      throw const SshTunnelException('ssh_unreachable');
    }
    socket.setOption(SocketOption.tcpNoDelay, true);

    if (s.tls) {
      final sni = s.sni.isNotEmpty ? s.sni : s.host;
      try {
        // The certificate is not checked: the SSH layer inside does the
        // real encryption and authentication.
        socket = await SecureSocket.secure(socket,
            host: sni, onBadCertificate: (_) => true);
      } on Exception catch (e) {
        socket.destroy();
        _log('TLS error: $e');
        // Most common cause: the port is a plain SSH port (no SSL/stunnel),
        // so it answers "SSH-2.0-..." instead of a TLS handshake.
        if (!s.useProxy && await _isPlainSsh(targetHost, targetPort)) {
          throw const SshTunnelException('ssh_port_no_tls');
        }
        throw const SshTunnelException('ssh_tls_failed');
      }
      _log('TLS ready (SNI $sni)');
    }

    final wrapped = _TunnelSocket(socket, expectHttp: s.payload.isNotEmpty);
    if (s.payload.isNotEmpty) {
      await _sendPayload(socket, s);
      await wrapped.waitForHttp(const Duration(seconds: 4));
      if (wrapped.lastStatus.isNotEmpty) _log('Payload answer: ${wrapped.lastStatus}');
    }

    final client = SSHClient(
      wrapped,
      username: s.user,
      onPasswordRequest: s.password.isEmpty ? null : () => s.password,
      identities: s.privateKey.isEmpty ? null : SSHKeyPair.fromPem(s.privateKey),
      keepAliveInterval: const Duration(seconds: 15),
    );
    try {
      await client.authenticated.timeout(const Duration(seconds: 20));
    } on TimeoutException {
      client.close();
      throw const SshTunnelException('ssh_timeout');
    } on SSHAuthFailError {
      client.close();
      throw const SshTunnelException('ssh_auth_failed');
    } catch (e) {
      client.close();
      _log('SSH error: $e');
      throw const SshTunnelException('ssh_handshake_failed');
    }
    _log('SSH connected as ${s.user}');
    _client = client;
    client.done.whenComplete(() {
      if (identical(_client, client) && !_stopped) {
        _log('SSH connection lost');
        _client = null;
        onDropped?.call();
      }
    });
  }

  Future<void> _sendPayload(Socket socket, SshSettings s) async {
    final text = s.payload
        .replaceAll('[host_port]', '${s.host}:${s.port}')
        .replaceAll('[host]', s.host)
        .replaceAll('[port]', '${s.port}')
        .replaceAll('[ua]', _ua)
        .replaceAll('[crlf]', '\r\n')
        .replaceAll('[cr]', '\r')
        .replaceAll('[lf]', '\n')
        .replaceAll('\\r', '\r')
        .replaceAll('\\n', '\n');
    // [split] sends the parts separately, a short moment apart.
    final parts = text.split('[split]');
    for (var i = 0; i < parts.length; i++) {
      socket.add(latin1.encode(parts[i]));
      await socket.flush();
      if (i < parts.length - 1) {
        await Future<void>.delayed(const Duration(milliseconds: 300));
      }
    }
    _log('Payload sent (${text.length} bytes)');
  }

  // ------------------------------------------------------------ SOCKS5

  Future<void> _handleSocks(Socket local) async {
    _open.add(local);
    final reader = _Reader(local);
    try {
      final head = await reader.read(2);
      if (head[0] != 5) throw const FormatException('not socks5');
      await reader.read(head[1]); // auth methods
      local.add([5, 0]); // no authentication

      final req = await reader.read(4);
      if (req[1] != 1) {
        // Only CONNECT: SSH cannot carry UDP.
        local.add([5, 7, 0, 1, 0, 0, 0, 0, 0, 0]);
        await local.close();
        return;
      }
      String host;
      switch (req[3]) {
        case 1:
          host = InternetAddress.fromRawAddress(
                  Uint8List.fromList(await reader.read(4)))
              .address;
          break;
        case 3:
          final len = (await reader.read(1))[0];
          host = latin1.decode(await reader.read(len));
          break;
        case 4:
          host = InternetAddress.fromRawAddress(
                  Uint8List.fromList(await reader.read(16)))
              .address;
          break;
        default:
          throw const FormatException('bad address type');
      }
      final p = await reader.read(2);
      final port = (p[0] << 8) | p[1];

      final client = _client;
      if (client == null) {
        local.add([5, 1, 0, 1, 0, 0, 0, 0, 0, 0]);
        await local.close();
        return;
      }
      SSHForwardChannel channel;
      try {
        channel = await client
            .forwardLocal(host, port)
            .timeout(const Duration(seconds: 15));
      } catch (_) {
        local.add([5, 5, 0, 1, 0, 0, 0, 0, 0, 0]);
        await local.close();
        return;
      }
      local.add([5, 0, 0, 1, 0, 0, 0, 0, 0, 0]);

      // Pipe both ways.
      // close() (not destroy()) lets the last bytes reach the app first;
      // destroy() here cut the end off pages and downloads.
      channel.stream.listen(local.add,
          onDone: () => local.close().catchError((_) {}),
          onError: (_) => local.destroy());
      final rest = reader.leftover();
      if (rest.isNotEmpty) channel.sink.add(rest);
      reader.pipeRest(channel.sink.add, onDone: () {
        channel.sink.close();
      });
      await local.done.catchError((_) {});
      channel.destroy();
    } catch (_) {
      local.destroy();
    } finally {
      _open.remove(local);
    }
  }

  void _log(String line) => onLog?.call(line);
}

class SshTunnelException implements Exception {
  const SshTunnelException(this.code);
  final String code; // i18n key
  @override
  String toString() => code;
}

/// Wraps a socket for dartssh2 and removes any HTTP responses that the
/// proxy or server sends back to the payload before the SSH banner.
class _TunnelSocket implements SSHSocket {
  _TunnelSocket(this._socket, {required bool expectHttp})
      : _strip = expectHttp {
    _socket.listen(_onData,
        onError: (Object e) => _in.addError(e),
        onDone: () => _in.close(),
        cancelOnError: true);
  }

  final Socket _socket;
  final _in = StreamController<Uint8List>();
  final _buf = BytesBuilder(copy: false);
  bool _strip;
  final _httpSeen = Completer<void>();
  String lastStatus = '';

  Future<void> waitForHttp(Duration max) =>
      _httpSeen.future.timeout(max, onTimeout: () {});

  void _onData(Uint8List data) {
    if (!_strip) {
      _in.add(data);
      return;
    }
    _buf.add(data);
    while (true) {
      final bytes = _buf.toBytes();
      if (bytes.length < 5) return;
      if (latin1.decode(bytes.sublist(0, 5)) == 'HTTP/') {
        final end = _indexOf(bytes, const [13, 10, 13, 10]);
        if (end < 0) {
          if (bytes.length > 65536) _finish(bytes); // not a real header
          return;
        }
        final firstLine = latin1.decode(bytes.sublist(0, end)).split('\r\n').first;
        lastStatus = firstLine;
        if (!_httpSeen.isCompleted) _httpSeen.complete();
        _buf.clear();
        final rest = bytes.sublist(end + 4);
        if (rest.isEmpty) return;
        _buf.add(rest);
        continue;
      }
      _finish(bytes);
      return;
    }
  }

  void _finish(Uint8List bytes) {
    _strip = false;
    _buf.clear();
    if (!_httpSeen.isCompleted) _httpSeen.complete();
    if (bytes.isNotEmpty) _in.add(bytes);
  }

  static int _indexOf(Uint8List h, List<int> n) {
    for (var i = 0; i <= h.length - n.length; i++) {
      var ok = true;
      for (var j = 0; j < n.length; j++) {
        if (h[i + j] != n[j]) {
          ok = false;
          break;
        }
      }
      if (ok) return i;
    }
    return -1;
  }

  @override
  Stream<Uint8List> get stream => _in.stream;

  @override
  StreamSink<List<int>> get sink => _socket;

  @override
  Future<void> get done => _socket.done;

  @override
  Future<void> close() => _socket.close();

  @override
  void destroy() => _socket.destroy();

  @override
  Future<void> flush() => _socket.flush();
}

/// Reads exact byte counts from a socket, then hands the rest over.
class _Reader {
  _Reader(Stream<Uint8List> s) {
    _sub = s.listen(_onData, onDone: _onDone, onError: (_) => _onDone());
  }

  late final StreamSubscription<Uint8List> _sub;
  final _buf = <int>[];
  Completer<void>? _wait;
  bool _closed = false;
  void Function(Uint8List)? _pipe;
  void Function()? _pipeDone;

  void _onData(Uint8List d) {
    if (_pipe != null) {
      _pipe!(d);
      return;
    }
    _buf.addAll(d);
    _wait?.complete();
    _wait = null;
  }

  void _onDone() {
    _closed = true;
    _wait?.complete();
    _wait = null;
    _pipeDone?.call();
  }

  Future<List<int>> read(int n) async {
    while (_buf.length < n) {
      if (_closed) throw const SocketException('closed');
      _wait = Completer<void>();
      await _wait!.future.timeout(const Duration(seconds: 20));
    }
    final out = _buf.sublist(0, n);
    _buf.removeRange(0, n);
    return out;
  }

  Uint8List leftover() {
    final out = Uint8List.fromList(_buf);
    _buf.clear();
    return out;
  }

  void pipeRest(void Function(Uint8List) onData, {required void Function() onDone}) {
    _pipe = onData;
    _pipeDone = onDone;
    if (_closed) onDone();
  }

  Future<void> cancel() => _sub.cancel();
}
