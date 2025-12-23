package com.trendweaver.widget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.Context
import android.content.Intent
import android.os.Build
import android.widget.RemoteViews
import androidx.work.*
import com.google.gson.Gson
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import timber.log.Timber
import java.util.concurrent.TimeUnit

/**
 * TrendWeaverWidgetProvider - Main widget provider with doppelgänger trend integration
 */
class TrendWeaverWidgetProvider : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        Timber.d("Widget update called for ${appWidgetIds.size} widgets")

        for (appWidgetId in appWidgetIds) {
            updateAppWidget(context, appWidgetManager, appWidgetId)
        }

        // Schedule periodic updates
        scheduleWidgetUpdates(context)
    }

    override fun onReceive(context: Context, intent: Intent) {
        super.onReceive(context, intent)

        when (intent.action) {
            ACTION_UPDATE_WIDGET -> {
                val appWidgetId = intent.getIntExtra(
                    AppWidgetManager.EXTRA_APPWIDGET_ID,
                    AppWidgetManager.INVALID_APPWIDGET_ID
                )
                if (appWidgetId != AppWidgetManager.INVALID_APPWIDGET_ID) {
                    val appWidgetManager = AppWidgetManager.getInstance(context)
                    updateAppWidget(context, appWidgetManager, appWidgetId)
                }
            }
        }
    }

    override fun onEnabled(context: Context) {
        super.onEnabled(context)
        Timber.d("First widget enabled")
        scheduleWidgetUpdates(context)
    }

    override fun onDisabled(context: Context) {
        super.onDisabled(context)
        Timber.d("Last widget disabled")
        cancelWidgetUpdates(context)
    }

    companion object {
        const val ACTION_UPDATE_WIDGET = "com.trendweaver.widget.UPDATE_WIDGET"

        private fun updateAppWidget(
            context: Context,
            appWidgetManager: AppWidgetManager,
            appWidgetId: Int
        ) {
            val scope = CoroutineScope(Dispatchers.Main)
            scope.launch {
                try {
                    val trendData = TrendWidgetRepository.fetchLatestTrends(context)
                    val views = RemoteViews(context.packageName, R.layout.widget_layout)

                    // Update widget UI with trend data
                    if (trendData.isNotEmpty()) {
                        val trend = trendData.first()
                        views.setTextViewText(R.id.trend_title, trend.title)
                        views.setTextViewText(R.id.trend_score, "Score: ${trend.score}%")
                        views.setTextViewText(R.id.trend_description, trend.description)

                        // Set color based on trend score
                        val color = when {
                            trend.score >= 80 -> context.getColor(android.R.color.holo_green_dark)
                            trend.score >= 60 -> context.getColor(android.R.color.holo_blue_dark)
                            trend.score >= 40 -> context.getColor(android.R.color.holo_orange_dark)
                            else -> context.getColor(android.R.color.holo_red_dark)
                        }
                        views.setTextColor(R.id.trend_score, color)
                    } else {
                        views.setTextViewText(R.id.trend_title, "Loading trends...")
                        views.setTextViewText(R.id.trend_score, "")
                        views.setTextViewText(R.id.trend_description, "Fetching latest data...")
                    }

                    // Set click handler to refresh
                    val refreshIntent = Intent(context, TrendWeaverWidgetProvider::class.java).apply {
                        action = ACTION_UPDATE_WIDGET
                        putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, appWidgetId)
                    }
                    val pendingIntent = PendingIntent.getBroadcast(
                        context,
                        appWidgetId,
                        refreshIntent,
                        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
                    )
                    views.setOnClickPendingIntent(R.id.refresh_button, pendingIntent)

                    appWidgetManager.updateAppWidget(appWidgetId, views)
                    Timber.d("Widget $appWidgetId updated successfully")
                } catch (e: Exception) {
                    Timber.e(e, "Error updating widget")
                }
            }
        }

        private fun scheduleWidgetUpdates(context: Context) {
            val updateWork = PeriodicWorkRequestBuilder<WidgetUpdateWorker>(
                15, TimeUnit.MINUTES
            ).build()

            WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                "widget_updates",
                ExistingPeriodicWorkPolicy.KEEP,
                updateWork
            )

            Timber.d("Widget updates scheduled")
        }

        private fun cancelWidgetUpdates(context: Context) {
            WorkManager.getInstance(context).cancelUniqueWork("widget_updates")
        }
    }
}

/**
 * Worker for periodic widget updates
 */
class WidgetUpdateWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        return try {
            val appWidgetManager = AppWidgetManager.getInstance(applicationContext)
            val componentName = android.content.ComponentName(
                applicationContext,
                TrendWeaverWidgetProvider::class.java
            )
            val appWidgetIds = appWidgetManager.getAppWidgetIds(componentName)

            for (id in appWidgetIds) {
                val intent = Intent(applicationContext, TrendWeaverWidgetProvider::class.java).apply {
                    action = TrendWeaverWidgetProvider.ACTION_UPDATE_WIDGET
                    putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id)
                }

                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    applicationContext.startForegroundService(intent)
                } else {
                    applicationContext.startService(intent)
                }
            }

            Timber.d("Widget periodic update completed")
            Result.success()
        } catch (e: Exception) {
            Timber.e(e, "Widget periodic update failed")
            Result.retry()
        }
    }
}

/**
 * Data class for trend widget data
 */
data class TrendWidgetData(
    val id: String,
    val title: String,
    val description: String,
    val score: Int,
    val timestamp: Long,
    val category: String,
    val imageUrl: String? = null
)

/**
 * Repository for fetching trend data
 */
object TrendWidgetRepository {
    suspend fun fetchLatestTrends(context: Context): List<TrendWidgetData> {
        return try {
            val trendService = TrendWeaverApiClient.create(context)
            val response = trendService.getLatestTrends(limit = 5)
            response.map { dto ->
                TrendWidgetData(
                    id = dto.id,
                    title = dto.title,
                    description = dto.description,
                    score = dto.score,
                    timestamp = dto.timestamp,
                    category = dto.category,
                    imageUrl = dto.imageUrl
                )
            }
        } catch (e: Exception) {
            Timber.e(e, "Failed to fetch trends")
            emptyList()
        }
    }
}
