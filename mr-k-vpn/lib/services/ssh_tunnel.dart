import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:dartssh2/dartssh2.dart';

import '../config.dart';
import 'links.dart';
import 'payload.dart';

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


  bool get isUp => _client != null && !(_client!.isClosed);

  /// True when the payload port turned out to be a plain SSH port.
  bool plainSshPort = false;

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
      throw SshTunnelException(
          s.payload.isNotEmpty && !s.useProxy ? 'payload_port_closed' : 'ssh_unreachable');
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
      // A plain SSH port greets first ("SSH-2.0-…"); it is noted so a
      // failure can say why (such a port drops anything that is not SSH).
      final greeted = !s.useProxy && await wrapped.greetsFirst(const Duration(milliseconds: 600));
      if (greeted) _log('Port ${s.port} answered with SSH at once (plain SSH port)');
      final n = await Payload.send(socket, Payload.expand(s.payload, s.host, s.port));
      _log('Payload sent ($n bytes) to $targetHost:$targetPort');
      await wrapped.waitForBanner(const Duration(seconds: 6));
      if (wrapped.lastStatus.isNotEmpty) _log('Payload answer: ${wrapped.lastStatus}');
      plainSshPort = greeted;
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
      throw SshTunnelException(_payloadFailure(s, wrapped) ?? 'ssh_timeout');
    } on SSHAuthFailError {
      client.close();
      throw const SshTunnelException('ssh_auth_failed');
    } catch (e) {
      client.close();
      _log('SSH error: $e');
      throw SshTunnelException(_payloadFailure(s, wrapped) ?? 'ssh_handshake_failed');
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

  /// Why a payload connection failed, when it can be told.
  String? _payloadFailure(SshSettings s, _TunnelSocket w) {
    if (s.payload.isEmpty) return null;
    if (plainSshPort) return 'payload_port_plain_ssh';
    if (!w.sawBanner) return w.lastStatus.isNotEmpty ? 'payload_no_ssh_after' : 'payload_no_answer';
    return null;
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

/// Wraps a socket for dartssh2. After a payload, everything the proxy or
/// front sends back (HTTP answers, pages, 101 Switching Protocols…) is
/// dropped until the server's SSH greeting ("SSH-") appears.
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
  int _dropped = 0;
  static final _greetings = [latin1.encode('SSH-2.0-'), latin1.encode('SSH-1.99-')];
  final _banner = Completer<void>();
  final _first = Completer<bool>();
  String lastStatus = '';

  /// Waits up to [max] for the first bytes; true if they are an SSH greeting.
  Future<bool> greetsFirst(Duration max) =>
      _first.future.timeout(max, onTimeout: () => false);

  bool get sawBanner => _banner.isCompleted;

  Future<void> waitForBanner(Duration max) =>
      _banner.future.timeout(max, onTimeout: () {});

  void _onData(Uint8List data) {
    if (!_first.isCompleted) {
      _first.complete(data.length >= 4 && latin1.decode(data.sublist(0, 4)) == 'SSH-');
    }
    if (!_strip) {
      _in.add(data);
      return;
    }
    _buf.add(data);
    final bytes = _buf.toBytes();
    if (lastStatus.isEmpty && bytes.length >= 5 && latin1.decode(bytes.sublist(0, 5)) == 'HTTP/') {
      final eol = bytes.indexOf(13);
      if (eol > 0) lastStatus = latin1.decode(bytes.sublist(0, eol));
    }
    // The SSH greeting, wherever it starts (a page body may come right
    // before it, without a line break).
    for (final g in _greetings) {
      final i = HttpAnswerStripper.indexOf(bytes, g);
      if (i >= 0) {
        _strip = false;
        _buf.clear();
        if (!_banner.isCompleted) _banner.complete();
        _in.add(Uint8List.sublistView(bytes, i));
        return;
      }
    }
    // Keep only the tail (a greeting may be split across reads).
    const keep = 9;
    if (bytes.length > keep) {
      _dropped += bytes.length - keep;
      _buf.clear();
      _buf.add(Uint8List.sublistView(bytes, bytes.length - keep));
    }
    if (_dropped > 4 * 1024 * 1024) {
      _socket.destroy(); // never found an SSH server behind the payload
    }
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
