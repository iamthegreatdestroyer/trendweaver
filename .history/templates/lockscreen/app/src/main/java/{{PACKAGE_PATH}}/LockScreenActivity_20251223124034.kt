package {{PACKAGE_NAME}}

import android.os.Bundle
import android.view.MotionEvent
import android.widget.TextClock
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

/**
 * Lock screen replacement activity
 * Displays time, date, and notifications on lock screen
 */
class LockScreenActivity : AppCompatActivity() {

    private lateinit var timeDisplay: TextClock
    private lateinit var dateDisplay: TextView
    private lateinit var notificationDisplay: TextView

    private var initialY = 0f

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_lock_screen)

        // Fullscreen and lock screen specific settings
        window.setFlags(
            android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN or
                    android.view.WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED or
                    android.view.WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD,
            android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN or
                    android.view.WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED or
                    android.view.WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD
        )

        initViews()
    }

    private fun initViews() {
        timeDisplay = findViewById(R.id.time_display)
        dateDisplay = findViewById(R.id.date_display)
        notificationDisplay = findViewById(R.id.notification_display)

        // Update date display
        val sdf = java.text.SimpleDateFormat("EEEE, MMMM d", java.util.Locale.getDefault())
        dateDisplay.text = sdf.format(java.util.Date())
    }

    override fun onTouchEvent(event: MotionEvent?): Boolean {
        if (event != null) {
            when (event.action) {
                MotionEvent.ACTION_DOWN -> {
                    initialY = event.y
                }
                MotionEvent.ACTION_UP -> {
                    val deltaY = event.y - initialY
                    if (deltaY > 100) {
                        // Swipe down to unlock
                        finish()
                    }
                }
            }
        }
        return true
    }

    override fun onBackPressed() {
        // Prevent back button from dismissing lock screen
    }
}
