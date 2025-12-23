package {{PACKAGE_NAME}}

import android.app.WallpaperManager
import android.content.ComponentName
import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.ImageView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

/**
 * Main activity for {{APP_NAME}}
 * Displays live wallpaper preview with animation effects and set functionality
 */
class MainActivity : AppCompatActivity() {

    private lateinit var previewImage: ImageView
    private lateinit var setWallpaperButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        initViews()
        setupClickListeners()
    }

    private fun initViews() {
        previewImage = findViewById(R.id.preview_image)
        setWallpaperButton = findViewById(R.id.btn_set_wallpaper)
    }

    private fun setupClickListeners() {
        setWallpaperButton.setOnClickListener {
            setLiveWallpaper()
        }
    }

    private fun setLiveWallpaper() {
        try {
            val intent = Intent(WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER)
            intent.putExtra(
                WallpaperManager.EXTRA_LIVE_WALLPAPER_COMPONENT,
                ComponentName(this, DynamicWallpaperService::class.java)
            )
            startActivity(intent)
            Toast.makeText(
                this,
                getString(R.string.wallpaper_set_success),
                Toast.LENGTH_SHORT
            ).show()
        } catch (e: Exception) {
            // Fallback for older devices
            try {
                val intent = Intent(WallpaperManager.ACTION_LIVE_WALLPAPER_CHOOSER)
                startActivity(intent)
            } catch (e2: Exception) {
                Toast.makeText(
                    this,
                    getString(R.string.wallpaper_error),
                    Toast.LENGTH_LONG
                ).show()
            }
        }
    }
}
