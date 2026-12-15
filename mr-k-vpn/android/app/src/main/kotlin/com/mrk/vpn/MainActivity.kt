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
    private var filesChannel: MethodChannel? = null
    private var pendingFile: String? = null

    /** Text of a file opened with the app (VIEW or SEND), or null. */
    private fun readOpenedFile(intent: Intent?): String? {
        if (intent == null) return null
        val uri: android.net.Uri? = when (intent.action) {
            Intent.ACTION_VIEW -> intent.data
            Intent.ACTION_SEND ->
                if (Build.VERSION.SDK_INT >= 33)
                    intent.getParcelableExtra(Intent.EXTRA_STREAM, android.net.Uri::class.java)
                else @Suppress("DEPRECATION") intent.getParcelableExtra(Intent.EXTRA_STREAM)
            else -> null
        }
        if (uri == null) return null
        return try {
            contentResolver.openInputStream(uri)?.use { input ->
                val bytes = input.readBytes()
                // Config files are small; anything big is not ours.
                if (bytes.size > 200_000) "" else String(bytes, Charsets.UTF_8)
            }
        } catch (_: Throwable) { "" }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        val text = readOpenedFile(intent) ?: return
        val ch = filesChannel
        if (ch != null) ch.invokeMethod("opened", text) else pendingFile = text
    }

    /** Saves a file in the phone's Downloads folder. Returns its name. */
    private fun saveToDownloads(name: String, bytes: ByteArray): String {
        if (Build.VERSION.SDK_INT >= 29) {
            val values = android.content.ContentValues().apply {
                put(android.provider.MediaStore.Downloads.DISPLAY_NAME, name)
                put(android.provider.MediaStore.Downloads.MIME_TYPE, "application/octet-stream")
                put(android.provider.MediaStore.Downloads.IS_PENDING, 1)
            }
            val uri = contentResolver.insert(
                android.provider.MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                ?: throw IllegalStateException("insert failed")
            contentResolver.openOutputStream(uri)?.use { it.write(bytes) }
            values.clear()
            values.put(android.provider.MediaStore.Downloads.IS_PENDING, 0)
            contentResolver.update(uri, values, null, null)
            return "Download/$name"
        }
        val dir = getExternalFilesDir(android.os.Environment.DIRECTORY_DOWNLOADS) ?: filesDir
        java.io.File(dir, name).writeBytes(bytes)
        return java.io.File(dir, name).path
    }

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
        if (savedInstanceState == null) {
            readOpenedFile(intent)?.let { pendingFile = it }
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
        // Config files: Dart asks for the file the app was opened with, and
        // gets later ones through "opened". Also saves files to Downloads.
        filesChannel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mrk/files").also {
            it.setMethodCallHandler { call, result ->
                when (call.method) {
                    "takePending" -> {
                        result.success(pendingFile)
                        pendingFile = null
                    }
                    "saveDownload" -> {
                        try {
                            val name = call.argument<String>("name") ?: "config.mkr"
                            val bytes = call.argument<ByteArray>("bytes") ?: ByteArray(0)
                            result.success(saveToDownloads(name, bytes))
                        } catch (e: Throwable) {
                            result.error("save_failed", e.message, null)
                        }
                    }
                    else -> result.notImplemented()
                }
            }
        }
        // In-app updates: install a downloaded APK.
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "mrk/update")
            .setMethodCallHandler { call, result ->
                when (call.method) {
                    "install" -> {
                        val path = call.argument<String>("path") ?: ""
                        try {
                            if (Build.VERSION.SDK_INT >= 26 &&
                                !packageManager.canRequestPackageInstalls()) {
                                // First time: the user allows "Install unknown apps".
                                startActivity(Intent(
                                    android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                                    android.net.Uri.parse("package:$packageName")))
                                result.success("need_permission")
                            } else {
                                val uri = androidx.core.content.FileProvider.getUriForFile(
                                    this, "$packageName.updates", java.io.File(path))
                                startActivity(Intent(Intent.ACTION_VIEW).apply {
                                    setDataAndType(uri, "application/vnd.android.package-archive")
                                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                                    addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                                })
                                result.success("started")
                            }
                        } catch (e: Throwable) {
                            result.error("install_failed", e.message, null)
                        }
                    }
                    else -> result.notImplemented()
                }
            }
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
