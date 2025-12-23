package com.trendweaver.launcher.api

import com.google.gson.annotations.SerializedName
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.GET
import retrofit2.http.Query
import java.util.concurrent.TimeUnit

object TrendWeaverApiClient {
    private const val BASE_URL = "https://api.trendweaver.app/"
    private var retrofit: Retrofit? = null

    fun create(context: android.content.Context): TrendWeaverApiService {
        if (retrofit == null) {
            val okHttpClient = OkHttpClient.Builder()
                .connectTimeout(30, TimeUnit.SECONDS)
                .readTimeout(30, TimeUnit.SECONDS)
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

interface TrendWeaverApiService {
    @GET("trends/latest")
    suspend fun getLatestTrends(
        @Query("limit") limit: Int = 10,
        @Query("category") category: String = "app"
    ): List<TrendDto>

    @GET("trends/doppelganger")
    suspend fun getDoppelgangerPairs(
        @Query("limit") limit: Int = 5
    ): List<DoppelgangerPairDto>
}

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
    @SerializedName("is_doppelganger")
    val isDoppelganger: Boolean = false,
    @SerializedName("package_name")
    val packageName: String? = null
)

data class DoppelgangerPairDto(
    @SerializedName("id")
    val id: String,
    @SerializedName("app1_package")
    val app1Package: String,
    @SerializedName("app2_package")
    val app2Package: String,
    @SerializedName("similarity_score")
    val similarityScore: Float,
    @SerializedName("theme")
    val theme: String
)
