# Preserve class names and line numbers for debugging
-keepattributes SourceFile,LineNumberTable
-keep class * {
    public protected *;
}

# Lock screen activity
-keep class * extends android.app.Activity

# Broadcast receivers
-keep class * extends android.content.BroadcastReceiver

# Services
-keep class * extends android.app.Service

# Lifecycle components
-keep class androidx.lifecycle.** { *; }
-keepclasseswithmembernames class * {
    native <methods>;
}
