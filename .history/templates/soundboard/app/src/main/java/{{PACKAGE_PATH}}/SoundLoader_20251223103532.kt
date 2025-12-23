package {{PACKAGE_NAME}}

import android.content.Context
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import {{PACKAGE_NAME}}.model.SoundData
import {{PACKAGE_NAME}}.model.SoundItem
import java.io.InputStreamReader

/**
 * Loads sound definitions from JSON configuration
 */
object SoundLoader {

    private var cachedSounds: List<SoundItem>? = null

    fun loadSounds(context: Context): List<SoundItem> {
        cachedSounds?.let { return it }

        val sounds = try {
            val inputStream = context.resources.openRawResource(R.raw.sounds)
            val reader = InputStreamReader(inputStream)
            val gson = Gson()

            val type = object : TypeToken<SoundData>() {}.type
            val data: SoundData = gson.fromJson(reader, type)

            reader.close()

            // Map sound names to resource IDs
            data.sounds.map { sound ->
                val resId = context.resources.getIdentifier(
                    sound.soundFile,
                    "raw",
                    context.packageName
                )
                SoundItem(
                    id = sound.id,
                    name = sound.name,
                    soundResId = resId,
                    color = sound.color,
                    icon = sound.icon
                )
            }.filter { it.soundResId != 0 }
        } catch (e: Exception) {
            e.printStackTrace()
            getDefaultSounds(context)
        }

        cachedSounds = sounds
        return sounds
    }

    private fun getDefaultSounds(context: Context): List<SoundItem> {
        // Return default sounds if JSON loading fails
        return listOf(
            SoundItem(1, "Sound 1", R.raw.sound_1, "#FF5722", null),
            SoundItem(2, "Sound 2", R.raw.sound_2, "#E91E63", null),
            SoundItem(3, "Sound 3", R.raw.sound_3, "#9C27B0", null),
            SoundItem(4, "Sound 4", R.raw.sound_4, "#673AB7", null),
            SoundItem(5, "Sound 5", R.raw.sound_5, "#3F51B5", null),
            SoundItem(6, "Sound 6", R.raw.sound_6, "#2196F3", null)
        )
    }

    fun clearCache() {
        cachedSounds = null
    }
}
