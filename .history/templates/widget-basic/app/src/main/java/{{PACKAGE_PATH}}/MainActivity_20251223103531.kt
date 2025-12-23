package {{PACKAGE_NAME}}

import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

/**
 * Main activity for {{APP_NAME}}
 * Provides information about the widget and how to add it
 */
class MainActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        setupViews()
    }

    private fun setupViews() {
        val titleText = findViewById<TextView>(R.id.title_text)
        titleText.text = getString(R.string.app_name)

        val instructionsText = findViewById<TextView>(R.id.instructions_text)
        instructionsText.text = getString(R.string.widget_instructions)
    }
}
