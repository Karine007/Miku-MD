import 'package:flutter_test/flutter_test.dart';
import 'package:mr_k_vpn/services/updater.dart';

void main() {
  test('version compare', () {
    expect(isNewerVersion('1.2.1', '1.2.0'), isTrue);
    expect(isNewerVersion('1.10.0', '1.9.9'), isTrue);
    expect(isNewerVersion('1.2.0', '1.2.0'), isFalse);
    expect(isNewerVersion('1.1.9', '1.2.0'), isFalse);
    expect(isNewerVersion('2.0', '1.9.9'), isTrue);
    expect(isNewerVersion('1.2.1+19', '1.2.0'), isTrue);
  });
}
