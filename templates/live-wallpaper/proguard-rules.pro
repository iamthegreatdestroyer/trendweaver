# Minify rules for live wallpaper
-keepclasseswithmembernames class * {
    native <methods>;
}

-keep public class * extends android.service.wallpaper.WallpaperService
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

# Timber
-assumenosideeffects class timber.log.Timber {
    public static *** d(...);
}
