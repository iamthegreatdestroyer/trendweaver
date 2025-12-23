package com.trendweaver.notification.notification

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.Build
import android.os.IBinder
import android.widget.RemoteViews
import androidx.core.app.NotificationCompat
import androidx.work.*
import com.trendweaver.notification.MainActivity
import com.trendweaver.notification.R
import com.trendweaver.notification.api.TrendWeaverApiClient
import com.trendweaver.notification.api.TrendDto
import kotlinx.coroutines.*
import timber.log.Timber
import java.util.concurrent.TimeUnit

const val NOTIFICATION_ID = 1
const val CHANNEL_ID = "trend_notifications"
const val CHANNEL_NAME = "TrendWeaver Notifications"
const val ACTION_TREND_UPDATE = "com.trendweaver.notification.TREND_UPDATE"

/**
 * Service for pushing trend notifications with doppelgänger preview
 */
class TrendNotificationService : Service() {

    private val scope = CoroutineScope(Dispatchers.Main + Job())

    override fun onCreate() {
        super.onCreate()
        createNotificationChannel()
        Timber.d("TrendNotificationService created")
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        Timber.d("TrendNotificationService started")

        scope.launch {
            try {
                val apiService = TrendWeaverApiClient.create(this@TrendNotificationService)
                val trends = apiService.getLatestTrends(limit = 3)

                if (trends.isNotEmpty()) {
                    trends.forEachIndexed { index, trend ->
                        showTrendNotification(trend, index + 1)
                        delay(500) // Stagger notifications
                    }
                }
            } catch (e: Exception) {
                Timber.e(e, "Failed to fetch trends for notification")
            }
        }

        return START_STICKY
    }

    private fun showTrendNotification(trend: TrendDto, notificationId: Int) {
        val notificationManager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

        // Create intent for notification tap
        val intent = Intent(this, MainActivity::class.java).apply {
            putExtra("trend_id", trend.id)
        }
        val pendingIntent = PendingIntent.getActivity(
            this,
            notificationId,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        // Create action button to explore doppelgänger
        val exploreIntent = Intent(ACTION_TREND_UPDATE).apply {
            putExtra("trend_id", trend.id)
            putExtra("action", "explore_doppelganger")
        }
        val explorePendingIntent = PendingIntent.getBroadcast(
            this,
            notificationId + 100,
            exploreIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        // Custom notification layout
        val customLayout = RemoteViews(packageName, R.layout.notification_custom_layout).apply {
            setTextViewText(R.id.notification_title, trend.title)
            setTextViewText(R.id.notification_score, "Score: ${trend.score}%")
            setTextViewText(R.id.notification_category, trend.category)
            setTextViewText(R.id.notification_doppelganger, "Is Doppelgänger: ${trend.isDoppelganger}")

            // Set color based on score
            val color = when {
                trend.score >= 80 -> getColor(android.R.color.holo_green_dark)
                trend.score >= 60 -> getColor(android.R.color.holo_blue_dark)
                trend.score >= 40 -> getColor(android.R.color.holo_orange_dark)
                else -> getColor(android.R.color.holo_red_dark)
            }
            setTextColor(R.id.notification_score, color)
        }

        val notification = NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentTitle(trend.title)
            .setContentText("Trend detected: ${trend.category}")
            .setContentIntent(pendingIntent)
            .setCustomContentView(customLayout)
            .setCustomBigContentView(customLayout)
            .addAction(
                android.R.drawable.ic_menu_search,
                "Explore",
                explorePendingIntent
            )
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setAutoCancel(true)
            .build()

        notificationManager.notify(notificationId, notification)
        Timber.d("Notification shown for trend: ${trend.title}")
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                CHANNEL_NAME,
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = "Notifications for emerging doppelgänger trends"
                enableLights(true)
                enableVibration(true)
            }

            val notificationManager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            notificationManager.createNotificationChannel(channel)
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        super.onDestroy()
        scope.cancel()
        Timber.d("TrendNotificationService destroyed")
    }
}

/**
 * Foreground service for continuous trend monitoring
 */
class TrendWeaverForegroundService : Service() {

    private val scope = CoroutineScope(Dispatchers.Main + Job())

    override fun onCreate() {
        super.onCreate()
        createNotificationChannel()
        Timber.d("TrendWeaverForegroundService created")
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        startForeground(NOTIFICATION_ID, createForegroundNotification())
        schedulePeriodicalUpdates()
        Timber.d("TrendWeaverForegroundService started")

        return START_STICKY
    }

    private fun createForegroundNotification(): Notification {
        createNotificationChannel()

        val intent = Intent(this, MainActivity::class.java)
        val pendingIntent = PendingIntent.getActivity(
            this,
            0,
            intent,
            PendingIntent.FLAG_IMMUTABLE
        )

        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("TrendWeaver Monitoring")
            .setContentText("Monitoring doppelgänger trends...")
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentIntent(pendingIntent)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .build()
    }

    private fun schedulePeriodicalUpdates() {
        val updateWork = PeriodicWorkRequestBuilder<NotificationUpdateWorker>(
            30, TimeUnit.MINUTES
        ).build()

        WorkManager.getInstance(this).enqueueUniquePeriodicWork(
            "trend_notifications",
            ExistingPeriodicWorkPolicy.KEEP,
            updateWork
        )
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                CHANNEL_NAME,
                NotificationManager.IMPORTANCE_LOW
            )
            val notificationManager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            notificationManager.createNotificationChannel(channel)
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        super.onDestroy()
        scope.cancel()
    }
}

/**
 * Broadcast receiver for notification actions
 */
class NotificationUpdateReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        Timber.d("NotificationUpdateReceiver - action: ${intent.action}")

        when (intent.action) {
            ACTION_TREND_UPDATE -> {
                val trendId = intent.getStringExtra("trend_id")
                val action = intent.getStringExtra("action")
                Timber.d("Trend update: $trendId, action: $action")

                // Handle action
                when (action) {
                    "explore_doppelganger" -> {
                        val exploreIntent = Intent(context, MainActivity::class.java).apply {
                            putExtra("trend_id", trendId)
                            putExtra("show_doppelganger", true)
                            flags = Intent.FLAG_ACTIVITY_NEW_TASK
                        }
                        context.startActivity(exploreIntent)
                    }
                }
            }
        }
    }
}

/**
 * Worker for periodic notification updates
 */
class NotificationUpdateWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        return try {
            val context = applicationContext
            val apiService = TrendWeaverApiClient.create(context)
            val trends = apiService.getLatestTrends(limit = 1)

            if (trends.isNotEmpty()) {
                val intent = Intent(context, TrendNotificationService::class.java)
                context.startService(intent)
            }

            Timber.d("Notification periodic update completed")
            Result.success()
        } catch (e: Exception) {
            Timber.e(e, "Notification periodic update failed")
            Result.retry()
        }
    }
}
