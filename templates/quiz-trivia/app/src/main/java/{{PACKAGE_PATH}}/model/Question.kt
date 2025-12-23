package {{PACKAGE_NAME}}.model

/**
 * Data class representing a quiz question
 */
data class Question(
    val question: String,
    val options: List<String>,
    val correctIndex: Int,
    val explanation: String? = null
)

/**
 * Container for questions loaded from JSON
 */
data class QuestionData(
    val questions: List<Question>
)
