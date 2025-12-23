package {{PACKAGE_NAME}}

import android.graphics.Color
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.view.animation.AnimationUtils
import android.widget.TextView
import androidx.cardview.widget.CardView
import androidx.recyclerview.widget.RecyclerView
import {{PACKAGE_NAME}}.model.SoundItem

/**
 * Adapter for displaying sound buttons in a grid
 */
class SoundButtonAdapter(
    private val sounds: List<SoundItem>,
    private val onSoundClick: (SoundItem) -> Unit
) : RecyclerView.Adapter<SoundButtonAdapter.SoundViewHolder>() {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): SoundViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_sound_button, parent, false)
        return SoundViewHolder(view)
    }

    override fun onBindViewHolder(holder: SoundViewHolder, position: Int) {
        holder.bind(sounds[position])
    }

    override fun getItemCount(): Int = sounds.size

    inner class SoundViewHolder(itemView: View) : RecyclerView.ViewHolder(itemView) {
        private val card: CardView = itemView.findViewById(R.id.sound_card)
        private val nameText: TextView = itemView.findViewById(R.id.sound_name)

        fun bind(soundItem: SoundItem) {
            nameText.text = soundItem.name
            
            // Set button color
            try {
                card.setCardBackgroundColor(Color.parseColor(soundItem.color))
            } catch (e: Exception) {
                card.setCardBackgroundColor(
                    itemView.context.getColor(R.color.primary)
                )
            }

            card.setOnClickListener {
                // Animate button press
                val animation = AnimationUtils.loadAnimation(
                    itemView.context, 
                    R.anim.button_press
                )
                card.startAnimation(animation)
                
                onSoundClick(soundItem)
            }
        }
    }
}
