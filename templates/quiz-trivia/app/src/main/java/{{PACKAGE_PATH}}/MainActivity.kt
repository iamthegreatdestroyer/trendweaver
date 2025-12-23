package {{PACKAGE_NAME}}

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

/**
 * Main activity for {{APP_NAME}}
 * Shows welcome screen and start quiz button
 */
class MainActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        setupViews()
    }

    private fun setupViews() {
        val titleText = findViewById<TextView>(R.id.title_text)
        titleText.text = getString(R.string.app_name)

        val subtitleText = findViewById<TextView>(R.id.subtitle_text)
        subtitleText.text = getString(R.string.quiz_subtitle)

        val startButton = findViewById<Button>(R.id.btn_start_quiz)
        startButton.setOnClickListener {
            startQuiz()
        }

        // Load and display question count
        val questionCount = QuestionLoader.loadQuestions(this).size
        val infoText = findViewById<TextView>(R.id.info_text)
        infoText.text = getString(R.string.question_count, questionCount)
    }

    private fun startQuiz() {
        val intent = Intent(this, QuizActivity::class.java)
        startActivity(intent)
    }
}
