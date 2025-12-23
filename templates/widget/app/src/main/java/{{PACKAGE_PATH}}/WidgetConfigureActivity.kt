package {{PACKAGE_NAME}}

import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import androidx.appcompat.app.AppCompatActivity

/**
 * Configuration activity for widget customization
 */
class WidgetConfigureActivity : AppCompatActivity() {

    private lateinit var titleEditText: EditText
    private lateinit var saveButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_widget_configure)

        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        supportActionBar?.title = getString(R.string.configure_widget)

        initViews()
        setupClickListeners()
    }

    private fun initViews() {
        titleEditText = findViewById(R.id.title_edittext)
        saveButton = findViewById(R.id.btn_save)
    }

    private fun setupClickListeners() {
        saveButton.setOnClickListener {
            saveConfiguration()
            finish()
        }
    }

    private fun saveConfiguration() {
        val title = titleEditText.text.toString()
        val preferences = getSharedPreferences("widget_prefs", MODE_PRIVATE)
        preferences.edit().apply {
            putString("widget_title", title)
            apply()
        }
    }

    override fun onSupportNavigateUp(): Boolean {
        onBackPressed()
        return true
    }
}
