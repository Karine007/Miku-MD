import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mr_k_vpn/i18n.dart';
import 'package:mr_k_vpn/services/ads.dart';
import 'package:mr_k_vpn/services/app_state.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:mr_k_vpn/services/storage.dart';

void main() {
  testWidgets('Mr. K banner shows the plans', (tester) async {
    I18n.lang = 'en';
    SharedPreferences.setMockInitialValues({});
    final storage = await Storage.open();
    final app = AppState.forTest(storage);
    await tester.pumpWidget(MaterialApp(
        home: Scaffold(bottomNavigationBar: HouseAd(app: app))));
    expect(find.text('10 GB · 30 days · 1 000 FCFA'), findsOneWidget);
    await tester.pump(const Duration(seconds: 19));
    await tester.pump(const Duration(seconds: 1));
    expect(find.text('Unlimited data · 1 week · 3 500 FCFA'), findsOneWidget);
  });
}
