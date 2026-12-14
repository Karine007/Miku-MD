package com.mrk.vpn

import android.content.Intent
import android.os.Build
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.EventChannel
import io.flutter.plugin.common.MethodChannel
import android.content.Context
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities

class MainActivity : FlutterActivity() {
    private var netCallback: ConnectivityManager.NetworkCallback? = null

    override fun onCreate(savedInstanceState: android.os.Bundle?) {
        super.onCreate(savedInstanceState)
        // Show a crash report saved by MrKApplication on the last run, once.
        val f = java.io.File(filesDir, "last_crash.txt")
        if (f.exists()) {
            val report = try { f.readText() } catch (_: Throwable) { "" }
            f.delete()
            if (report.isNotEmpty()) {
                startActivity(Intent(this, CrashActivity::class.java).putExtra("report", report))
            }
        }
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        // Tells Dart when the phone's own network changes (Wi-Fi <-> mobile
        // data). This app is outside its VPN, so it sees the real network.
        EventChannel(flutterEngine.dartExecutor.binaryMessenger, "mrk/network")
            .setStreamHandler(object : EventChannel.StreamHandler {
                override fun onListen(args: Any?, sink: EventChannel.EventSink) {
                    val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
                    val main = android.os.Handler(mainLooper)
                    val cb = object : ConnectivityManager.NetworkCallback() {
                        override fun onCapabilitiesChanged(n: Network, caps: NetworkCapabilities) {
                            val kind = when {
                                caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) -> "wifi"
                                caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) -> "mobile"
                                caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) -> "ethernet"
                                else -> "other"
                            }
                            main.post { sink.success("$kind:${n}") }
                        }
                        override fun onLost(n: Network) {
                            main.post { sink.success("none:${n}") }
                        }
                    }
                    try {
                        cm.registerDefaultNetworkCallback(cb)
                        netCallback = cb
                    } catch (_: Throwable) {}
                }
                override fun onCancel(args: Any?) {
                    val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
                    netCallback?.let { try { cm.unregisterNetworkCallback(it) } catch (_: Throwable) {} }
                    netCallback = null
                }
            })
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mrk/keepalive")
            .setMethodCallHandler { call, result ->
                val intent = Intent(this, KeepAliveService::class.java)
                when (call.method) {
                    "start" -> {
                        intent.putExtra("title", call.argument<String>("title") ?: "Mr. K VPN")
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                            startForegroundService(intent)
                        } else {
                            startService(intent)
                        }
                        result.success(true)
                    }
                    "stop" -> {
                        stopService(intent)
                        result.success(true)
                    }
                    else -> result.notImplemented()
                }
            }
    }
}
