package {{PACKAGE_NAME}}

import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.Context
import android.content.Intent
import android.widget.RemoteViews
import androidx.core.content.ContextCompat

/**
 * Widget provider for {{APP_NAME}}
 * Handles widget lifecycle and updates
 */
class TrendWeaverWidgetProvider : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        for (appWidgetId in appWidgetIds) {
            updateAppWidget(context, appWidgetManager, appWidgetId)
        }
    }

    override fun onEnabled(context: Context) {
        super.onEnabled(context)
        // Widget enabled for the first time
        startWidgetUpdateService(context)
    }

    override fun onDisabled(context: Context) {
        super.onDisabled(context)
        // Stop updates when all widgets are removed
        context.stopService(Intent(context, WidgetUpdateService::class.java))
    }

    override fun onDeleted(context: Context, appWidgetIds: IntArray) {
        super.onDeleted(context, appWidgetIds)
        // Clean up widget data
    }

    companion object {
        internal fun updateAppWidget(
            context: Context,
            appWidgetManager: AppWidgetManager,
            appWidgetId: Int
        ) {
            val title = "{{APP_NAME}}"
            val message = "Widget loaded successfully"
            val currentTime = android.text.format.DateFormat.format(
                "hh:mm:ss",
                System.currentTimeMillis()
            ).toString()

            val views = RemoteViews(context.packageName, R.layout.widget_layout).apply {
                setTextViewText(R.id.widget_title, title)
                setTextViewText(R.id.widget_message, message)
                setTextViewText(R.id.widget_time, currentTime)
            }

            // Set click listener
            val intent = Intent(context, MainActivity::class.java)
            val pendingIntent = android.app.PendingIntent.getActivity(
                context,
                0,
                intent,
                android.app.PendingIntent.FLAG_UPDATE_CURRENT or android.app.PendingIntent.FLAG_IMMUTABLE
            )
            views.setOnClickPendingIntent(R.id.widget_container, pendingIntent)

            appWidgetManager.updateAppWidget(appWidgetId, views)
        }

        private fun startWidgetUpdateService(context: Context) {
            val serviceIntent = Intent(context, WidgetUpdateService::class.java)
            ContextCompat.startForegroundService(context, serviceIntent)
        }
    }
}
