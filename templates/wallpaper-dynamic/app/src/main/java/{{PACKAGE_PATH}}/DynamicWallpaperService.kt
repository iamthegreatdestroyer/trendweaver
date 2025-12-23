package {{PACKAGE_NAME}}

import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.service.wallpaper.WallpaperService
import android.view.MotionEvent
import kotlin.math.sin
import kotlin.math.cos
import kotlin.math.PI

/**
 * Dynamic wallpaper service with animated visual effects
 * Renders animation frames continuously with smooth performance
 */
class DynamicWallpaperService : WallpaperService() {

    override fun onCreateEngine(): Engine {
        return DynamicWallpaperEngine()
    }

    private inner class DynamicWallpaperEngine : Engine() {

        private var animationThread: AnimationThread? = null

        override fun onCreate(surfaceHolder: SurfaceHolder) {
            super.onCreate(surfaceHolder)
            setTouchEventsEnabled(true)
        }

        override fun onVisibilityChanged(visible: Boolean) {
            super.onVisibilityChanged(visible)
            if (visible) {
                if (animationThread == null || !animationThread!!.isAlive) {
                    animationThread = AnimationThread(surfaceHolder).apply {
                        start()
                    }
                }
            } else {
                animationThread?.stopAnimation()
                animationThread = null
            }
        }

        override fun onTouchEvent(event: MotionEvent) {
            super.onTouchEvent(event)
            animationThread?.handleTouchEvent(event)
        }

        override fun onDestroy() {
            super.onDestroy()
            animationThread?.stopAnimation()
            animationThread = null
        }
    }

    private inner class AnimationThread(private val surfaceHolder: SurfaceHolder) : Thread() {

        private var shouldRun = true
        private var touchX = 0f
        private var touchY = 0f
        private var animationTime = 0L
        private val paint = Paint().apply {
            isAntiAlias = true
        }

        init {
            isDaemon = true
        }

        fun stopAnimation() {
            shouldRun = false
        }

        fun handleTouchEvent(event: MotionEvent) {
            touchX = event.x
            touchY = event.y
        }

        override fun run() {
            val startTime = System.currentTimeMillis()

            while (shouldRun) {
                try {
                    val canvas = surfaceHolder.lockCanvas()
                    if (canvas != null) {
                        animationTime = System.currentTimeMillis() - startTime
                        drawFrame(canvas)
                        surfaceHolder.unlockCanvasAndPost(canvas)
                    }
                    Thread.sleep(16) // ~60 FPS
                } catch (e: Exception) {
                    // Handle drawing errors gracefully
                    e.printStackTrace()
                }
            }
        }

        private fun drawFrame(canvas: Canvas) {
            // Clear with background color
            canvas.drawColor(getColor(R.color.primary))

            val centerX = canvas.width / 2f
            val centerY = canvas.height / 2f
            val time = animationTime / 1000f // Convert to seconds

            // Draw animated waves
            paint.color = getColor(R.color.accent)
            paint.alpha = 200

            for (i in 0..3) {
                val radius = 100 + (i * 80) + (sin(time * 2 + i) * 30).toInt()
                val waveAlpha = (255 * (1 - i / 4f)).toInt()
                paint.alpha = waveAlpha
                canvas.drawCircle(centerX, centerY, radius.toFloat(), paint)
            }

            // Draw rotating particles
            paint.color = getColor(R.color.secondary_accent)
            paint.alpha = 150

            for (i in 0..5) {
                val angle = (time + i * (2 * PI / 6)).toFloat()
                val radius = 150f
                val x = centerX + cos(angle.toDouble()).toFloat() * radius
                val y = centerY + sin(angle.toDouble()).toFloat() * radius
                canvas.drawCircle(x, y, 12f, paint)
            }

            // Draw touch feedback if touched
            if (touchX > 0 && touchY > 0) {
                paint.color = getColor(R.color.accent)
                paint.alpha = 100
                canvas.drawCircle(touchX, touchY, 40f, paint)
            }
        }

        private fun getColor(colorRes: Int): Int {
            return resources.getColor(colorRes, null)
        }
    }
}
