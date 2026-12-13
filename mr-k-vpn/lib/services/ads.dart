import 'dart:async';

import 'package:google_mobile_ads/google_mobile_ads.dart' hide AppState;
import 'package:material_ui/material_ui.dart';

import '../config.dart';
import 'app_state.dart';

/// Google AdMob: a banner on the Home screen and a full-screen ad after
/// connecting. Controlled from the admin panel (app settings):
///   ads_enabled            '1' or '0'
///   ads_for_paying_users   '1' to also show ads to users with an active plan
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
    if (!_canRequest) return 'no ad consent on this phone';
    if (testMode) return null;
    if ('${_s['ads_enabled'] ?? AppConfig.adsDefault}' != '1') {
      return 'turned off in the admin panel (ads_enabled)';
    }
    if (app.planActive && '${_s['ads_for_paying_users'] ?? '0'}' != '1') {
      return 'this phone has an active plan (ads_for_paying_users is 0)';
    }
    return null;
  }

  /// Asks for consent where the law requires it (EU/UK), then starts AdMob.
  Future<void> start(AppState app) async {
    _app = app;
    if (_started) return;
    _started = true;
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

  /// Ads are shown unless the admin turned them off, and (by default) not
  /// to users with an active plan.
  bool get enabled {
    final app = _app;
    if (app == null || !_canRequest) return false;
    if (testMode) return true;
    if ('${_s['ads_enabled'] ?? AppConfig.adsDefault}' != '1') return false;
    if (app.planActive && '${_s['ads_for_paying_users'] ?? '0'}' != '1') return false;
    return true;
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
  const AdBanner({super.key, required this.app});
  final AppState app;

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
    if (mounted) _maybeLoad();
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
    if (!Ads.instance.enabled || ad == null || !_loaded) return const SizedBox.shrink();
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
