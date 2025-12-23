package {{PACKAGE_NAME}}

import android.os.Bundle
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.GridLayoutManager
import androidx.recyclerview.widget.RecyclerView

/**
 * Main activity for {{APP_NAME}}
 * Displays a grid of sound buttons
 */
class MainActivity : AppCompatActivity() {

    private lateinit var soundManager: SoundManager
    private lateinit var adapter: SoundButtonAdapter
    private lateinit var recyclerView: RecyclerView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        soundManager = SoundManager(this)
        
        setupViews()
        loadSounds()
    }

    private fun setupViews() {
        val titleText = findViewById<TextView>(R.id.title_text)
        titleText.text = getString(R.string.board_title)

        recyclerView = findViewById(R.id.sounds_recycler)
        recyclerView.layoutManager = GridLayoutManager(this, {{GRID_COLUMNS}})
    }

    private fun loadSounds() {
        val sounds = SoundLoader.loadSounds(this)
        
        adapter = SoundButtonAdapter(sounds) { soundItem ->
            soundManager.playSound(soundItem.soundResId)
        }
        
        recyclerView.adapter = adapter
    }

    override fun onDestroy() {
        super.onDestroy()
        soundManager.release()
    }
}
