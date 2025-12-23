package {{PACKAGE_NAME}}

import android.content.Context
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import {{PACKAGE_NAME}}.model.Question
import {{PACKAGE_NAME}}.model.QuestionData
import java.io.InputStreamReader

/**
 * Loads quiz questions from JSON file
 */
object QuestionLoader {

    private var cachedQuestions: List<Question>? = null

    fun loadQuestions(context: Context): List<Question> {
        cachedQuestions?.let { return it }

        val questions = try {
            val inputStream = context.resources.openRawResource(R.raw.questions)
            val reader = InputStreamReader(inputStream)
            val gson = Gson()
            
            val type = object : TypeToken<QuestionData>() {}.type
            val data: QuestionData = gson.fromJson(reader, type)
            
            reader.close()
            data.questions
        } catch (e: Exception) {
            e.printStackTrace()
            emptyList()
        }

        cachedQuestions = questions
        return questions
    }

    fun clearCache() {
        cachedQuestions = null
    }
}
