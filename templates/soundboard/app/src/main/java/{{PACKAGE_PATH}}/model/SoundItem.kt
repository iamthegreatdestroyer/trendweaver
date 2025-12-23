package {{PACKAGE_NAME}}.model

/**
 * Data class representing a sound button
 */
data class SoundItem(
    val id: Int,
    val name: String,
    val soundResId: Int,
    val color: String,
    val icon: String?
)

/**
 * Raw sound data from JSON
 */
data class SoundEntry(
    val id: Int,
    val name: String,
    val soundFile: String,
    val color: String,
    val icon: String? = null
)

/**
 * Container for sounds loaded from JSON
 */
data class SoundData(
    val sounds: List<SoundEntry>
)
