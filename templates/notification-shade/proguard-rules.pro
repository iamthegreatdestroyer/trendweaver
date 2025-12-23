# Minify rules for notification app
-keepclasseswithmembernames class * {
    native <methods>;
}

-keep public class * extends android.app.Service
-keep public class * extends android.content.BroadcastReceiver
-keep public class * extends android.app.Activity

# Retrofit and Gson
-keepattributes Signature
-keepattributes *Annotation*
-keep class retrofit2.** { *; }
-keep interface retrofit2.** { *; }
-keep class com.google.gson.** { *; }

# OkHttp
-dontwarn okhttp3.**
-dontwarn okio.**

# WorkManager
-keep public class * extends androidx.work.Worker
-keep public class * extends androidx.work.CoroutineWorker

# Timber
-assumenosideeffects class timber.log.Timber {
    public static *** d(...);
}
