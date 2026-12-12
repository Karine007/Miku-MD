package com.mrk.vpn

import android.app.Application
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Process
import java.io.PrintWriter
import java.io.StringWriter
import kotlin.system.exitProcess

/**
 * Catches any crash (including ones inside libraries that start before the
 * app's screen, like ad SDK providers) and shows its details in CrashActivity
 * so the user can copy them, instead of a bare "keeps stopping" message.
 */
class MrKApplication : Application() {
    override fun attachBaseContext(base: Context) {
        super.attachBaseContext(base)
        if (isCrashProcess()) return
        val previous = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, error ->
            try {
                val sw = StringWriter()
                error.printStackTrace(PrintWriter(sw))
                val info = "Mr. K VPN ${appVersion(base)}\n" +
                    "Phone: ${Build.MANUFACTURER} ${Build.MODEL}, Android ${Build.VERSION.RELEASE} (SDK ${Build.VERSION.SDK_INT})\n" +
                    "Thread: ${thread.name}\n\n$sw"
                try {
                    java.io.File(base.filesDir, "last_crash.txt").writeText(info)
                } catch (_: Throwable) {}
                val intent = Intent(base, CrashActivity::class.java)
                    .putExtra("report", info.take(60000))
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
                base.startActivity(intent)
                Process.killProcess(Process.myPid())
                exitProcess(10)
            } catch (_: Throwable) {
                previous?.uncaughtException(thread, error)
            }
        }
    }

    private fun isCrashProcess(): Boolean =
        if (Build.VERSION.SDK_INT >= 28) getProcessName().endsWith(":crash") else false

    private fun appVersion(c: Context): String = try {
        c.packageManager.getPackageInfo(c.packageName, 0).versionName ?: ""
    } catch (_: Throwable) { "" }
}
