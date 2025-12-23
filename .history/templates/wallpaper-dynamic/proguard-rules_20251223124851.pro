# Preserve class names and line numbers for debugging
-keepattributes SourceFile,LineNumberTable
-keep class * {
    public protected *;
}

# Wallpaper service
-keep class * extends android.service.wallpaper.WallpaperService
-keep class * extends android.service.wallpaper.WallpaperService$Engine

# Lifecycle components
-keep class androidx.lifecycle.** { *; }
-keepclasseswithmembernames class * {
    native <methods>;
}

# Keep all activity/service subclasses
-keep class * extends android.app.Activity
-keep class * extends android.app.Service
-keep class * extends android.content.BroadcastReceiver
