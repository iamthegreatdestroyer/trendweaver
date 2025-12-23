package {{PACKAGE_NAME}}

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.ImageView
import androidx.appcompat.app.AppCompatActivity

/**
 * Main activity for {{APP_NAME}}
 * Provides information and controls for lock screen customization
 */
class MainActivity : AppCompatActivity() {

    private lateinit var enableButton: Button
    private lateinit var settingsButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        initViews()
        setupClickListeners()
    }

    private fun initViews() {
        enableButton = findViewById(R.id.btn_enable)
        settingsButton = findViewById(R.id.btn_settings)
    }

    private fun setupClickListeners() {
        enableButton.setOnClickListener {
            startActivity(Intent(this, LockScreenActivity::class.java))
        }

        settingsButton.setOnClickListener {
            startActivity(Intent(this, SettingsActivity::class.java))
        }
    }
}
