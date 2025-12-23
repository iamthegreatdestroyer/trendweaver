package {{PACKAGE_NAME}}

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

/**
 * Result activity for {{APP_NAME}}
 * Shows quiz results and allows replay
 */
class ResultActivity : AppCompatActivity() {

    companion object {
        const val EXTRA_SCORE = "extra_score"
        const val EXTRA_TOTAL = "extra_total"
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_result)

        val score = intent.getIntExtra(EXTRA_SCORE, 0)
        val total = intent.getIntExtra(EXTRA_TOTAL, 0)

        setupViews(score, total)
    }

    private fun setupViews(score: Int, total: Int) {
        val scoreText = findViewById<TextView>(R.id.score_text)
        scoreText.text = getString(R.string.score_result, score, total)

        val percentageText = findViewById<TextView>(R.id.percentage_text)
        val percentage = if (total > 0) (score * 100) / total else 0
        percentageText.text = getString(R.string.score_percentage, percentage)

        val messageText = findViewById<TextView>(R.id.message_text)
        messageText.text = when {
            percentage >= 90 -> getString(R.string.result_excellent)
            percentage >= 70 -> getString(R.string.result_good)
            percentage >= 50 -> getString(R.string.result_okay)
            else -> getString(R.string.result_try_again)
        }

        val retryButton = findViewById<Button>(R.id.btn_retry)
        retryButton.setOnClickListener {
            startActivity(Intent(this, QuizActivity::class.java))
            finish()
        }

        val homeButton = findViewById<Button>(R.id.btn_home)
        homeButton.setOnClickListener {
            startActivity(Intent(this, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_NEW_TASK
            })
            finish()
        }
    }
}
