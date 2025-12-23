# Minify rules for launcher
-keepclasseswithmembernames class * {
    native <methods>;
}

-keep public class * extends android.app.Activity
-keep public class * extends android.content.BroadcastReceiver

# Retrofit and Gson
-keepattributes Signature
-keepattributes *Annotation*
-keep class retrofit2.** { *; }
-keep interface retrofit2.** { *; }
-keep class com.google.gson.** { *; }

# OkHttp
-dontwarn okhttp3.**
-dontwarn okio.**

# Hilt
-keep class **_Hilt_*.class { *; }
-keep class dagger.hilt.** { *; }

# Coil
-keep class coil.** { *; }

# Timber
-assumenosideeffects class timber.log.Timber {
    public static *** d(...);
}
