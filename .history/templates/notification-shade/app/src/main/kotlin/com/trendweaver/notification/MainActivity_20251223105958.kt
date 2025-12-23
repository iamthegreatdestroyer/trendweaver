package com.trendweaver.notification

import androidx.appcompat.app.AppCompatActivity
import android.os.Bundle
import timber.log.Timber

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        if (!::Timber.isInitialized) {
            Timber.plant(Timber.DebugTree())
        }

        setTitle(R.string.app_name)

        // Start notification service
        val intent = android.content.Intent(this, com.trendweaver.notification.notification.TrendWeaverForegroundService::class.java)
        startService(intent)

        Timber.d("MainActivity created - notification service started")
    }
}
