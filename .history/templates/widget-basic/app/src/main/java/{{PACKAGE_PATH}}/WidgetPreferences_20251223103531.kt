package {{PACKAGE_NAME}}

import android.content.Context

/**
 * Handles widget preferences storage and retrieval
 */
object WidgetPreferences {
    
    private const val PREFS_NAME = "{{PACKAGE_NAME}}.WidgetPrefs"
    private const val KEY_TITLE_PREFIX = "widget_title_"
    private const val KEY_SUBTITLE_PREFIX = "widget_subtitle_"
    
    data class WidgetData(
        val title: String,
        val subtitle: String
    )
    
    fun savePreferences(context: Context, appWidgetId: Int, data: WidgetData) {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        prefs.edit().apply {
            putString(KEY_TITLE_PREFIX + appWidgetId, data.title)
            putString(KEY_SUBTITLE_PREFIX + appWidgetId, data.subtitle)
            apply()
        }
    }
    
    fun loadPreferences(context: Context, appWidgetId: Int): WidgetData {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val title = prefs.getString(KEY_TITLE_PREFIX + appWidgetId, null)
            ?: context.getString(R.string.default_widget_title)
        val subtitle = prefs.getString(KEY_SUBTITLE_PREFIX + appWidgetId, null)
            ?: context.getString(R.string.default_widget_subtitle)
        return WidgetData(title, subtitle)
    }
    
    fun deletePreferences(context: Context, appWidgetId: Int) {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        prefs.edit().apply {
            remove(KEY_TITLE_PREFIX + appWidgetId)
            remove(KEY_SUBTITLE_PREFIX + appWidgetId)
            apply()
        }
    }
}
