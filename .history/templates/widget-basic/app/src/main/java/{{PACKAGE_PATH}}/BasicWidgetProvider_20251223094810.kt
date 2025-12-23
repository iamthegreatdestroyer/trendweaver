package {{PACKAGE_NAME}}

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.Context
import android.content.Intent
import android.widget.RemoteViews

/**
 * Basic Widget Provider for {{APP_NAME}}
 * Handles widget lifecycle and updates
 */
class BasicWidgetProvider : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        // Update each widget instance
        for (appWidgetId in appWidgetIds) {
            updateWidget(context, appWidgetManager, appWidgetId)
        }
    }

    override fun onDeleted(context: Context, appWidgetIds: IntArray) {
        // Clean up preferences for deleted widgets
        for (appWidgetId in appWidgetIds) {
            WidgetPreferences.deletePreferences(context, appWidgetId)
        }
    }

    override fun onEnabled(context: Context) {
        // First widget instance added
    }

    override fun onDisabled(context: Context) {
        // Last widget instance removed
    }

    companion object {
        
        fun updateWidget(
            context: Context,
            appWidgetManager: AppWidgetManager,
            appWidgetId: Int
        ) {
            // Get saved preferences
            val prefs = WidgetPreferences.loadPreferences(context, appWidgetId)
            
            // Create remote views
            val views = RemoteViews(context.packageName, R.layout.widget_layout)
            
            // Set widget content
            views.setTextViewText(R.id.widget_title, prefs.title)
            views.setTextViewText(R.id.widget_subtitle, prefs.subtitle)
            
            // Set click action to open configure activity
            val intent = Intent(context, WidgetConfigureActivity::class.java).apply {
                putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, appWidgetId)
            }
            val pendingIntent = PendingIntent.getActivity(
                context,
                appWidgetId,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            views.setOnClickPendingIntent(R.id.widget_container, pendingIntent)
            
            // Update the widget
            appWidgetManager.updateAppWidget(appWidgetId, views)
        }
    }
}
