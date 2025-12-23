package com.trendweaver.widget

import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import timber.log.Timber

/**
 * Service for updating widgets with background work
 */
class WidgetUpdateService : android.app.Service() {

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        Timber.d("WidgetUpdateService started")

        val appWidgetId = intent?.getIntExtra(
            android.appwidget.AppWidgetManager.EXTRA_APPWIDGET_ID,
            android.appwidget.AppWidgetManager.INVALID_APPWIDGET_ID
        ) ?: android.appwidget.AppWidgetManager.INVALID_APPWIDGET_ID

        if (appWidgetId != android.appwidget.AppWidgetManager.INVALID_APPWIDGET_ID) {
            val appWidgetManager = android.appwidget.AppWidgetManager.getInstance(this)
            TrendWeaverWidgetProvider.updateAppWidget(this, appWidgetManager, appWidgetId)
        }

        stopSelf(startId)
        return START_NOT_STICKY
    }

    override fun onBind(intent: Intent?) = null
}

/**
 * Broadcast receiver for widget updates
 */
class WidgetUpdateReceiver : android.content.BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        Timber.d("WidgetUpdateReceiver - action: ${intent.action}")

        if (intent.action == TrendWeaverWidgetProvider.ACTION_UPDATE_WIDGET) {
            val serviceIntent = Intent(context, WidgetUpdateService::class.java).apply {
                putExtra(
                    android.appwidget.AppWidgetManager.EXTRA_APPWIDGET_ID,
                    intent.getIntExtra(
                        android.appwidget.AppWidgetManager.EXTRA_APPWIDGET_ID,
                        android.appwidget.AppWidgetManager.INVALID_APPWIDGET_ID
                    )
                )
            }

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                context.startForegroundService(serviceIntent)
            } else {
                context.startService(serviceIntent)
            }
        }
    }
}
