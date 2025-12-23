package {{PACKAGE_NAME}}

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import android.util.SparseIntArray

/**
 * Manages sound playback using SoundPool
 * Supports concurrent sound playback
 */
class SoundManager(private val context: Context) {

    private val soundPool: SoundPool
    private val soundMap = SparseIntArray()
    private val loadedSounds = mutableSetOf<Int>()

    init {
        val attributes = AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_GAME)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
            .build()

        soundPool = SoundPool.Builder()
            .setMaxStreams(MAX_STREAMS)
            .setAudioAttributes(attributes)
            .build()

        soundPool.setOnLoadCompleteListener { _, sampleId, status ->
            if (status == 0) {
                loadedSounds.add(sampleId)
            }
        }
    }

    /**
     * Loads a sound resource and returns its ID
     */
    fun loadSound(resourceId: Int): Int {
        val existingId = soundMap.get(resourceId)
        if (existingId != 0) {
            return existingId
        }

        val soundId = soundPool.load(context, resourceId, 1)
        soundMap.put(resourceId, soundId)
        return soundId
    }

    /**
     * Plays a sound by its resource ID
     */
    fun playSound(resourceId: Int, volume: Float = 1.0f, rate: Float = 1.0f) {
        var soundId = soundMap.get(resourceId)
        
        if (soundId == 0) {
            soundId = loadSound(resourceId)
        }

        if (loadedSounds.contains(soundId)) {
            soundPool.play(soundId, volume, volume, 1, 0, rate)
        } else {
            // Sound not loaded yet, try to play after a short delay
            android.os.Handler(android.os.Looper.getMainLooper()).postDelayed({
                if (loadedSounds.contains(soundId)) {
                    soundPool.play(soundId, volume, volume, 1, 0, rate)
                }
            }, 100)
        }
    }

    /**
     * Stops all currently playing sounds
     */
    fun stopAll() {
        soundPool.autoPause()
    }

    /**
     * Releases all sound resources
     */
    fun release() {
        soundPool.release()
        soundMap.clear()
        loadedSounds.clear()
    }

    companion object {
        private const val MAX_STREAMS = 10
    }
}
