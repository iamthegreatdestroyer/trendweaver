package {{PACKAGE_NAME}}

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent

/**
 * Broadcast receiver for system boot events
 */
class BootReceiver : BroadcastReceiver() {

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED) {
            // Start lock screen service on device boot
            val serviceIntent = Intent(context, LockScreenService::class.java)
            context.startService(serviceIntent)
        }
    }
}
