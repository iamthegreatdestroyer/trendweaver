package com.trendweaver.screensaver.screensaver

import android.graphics.Color
import android.os.Build
import android.service.dreams.DreamService
import android.view.View
import android.widget.FrameLayout
import android.widget.TextSwitcher
import android.widget.TextView
import android.view.animation.AnimationUtils
import androidx.core.view.WindowCompat
import com.trendweaver.screensaver.R
import com.trendweaver.screensaver.api.TrendWeaverApiClient
import com.trendweaver.screensaver.api.TrendDto
import kotlinx.coroutines.*
import timber.log.Timber

/**
 * Dream Service for Android Screensaver displaying doppelgänger trends
 */
class TrendWeaverDreamService : DreamService() {

    private lateinit var scope: CoroutineScope
    private lateinit var container: FrameLayout
    private lateinit var trendSwitcher: TextSwitcher
    private var trends = listOf<TrendDto>()
    private var currentTrendIndex = 0

    override fun onCreate() {
        super.onCreate()
        scope = CoroutineScope(Dispatchers.Main + Job())
        Timber.d("Dream Service created")
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        isFullscreen = true
        isScreenBright = true

        // Hide system UI
        WindowCompat.setDecorFitsSystemWindows(window, false)
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
                View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
                View.SYSTEM_UI_FLAG_FULLSCREEN

        setupUI()
        fetchAndDisplayTrends()

        Timber.d("Dream Service attached")
    }

    private fun setupUI() {
        container = FrameLayout(this).apply {
            setBackgroundColor(Color.parseColor("#0a0e27"))
        }
        setContentView(container)

        // Text switcher for animated trend transitions
        trendSwitcher = TextSwitcher(this).apply {
            layoutParams = FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
            )

            inAnimation = AnimationUtils.loadAnimation(this@TrendWeaverDreamService, android.R.anim.fade_in).apply {
                duration = 800
            }
            outAnimation = AnimationUtils.loadAnimation(this@TrendWeaverDreamService, android.R.anim.fade_out).apply {
                duration = 800
            }

            setFactory {
                TextView(this@TrendWeaverDreamService).apply {
                    textSize = 48f
                    setTextColor(Color.WHITE)
                    textAlignment = View.TEXT_ALIGNMENT_CENTER
                    gravity = android.view.Gravity.CENTER
                }
            }
        }

        container.addView(trendSwitcher)
    }

    private fun fetchAndDisplayTrends() {
        scope.launch {
            try {
                val apiService = TrendWeaverApiClient.create(this@TrendWeaverDreamService)
                trends = apiService.getLatestTrends(limit = 5)
                Timber.d("Fetched ${trends.size} trends for screensaver")

                if (trends.isNotEmpty()) {
                    displayTrendCycle()
                } else {
                    displayPlaceholder()
                }
            } catch (e: Exception) {
                Timber.e(e, "Failed to fetch trends")
                displayPlaceholder()
            }
        }
    }

    private suspend fun displayTrendCycle() {
        while (isAttachedToWindow && scope.isActive) {
            val trend = trends[currentTrendIndex % trends.size]
            displayTrend(trend)

            delay(8000) // Display each trend for 8 seconds

            currentTrendIndex++
        }
    }

    private fun displayTrend(trend: TrendDto) {
        val displayText = """
            |${trend.title}
            |
            |Momentum: ${trend.momentum}
            |Score: ${trend.score}%
        """.trimMargin()

        trendSwitcher.setText(displayText)

        // Change text color based on trend score
        val color = when {
            trend.score >= 80 -> Color.parseColor("#00ff00")
            trend.score >= 60 -> Color.parseColor("#00ffff")
            trend.score >= 40 -> Color.parseColor("#ffff00")
            else -> Color.parseColor("#ff0000")
        }

        (trendSwitcher.currentView as? TextView)?.setTextColor(color)
    }

    private fun displayPlaceholder() {
        trendSwitcher.setText("""
            |Doppelgänger Trends
            |
            |Detecting trends across
            |multiple dimensions...
        """.trimMargin())
    }

    override fun onDetachedFromWindow() {
        super.onDetachedFromWindow()
        scope.cancel()
        Timber.d("Dream Service detached")
    }

    override fun onDreamingStarted() {
        super.onDreamingStarted()
        Timber.d("Dreaming started")
    }

    override fun onDreamingStopped() {
        super.onDreamingStopped()
        scope.cancel()
        Timber.d("Dreaming stopped")
    }
}
