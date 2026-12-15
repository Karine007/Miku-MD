import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/services/mkr.dart';

void main() {
  const link = 'ssh://user:p%40ss@1.2.3.4:22?sni=example.com&tls=1#My%20SSH';

  test('own-server file round trip; settings are not readable in the file', () {
    final f = MkrFile(id: 'ABCDEFGH23', token: 'tok123', name: 'Paul 10GB', gb: 10, days: 30, link: link);
    final text = f.encode();
    expect(MkrFile.looksLike(text), isTrue);
    expect(text.contains('1.2.3.4'), isFalse);
    expect(text.contains('user'), isFalse);
    final back = MkrFile.decode(text);
    expect(back.id, 'ABCDEFGH23');
    expect(back.token, 'tok123');
    expect(back.name, 'Paul 10GB');
    expect(back.gb, 10);
    expect(back.days, 30);
    expect(back.link, link);
    expect(f.fileName, 'Paul_10GB.mkr');
  });

  test('plan-server file carries no settings', () {
    final f = MkrFile(id: 'X', token: 't', name: 'n', gb: 2, days: 7);
    expect(MkrFile.decode(f.encode()).link, isNull);
  });

  test('damaged files are refused', () {
    expect(() => MkrFile.decode('hello'), throwsFormatException);
    expect(() => MkrFile.decode('MRKVPN1\n!!!'), throwsFormatException);
    expect(MkrFile.looksLike('vless://x'), isFalse);
  });

  test('a file still works after chat apps add spaces or line breaks', () {
    final f = MkrFile(id: 'ID', token: 't', name: 'n', gb: 0, days: 1, link: link);
    expect(MkrFile.decode('  ${f.encode()}\r\n\r\n').link, link);
  });

  test('limits: expiry, data, cancelled, needs internet', () {
    ImportedConfig c({int limit = 1000, int used = 0, DateTime? exp, String? dead, String l = link}) =>
        ImportedConfig(id: 'i', token: 't', name: 'n', link: l, dataLimit: limit,
            dataUsed: used, days: 1, expiresAt: exp, dead: dead);
    final later = DateTime.now().add(const Duration(days: 1));
    expect(c(exp: later).endReason(0), isNull);
    expect(c(exp: later).endReason(999), isNull);
    expect(c(exp: later).endReason(1000), 'config_data_used_up');
    expect(c(limit: 0, used: 1 << 40, exp: later).endReason(0), isNull); // unlimited
    expect(c(exp: DateTime.now().subtract(const Duration(minutes: 1))).endReason(0), 'config_expired');
    expect(c(dead: 'config_revoked').endReason(0), 'config_revoked');
    expect(c(l: '').endReason(0), 'config_needs_internet');
    final x = c()..apply({'name': 'New', 'link': 'ssh://a@b:22', 'data_limit': 5, 'data_used': 1,
        'expires_at': later.toIso8601String(), 'revoked': false});
    expect(x.activated, isTrue);
    expect(x.link, 'ssh://a@b:22');
    expect(x.endReason(0), isNull);
    final json = ImportedConfig.fromJson(x.toJson());
    expect(json.link, x.link);
    expect(json.activated, isTrue);
  });
}
