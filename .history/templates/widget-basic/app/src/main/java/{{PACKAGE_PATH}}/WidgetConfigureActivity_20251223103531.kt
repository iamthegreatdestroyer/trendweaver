package {{PACKAGE_NAME}}

import android.app.Activity
import android.appwidget.AppWidgetManager
import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import androidx.appcompat.app.AppCompatActivity

/**
 * Configuration activity for the widget
 * Allows users to customize widget content before adding
 */
class WidgetConfigureActivity : AppCompatActivity() {

    private var appWidgetId = AppWidgetManager.INVALID_APPWIDGET_ID
    private lateinit var titleInput: EditText
    private lateinit var subtitleInput: EditText
    private lateinit var saveButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        // Set result to CANCELED in case user backs out
        setResult(Activity.RESULT_CANCELED)
        
        setContentView(R.layout.activity_widget_configure)
        
        // Get the widget ID from intent
        appWidgetId = intent.getIntExtra(
            AppWidgetManager.EXTRA_APPWIDGET_ID,
            AppWidgetManager.INVALID_APPWIDGET_ID
        )
        
        // If no valid widget ID, finish
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            finish()
            return
        }
        
        initViews()
        loadExistingPreferences()
    }

    private fun initViews() {
        titleInput = findViewById(R.id.input_title)
        subtitleInput = findViewById(R.id.input_subtitle)
        saveButton = findViewById(R.id.btn_save)
        
        saveButton.setOnClickListener {
            saveWidgetConfiguration()
        }
    }

    private fun loadExistingPreferences() {
        val prefs = WidgetPreferences.loadPreferences(this, appWidgetId)
        titleInput.setText(prefs.title)
        subtitleInput.setText(prefs.subtitle)
    }

    private fun saveWidgetConfiguration() {
        val title = titleInput.text.toString().ifBlank { 
            getString(R.string.default_widget_title) 
        }
        val subtitle = subtitleInput.text.toString().ifBlank { 
            getString(R.string.default_widget_subtitle) 
        }
        
        // Save preferences
        val prefs = WidgetPreferences.WidgetData(title, subtitle)
        WidgetPreferences.savePreferences(this, appWidgetId, prefs)
        
        // Update widget
        val appWidgetManager = AppWidgetManager.getInstance(this)
        BasicWidgetProvider.updateWidget(this, appWidgetManager, appWidgetId)
        
        // Return success
        val resultIntent = Intent().apply {
            putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, appWidgetId)
        }
        setResult(Activity.RESULT_OK, resultIntent)
        finish()
    }
}
