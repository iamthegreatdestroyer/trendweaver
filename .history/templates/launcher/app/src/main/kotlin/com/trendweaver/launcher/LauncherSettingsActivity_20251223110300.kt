package com.trendweaver.launcher

import androidx.appcompat.app.AppCompatActivity
import android.os.Bundle
import android.widget.TextView
import timber.log.Timber

class LauncherSettingsActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        if (!::Timber.isInitialized) {
            Timber.plant(Timber.DebugTree())
        }

        // Simple settings layout
        val layout = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            layoutParams = android.view.ViewGroup.LayoutParams(
                android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                android.view.ViewGroup.LayoutParams.MATCH_PARENT
            )
        }

        val title = TextView(this).apply {
            text = getString(R.string.settings_title)
            textSize = 20f
            setPadding(16, 16, 16, 16)
        }

        val description = TextView(this).apply {
            text = "Customize your TrendWeaver launcher settings"
            textSize = 14f
            setPadding(16, 8, 16, 8)
        }

        layout.addView(title)
        layout.addView(description)
        setContentView(layout)

        setTitle(R.string.settings_title)
        Timber.d("LauncherSettingsActivity created")
    }
}
