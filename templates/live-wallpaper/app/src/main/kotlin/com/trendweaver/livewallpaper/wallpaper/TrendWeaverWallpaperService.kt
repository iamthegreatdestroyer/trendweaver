package com.trendweaver.livewallpaper.wallpaper

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.service.wallpaper.WallpaperService
import android.view.MotionEvent
import android.view.SurfaceHolder
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.LifecycleRegistry
import com.trendweaver.livewallpaper.api.TrendWeaverApiClient
import com.trendweaver.livewallpaper.api.TrendDto
import kotlinx.coroutines.*
import timber.log.Timber
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

/**
 * Live wallpaper service displaying animated doppelgänger trends
 */
class TrendWeaverWallpaperService : WallpaperService() {

    override fun onCreateEngine(): Engine {
        return TrendWeaverEngine()
    }

    inner class TrendWeaverEngine : Engine(), LifecycleOwner {
        private val lifecycleRegistry = LifecycleRegistry(this)
        private val scope = CoroutineScope(Dispatchers.Main + Job())

        private var drawThread: DrawThread? = null
        private var trends = listOf<TrendDto>()
        private var animationTime = 0L
        private var isVisible = false

        override val lifecycle: Lifecycle get() = lifecycleRegistry

        override fun onCreate(surfaceHolder: SurfaceHolder) {
            super.onCreate(surfaceHolder)
            lifecycleRegistry.handleLifecycleEvent(Lifecycle.Event.ON_CREATE)
            lifecycleRegistry.handleLifecycleEvent(Lifecycle.Event.ON_START)

            setTouchEventsEnabled(true)
            Timber.d("Engine created")
        }

        override fun onSurfaceCreated(holder: SurfaceHolder) {
            super.onSurfaceCreated(holder)
            drawThread = DrawThread(holder)
            drawThread?.start()
            fetchTrends()
            Timber.d("Surface created")
        }

        override fun onSurfaceDestroyed(holder: SurfaceHolder) {
            super.onSurfaceDestroyed(holder)
            drawThread?.quit()
            drawThread = null
            Timber.d("Surface destroyed")
        }

        override fun onVisibilityChanged(visible: Boolean) {
            super.onVisibilityChanged(visible)
            isVisible = visible
            drawThread?.isRunning = visible
            Timber.d("Visibility changed: $visible")
        }

        override fun onTouchEvent(event: MotionEvent) {
            super.onTouchEvent(event)
            when (event.action) {
                MotionEvent.ACTION_DOWN -> {
                    fetchTrends()
                    Timber.d("Touch event - refreshing trends")
                }
            }
        }

        override fun onDestroy() {
            super.onDestroy()
            scope.cancel()
            drawThread?.quit()
            lifecycleRegistry.handleLifecycleEvent(Lifecycle.Event.ON_STOP)
            lifecycleRegistry.handleLifecycleEvent(Lifecycle.Event.ON_DESTROY)
            Timber.d("Engine destroyed")
        }

        private fun fetchTrends() {
            scope.launch {
                try {
                    val apiService = TrendWeaverApiClient.create(this@TrendWeaverWallpaperService)
                    trends = apiService.getLatestTrends(limit = 3)
                    Timber.d("Fetched ${trends.size} trends for wallpaper")
                } catch (e: Exception) {
                    Timber.e(e, "Failed to fetch trends")
                }
            }
        }

        private inner class DrawThread(private val holder: SurfaceHolder) : Thread() {
            var isRunning = true

            override fun run() {
                while (isRunning) {
                    var canvas: Canvas? = null
                    try {
                        canvas = holder.lockCanvas()
                        if (canvas != null) {
                            drawFrame(canvas)
                        }
                        Thread.sleep(16) // ~60 FPS
                    } catch (e: Exception) {
                        Timber.e(e, "Error in draw thread")
                    } finally {
                        if (canvas != null) {
                            holder.unlockCanvasAndPost(canvas)
                        }
                    }
                }
            }

            private fun drawFrame(canvas: Canvas) {
                // Background gradient
                val width = canvas.width.toFloat()
                val height = canvas.height.toFloat()

                canvas.drawColor(Color.parseColor("#0a0e27"))

                if (trends.isEmpty()) {
                    drawLoadingState(canvas)
                    return
                }

                // Draw animated trend orbs
                animationTime += 16
                val time = animationTime / 1000f

                trends.forEachIndexed { index, trend ->
                    drawTrendOrb(canvas, trend, index, time, width, height)
                }

                // Draw information overlay
                drawInfoOverlay(canvas, width, height)
            }

            private fun drawTrendOrb(
                canvas: Canvas,
                trend: TrendDto,
                index: Int,
                time: Float,
                width: Float,
                height: Float
            ) {
                val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.FILL
                }

                val angle = (index * 120f + time * 20f) * (Math.PI / 180f).toFloat()
                val radius = width / 4
                val cx = width / 2 + radius * cos(angle)
                val cy = height / 2 + radius * sin(angle)

                // Color based on trend score
                paint.color = getColorForScore(trend.score)

                // Draw outer glow
                paint.alpha = 50
                canvas.drawCircle(cx, cy, 60f, paint)

                paint.alpha = 100
                canvas.drawCircle(cx, cy, 40f, paint)

                // Draw solid circle
                paint.alpha = 255
                canvas.drawCircle(cx, cy, 25f, paint)

                // Draw trend title
                val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    color = Color.WHITE
                    textSize = 14f
                    textAlign = Paint.Align.CENTER
                }
                canvas.drawText(
                    trend.title.take(10),
                    cx,
                    cy + height / 6 + (index * 40f),
                    textPaint
                )
            }

            private fun drawLoadingState(canvas: Canvas) {
                val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    color = Color.WHITE
                    textSize = 32f
                    textAlign = Paint.Align.CENTER
                }
                canvas.drawText(
                    "Loading Doppelgänger Trends...",
                    canvas.width / 2f,
                    canvas.height / 2f,
                    paint
                )
            }

            private fun drawInfoOverlay(canvas: Canvas, width: Float, height: Float) {
                if (trends.isNotEmpty()) {
                    val trend = trends.first()
                    val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                        color = Color.WHITE
                        textSize = 18f
                    }

                    canvas.drawText(
                        "Trend: ${trend.title} | Score: ${trend.score}%",
                        20f,
                        height - 30f,
                        paint
                    )
                }
            }

            private fun getColorForScore(score: Int): Int {
                return when {
                    score >= 80 -> Color.parseColor("#00ff00") // Green
                    score >= 60 -> Color.parseColor("#00ffff") // Cyan
                    score >= 40 -> Color.parseColor("#ffff00") // Yellow
                    else -> Color.parseColor("#ff0000") // Red
                }
            }

            fun quit() {
                isRunning = false
                try {
                    join()
                } catch (e: InterruptedException) {
                    Timber.e(e, "Interrupted while joining draw thread")
                }
            }
        }
    }
}
