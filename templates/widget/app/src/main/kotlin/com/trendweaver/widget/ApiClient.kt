package com.trendweaver.widget

import com.google.gson.Gson
import com.google.gson.annotations.SerializedName
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.GET
import retrofit2.http.Query
import java.util.concurrent.TimeUnit

/**
 * API client for TrendWeaver backend communication
 */
object TrendWeaverApiClient {
    private const val BASE_URL = "https://api.trendweaver.app/"
    private var retrofit: Retrofit? = null

    fun create(context: android.content.Context): TrendWeaverApiService {
        if (retrofit == null) {
            val okHttpClient = OkHttpClient.Builder()
                .connectTimeout(30, TimeUnit.SECONDS)
                .readTimeout(30, TimeUnit.SECONDS)
                .writeTimeout(30, TimeUnit.SECONDS)
                .retryOnConnectionFailure(true)
                .build()

            retrofit = Retrofit.Builder()
                .baseUrl(BASE_URL)
                .client(okHttpClient)
                .addConverterFactory(GsonConverterFactory.create())
                .build()
        }

        return retrofit!!.create(TrendWeaverApiService::class.java)
    }
}

/**
 * Retrofit API service interface
 */
interface TrendWeaverApiService {
    @GET("trends/latest")
    suspend fun getLatestTrends(
        @Query("limit") limit: Int = 10,
        @Query("category") category: String? = null
    ): List<TrendDto>

    @GET("trends/doppelganger")
    suspend fun getDoppelgangerTrends(
        @Query("limit") limit: Int = 5
    ): List<TrendDto>
}

/**
 * Data transfer object for trends
 */
data class TrendDto(
    @SerializedName("id")
    val id: String,
    @SerializedName("title")
    val title: String,
    @SerializedName("description")
    val description: String,
    @SerializedName("score")
    val score: Int,
    @SerializedName("timestamp")
    val timestamp: Long,
    @SerializedName("category")
    val category: String,
    @SerializedName("image_url")
    val imageUrl: String? = null,
    @SerializedName("is_doppelganger")
    val isDoppelganger: Boolean = false,
    @SerializedName("momentum")
    val momentum: Float = 0f
)
