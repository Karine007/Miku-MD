import 'dart:async';

import 'package:google_mobile_ads/google_mobile_ads.dart' hide AppState;
import 'package:material_ui/material_ui.dart';

import '../config.dart';
import '../i18n.dart';
import 'app_state.dart';

/// Google AdMob: a banner on the Home screen and a full-screen ad after
/// connecting. Controlled from the admin panel (app settings):
///   ads_enabled            '1' or '0'
///   house_ad_text          extra message for Mr. K's own banner (optional)
///   admob_banner_id        AdMob banner ad unit ID
///   admob_interstitial_id  AdMob interstitial ad unit ID
/// Until real IDs are set, Google's test ads are used.
class Ads extends ChangeNotifier {
  Ads._();
  static final instance = Ads._();

  // Google's official test ad units (always safe to load).
  static const testBanner = 'ca-app-pub-3940256099942544/6300978111';
  static const testInterstitial = 'ca-app-pub-3940256099942544/1033173712';

  /// Minimum time between two full-screen ads.
  static const interstitialGap = Duration(minutes: 5);

  bool _started = false;
  bool _canRequest = false;
  InterstitialAd? _interstitial;
  DateTime _lastInterstitial = DateTime.fromMillisecondsSinceEpoch(0);
  AppState? _app;

  // What happened so far, shown in Settings → Ads check.
  String consentStatus = 'not checked yet';
  String sdkStatus = 'not started';
  String bannerStatus = 'not requested';
  String interstitialStatus = 'not requested';

  bool get testMode => _app?.storage.adsTestMode ?? false;

  /// Turns Google's test ads on or off on this phone and reloads the ads.
  void setTestMode(bool on) {
    _app?.storage.adsTestMode = on;
    _interstitial?.dispose();
    _interstitial = null;
    interstitialStatus = 'reloading';
    _loadInterstitial();
    notifyListeners();
  }

  void _changed() => notifyListeners();

  void _log(String line) => _app?.log('Ads: $line');

  /// Why ads are not shown, or null when they are.
  String? get offReason {
    final app = _app;
    if (app == null || !_started) return 'AdMob has not started yet';
    if (!houseEnabled) return 'turned off in the admin panel (ads_enabled)';
    if (!_canRequest) return 'no ad consent on this phone';
    if (!houseEnabled) return 'turned off in the admin panel (ads_enabled)';
    return null;
  }

  /// Asks for consent where the law requires it (EU/UK), then starts AdMob.
  Future<void> start(AppState app) async {
    _app = app;
    if (_started) return;
    _started = true;
    notifyListeners(); // Mr. K's own banner can show while Google starts.
    final done = Completer<void>();
    ConsentInformation.instance.requestConsentInfoUpdate(
      ConsentRequestParameters(),
      () => ConsentForm.loadAndShowConsentFormIfRequired((_) {
        if (!done.isCompleted) done.complete();
      }),
      (_) {
        if (!done.isCompleted) done.complete();
      },
    );
    await done.future.timeout(const Duration(seconds: 10), onTimeout: () {});
    _canRequest = await ConsentInformation.instance.canRequestAds();
    consentStatus = _canRequest ? 'OK' : 'not given (ads cannot be requested)';
    _log('consent $consentStatus');
    if (!_canRequest) {
      notifyListeners();
      return;
    }
    sdkStatus = 'starting';
    notifyListeners();
    try {
      await MobileAds.instance.initialize();
      sdkStatus = 'started';
    } catch (e) {
      sdkStatus = 'failed: $e';
    }
    _log('SDK $sdkStatus');
    _loadInterstitial();
    notifyListeners();
  }

  Map<String, dynamic> get _s => _app?.settings ?? const {};

  /// Google ads can be requested: on for everyone (with or without a
  /// plan) unless the admin turned ads off.
  bool get enabled => _canRequest && houseEnabled;

  /// Ads (Google's or Mr. K's own plan banners) are allowed at all.
  bool get houseEnabled {
    if (_app == null) return false;
    if (testMode) return true;
    return '${_s['ads_enabled'] ?? AppConfig.adsDefault}' == '1';
  }

  String get bannerId => _id('admob_banner_id', AppConfig.admobBannerId, testBanner);
  String get interstitialId =>
      _id('admob_interstitial_id', AppConfig.admobInterstitialId, testInterstitial);

  String _id(String key, String built, String test) {
    if (testMode) return test;
    final v = '${_s[key] ?? ''}'.trim();
    if (v.startsWith('ca-app-pub-')) return v;
    return built.startsWith('ca-app-pub-') ? built : test;
  }

  void _loadInterstitial() {
    if (!_canRequest) return;
    final unit = interstitialId;
    interstitialStatus = 'loading';
    InterstitialAd.load(
      adUnitId: unit,
      request: const AdRequest(),
      adLoadCallback: InterstitialAdLoadCallback(
        onAdLoaded: (ad) {
          _interstitial = ad;
          interstitialStatus = 'ready ✓ (shown after connecting)';
          _log('interstitial loaded ($unit)');
          notifyListeners();
        },
        onAdFailedToLoad: (e) {
          _interstitial = null;
          interstitialStatus = _failText(e);
          _log('interstitial $interstitialStatus ($unit)');
          notifyListeners();
          Future<void>.delayed(const Duration(minutes: 1), _loadInterstitial);
        },
      ),
    );
  }

  static String _failText(LoadAdError e) {
    final why = switch (e.code) {
      3 => 'no ad available right now (normal for new or unlisted apps)',
      2 => 'network error',
      1 => 'invalid request (check the ad unit ID)',
      0 => 'internal error',
      _ => e.message,
    };
    return 'no ad: $why [code ${e.code}]';
  }

  /// Called after a successful connection.
  void onConnected() {
    final ad = _interstitial;
    if (!enabled || ad == null) return;
    if (DateTime.now().difference(_lastInterstitial) < interstitialGap) return;
    _lastInterstitial = DateTime.now();
    _interstitial = null;
    ad.fullScreenContentCallback = FullScreenContentCallback(
      onAdDismissedFullScreenContent: (a) {
        a.dispose();
        _loadInterstitial();
      },
      onAdFailedToShowFullScreenContent: (a, _) {
        a.dispose();
        _loadInterstitial();
      },
    );
    ad.show();
  }
}

/// Adaptive banner. Shows nothing when ads are off or fail to load.
class AdBanner extends StatefulWidget {
  const AdBanner({super.key, required this.app, this.onHouseTap});
  final AppState app;

  /// Opens the plan screen when Mr. K's own banner is tapped.
  final VoidCallback? onHouseTap;

  @override
  State<AdBanner> createState() => _AdBannerState();
}

class _AdBannerState extends State<AdBanner> {
  BannerAd? _ad;
  bool _loaded = false;
  bool _loading = false;
  String? _unit;
  String? _failedUnit;
  DateTime _failedAt = DateTime.fromMillisecondsSinceEpoch(0);

  @override
  void initState() {
    super.initState();
    Ads.instance.addListener(_onAdsChanged);
  }

  void _onAdsChanged() {
    if (!mounted) return;
    setState(() {});
    _maybeLoad();
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _maybeLoad();
  }

  @override
  void didUpdateWidget(covariant AdBanner oldWidget) {
    super.didUpdateWidget(oldWidget);
    _maybeLoad();
  }

  Future<void> _maybeLoad() async {
    final ads = Ads.instance;
    if (!ads.enabled) {
      _dispose();
      return;
    }
    if (_loading || (_ad != null && _unit == ads.bannerId)) return;
    // Wait a minute before asking again for a unit that just had no ad.
    if (_ad == null && _failedUnit == ads.bannerId &&
        DateTime.now().difference(_failedAt) < const Duration(minutes: 1)) {
      return;
    }
    _dispose();
    ads.bannerStatus = 'loading';
    _loading = true;
    _unit = ads.bannerId;
    final width = MediaQuery.of(context).size.width.truncate();
    final size = await AdSize.getLargeAnchoredAdaptiveBannerAdSize(width) ?? AdSize.banner;
    if (!mounted) {
      _loading = false;
      return;
    }
    final ad = BannerAd(
      adUnitId: _unit!,
      size: size,
      request: const AdRequest(),
      listener: BannerAdListener(
        onAdLoaded: (_) {
          ads.bannerStatus = 'showing ✓';
          ads._log('banner loaded (${_unit ?? ''})');
          ads._changed();
          if (mounted) setState(() => _loaded = true);
        },
        onAdFailedToLoad: (a, e) {
          a.dispose();
          _failedUnit = a.adUnitId;
          _failedAt = DateTime.now();
          ads.bannerStatus = Ads._failText(e);
          ads._log('banner ${ads.bannerStatus} (${a.adUnitId})');
          ads._changed();
          if (mounted) {
            setState(() {
              _ad = null;
              _loaded = false;
            });
          }
        },
      ),
    );
    _ad = ad;
    _loading = false;
    await ad.load();
  }

  void _dispose() {
    _ad?.dispose();
    _ad = null;
    _loaded = false;
  }

  @override
  void dispose() {
    Ads.instance.removeListener(_onAdsChanged);
    _dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final ad = _ad;
    if (!Ads.instance.enabled || ad == null || !_loaded) {
      // No Google ad right now: show Mr. K's own plan banner instead.
      if (!Ads.instance.houseEnabled) return const SizedBox.shrink();
      return HouseAd(app: widget.app, onTap: widget.onHouseTap);
    }
    return SafeArea(
      top: false,
      child: SizedBox(
        width: ad.size.width.toDouble(),
        height: ad.size.height.toDouble(),
        child: AdWidget(ad: ad),
      ),
    );
  }
}


/// Mr. K's own banner: rotates through the plans for sale (from the admin
/// panel's offers, else the built-in list) and the admin's house_ad_text.
class HouseAd extends StatefulWidget {
  const HouseAd({super.key, required this.app, this.onTap});
  final AppState app;
  final VoidCallback? onTap;

  /// Used until the admin panel has offers.
  static const fallbackOffers = [
    {'name': '10 GB', 'data_gb': 10, 'days': 30, 'price': 1000},
    {'name': '20 GB', 'data_gb': 20, 'days': 30, 'price': 2000},
    {'name': '30 GB', 'data_gb': 30, 'days': 30, 'price': 3000},
    {'name': '1 week unlimited', 'data_gb': 0, 'days': 7, 'price': 3500},
  ];

  @override
  State<HouseAd> createState() => _HouseAdState();
}

class _HouseAdState extends State<HouseAd> {
  Timer? _timer;
  int _i = 0;

  @override
  void initState() {
    super.initState();
    _timer = Timer.periodic(const Duration(seconds: 6), (_) {
      if (mounted) setState(() => _i++);
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  List<String> _messages() {
    final remote = (widget.app.remote?['offers'] as List?) ?? const [];
    final offers = remote.isNotEmpty ? remote : HouseAd.fallbackOffers;
    final out = <String>[];
    for (final o in offers) {
      final m = Map<String, dynamic>.from(o as Map);
      final gb = (m['data_gb'] as num?) ?? 0;
      final days = (m['days'] as num?)?.toInt() ?? 0;
      final price = (m['price'] as num?)?.toInt() ?? 0;
      final data = gb == 0 ? t('house_unlimited') : '${_num(gb)} GB';
      final period = days == 7
          ? t('house_week')
          : days == 1
              ? t('house_day')
              : t('house_days', [days]);
      out.add(t('house_offer', [data, period, _price(price)]));
    }
    final extra = '${widget.app.settings['house_ad_text'] ?? ''}'.trim();
    if (extra.isNotEmpty) out.add(extra);
    return out;
  }

  static String _num(num n) => n == n.roundToDouble() ? '${n.toInt()}' : '$n';

  static String _price(int p) {
    final s = p.toString();
    final b = StringBuffer();
    for (var i = 0; i < s.length; i++) {
      if (i > 0 && (s.length - i) % 3 == 0) b.write(' ');
      b.write(s[i]);
    }
    return '$b FCFA';
  }

  @override
  Widget build(BuildContext context) {
    final msgs = _messages();
    final text = msgs[_i % msgs.length];
    return SafeArea(
      top: false,
      child: Material(
        color: const Color(0xFF1A1405),
        child: InkWell(
          onTap: widget.onTap,
          child: Container(
            height: 56,
            padding: const EdgeInsets.symmetric(horizontal: 12),
            decoration: const BoxDecoration(
              border: Border(top: BorderSide(color: Color(0x66F5B700))),
            ),
            child: Row(children: [
              Container(
                width: 34,
                height: 34,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  color: const Color(0xFFF5B700),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: const Text('K',
                    style: TextStyle(
                        color: Colors.black, fontWeight: FontWeight.w900, fontSize: 18)),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: AnimatedSwitcher(
                  duration: const Duration(milliseconds: 400),
                  child: Column(
                    key: ValueKey(text),
                    mainAxisAlignment: MainAxisAlignment.center,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('Mr. K VPN',
                          style: TextStyle(
                              color: Color(0xFFF5B700),
                              fontSize: 11,
                              fontWeight: FontWeight.bold)),
                      Text(text,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(
                              color: Colors.white, fontWeight: FontWeight.w600)),
                    ],
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                decoration: BoxDecoration(
                  color: const Color(0xFFF5B700),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Text(t('house_buy'),
                    style: const TextStyle(
                        color: Colors.black, fontWeight: FontWeight.bold)),
              ),
            ]),
          ),
        ),
      ),
    );
  }
}
