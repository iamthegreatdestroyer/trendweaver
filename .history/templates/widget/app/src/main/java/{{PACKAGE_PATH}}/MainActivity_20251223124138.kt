package {{PACKAGE_NAME}}

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import androidx.appcompat.app.AppCompatActivity

/**
 * Main activity for {{APP_NAME}}
 * Provides widget information and configuration controls
 */
class MainActivity : AppCompatActivity() {

    private lateinit var configureButton: Button
    private lateinit var previewButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        initViews()
        setupClickListeners()
    }

    private fun initViews() {
        configureButton = findViewById(R.id.btn_configure)
        previewButton = findViewById(R.id.btn_preview)
    }

    private fun setupClickListeners() {
        configureButton.setOnClickListener {
            startActivity(Intent(this, WidgetConfigureActivity::class.java))
        }

        previewButton.setOnClickListener {
            // Show widget preview
        }
    }
}
