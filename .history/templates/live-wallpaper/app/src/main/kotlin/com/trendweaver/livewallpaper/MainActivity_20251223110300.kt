package com.trendweaver.livewallpaper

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
        Timber.d("MainActivity created")
    }
}
