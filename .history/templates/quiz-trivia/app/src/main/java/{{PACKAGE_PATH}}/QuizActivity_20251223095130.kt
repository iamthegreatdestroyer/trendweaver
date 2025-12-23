package {{PACKAGE_NAME}}

import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.View
import android.widget.Button
import android.widget.ProgressBar
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import {{PACKAGE_NAME}}.model.Question

/**
 * Quiz activity for {{APP_NAME}}
 * Displays questions and handles answer selection
 */
class QuizActivity : AppCompatActivity() {

    private lateinit var questions: List<Question>
    private var currentQuestionIndex = 0
    private var score = 0
    private var answered = false

    private lateinit var questionText: TextView
    private lateinit var questionCounter: TextView
    private lateinit var progressBar: ProgressBar
    private lateinit var optionButtons: List<Button>
    private lateinit var nextButton: Button

    private val handler = Handler(Looper.getMainLooper())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_quiz)

        initViews()
        loadQuestions()
        displayQuestion()
    }

    private fun initViews() {
        questionText = findViewById(R.id.question_text)
        questionCounter = findViewById(R.id.question_counter)
        progressBar = findViewById(R.id.progress_bar)
        nextButton = findViewById(R.id.btn_next)

        optionButtons = listOf(
            findViewById(R.id.btn_option_a),
            findViewById(R.id.btn_option_b),
            findViewById(R.id.btn_option_c),
            findViewById(R.id.btn_option_d)
        )

        optionButtons.forEachIndexed { index, button ->
            button.setOnClickListener { onAnswerSelected(index) }
        }

        nextButton.setOnClickListener { nextQuestion() }
        nextButton.visibility = View.GONE
    }

    private fun loadQuestions() {
        questions = QuestionLoader.loadQuestions(this).shuffled()
    }

    private fun displayQuestion() {
        if (currentQuestionIndex >= questions.size) {
            showResults()
            return
        }

        answered = false
        nextButton.visibility = View.GONE

        val question = questions[currentQuestionIndex]
        
        questionText.text = question.question
        questionCounter.text = getString(
            R.string.question_number,
            currentQuestionIndex + 1,
            questions.size
        )
        
        progressBar.max = questions.size
        progressBar.progress = currentQuestionIndex + 1

        // Reset button states
        optionButtons.forEachIndexed { index, button ->
            button.isEnabled = true
            button.setBackgroundColor(ContextCompat.getColor(this, R.color.option_default))
            button.setTextColor(ContextCompat.getColor(this, R.color.text_primary))
            button.text = question.options.getOrElse(index) { "" }
        }
    }

    private fun onAnswerSelected(selectedIndex: Int) {
        if (answered) return
        answered = true

        val question = questions[currentQuestionIndex]
        val isCorrect = selectedIndex == question.correctIndex

        if (isCorrect) {
            score++
        }

        // Highlight answers
        optionButtons.forEachIndexed { index, button ->
            button.isEnabled = false
            when {
                index == question.correctIndex -> {
                    button.setBackgroundColor(ContextCompat.getColor(this, R.color.correct))
                    button.setTextColor(ContextCompat.getColor(this, android.R.color.white))
                }
                index == selectedIndex && !isCorrect -> {
                    button.setBackgroundColor(ContextCompat.getColor(this, R.color.wrong))
                    button.setTextColor(ContextCompat.getColor(this, android.R.color.white))
                }
            }
        }

        // Show next button after a short delay
        handler.postDelayed({
            nextButton.visibility = View.VISIBLE
        }, 500)
    }

    private fun nextQuestion() {
        currentQuestionIndex++
        displayQuestion()
    }

    private fun showResults() {
        val intent = Intent(this, ResultActivity::class.java).apply {
            putExtra(ResultActivity.EXTRA_SCORE, score)
            putExtra(ResultActivity.EXTRA_TOTAL, questions.size)
        }
        startActivity(intent)
        finish()
    }
}
