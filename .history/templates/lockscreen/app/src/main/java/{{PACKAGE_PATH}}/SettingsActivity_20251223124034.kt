package {{PACKAGE_NAME}}

import android.os.Bundle
import android.widget.Switch
import android.widget.SeekBar
import androidx.appcompat.app.AppCompatActivity

/**
 * Settings activity for lock screen configuration
 */
class SettingsActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_settings)

        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        supportActionBar?.title = getString(R.string.settings)

        initSettings()
    }

    private fun initSettings() {
        // Show clock setting
        val showClockSwitch = findViewById<Switch>(R.id.show_clock_switch)
        showClockSwitch?.setOnCheckedChangeListener { _, isChecked ->
            // Save clock visibility preference
        }

        // Lock delay setting
        val delaySeekBar = findViewById<SeekBar>(R.id.lock_delay_seekbar)
        delaySeekBar?.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
                // Save lock delay preference
            }

            override fun onStartTrackingTouch(seekBar: SeekBar?) {}
            override fun onStopTrackingTouch(seekBar: SeekBar?) {}
        })
    }

    override fun onSupportNavigateUp(): Boolean {
        onBackPressed()
        return true
    }
}
