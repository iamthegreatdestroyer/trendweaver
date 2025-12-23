package com.trendweaver.livewallpaper.api

import com.google.gson.Gson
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
        @Query("limit") limit: Int = 10
    ): List<TrendDto>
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
    @SerializedName("image_url")
    val imageUrl: String? = null,
    @SerializedName("is_doppelganger")
    val isDoppelganger: Boolean = false
)
