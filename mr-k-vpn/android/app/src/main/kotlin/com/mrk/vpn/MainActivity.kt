package com.mrk.vpn

import android.content.Intent
import android.os.Build
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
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
