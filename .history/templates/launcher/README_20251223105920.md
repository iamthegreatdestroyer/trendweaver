# TrendWeaver Custom Launcher

A full-featured Android launcher that showcases installed apps with doppelgänger trend integration and app pairing suggestions.

## Features

- **Full Launcher Implementation** - Complete home screen replacement
- **App Grid Display** - 4-column RecyclerView grid layout
- **Dynamic App Loading** - Filters system apps, shows user applications
- **Real-time Trend Integration** - Fetches doppelgänger app pairs from API
- **Doppelgänger Badges** - Visual indicators for paired applications
- **App Launch** - Direct package launch from grid
- **Package Monitoring** - BroadcastReceiver for app install/uninstall
- **Settings Integration** - Navigation to launcher preferences
- **Material Design** - Modern UI with consistent theming

## Compilation

```bash
./gradlew build
./gradlew installDebug
```

## Installation

1. Build: `./gradlew assembleDebug`
2. Install: `adb install -r app/build/outputs/apk/debug/app-debug.apk`
3. Long press home > Select Home App > TrendWeaver Launcher
4. Approve app permissions

## Key Components

### LauncherActivity
Main launcher implementation:
- RecyclerView with GridLayoutManager (4 columns)
- Home/Settings navigation buttons
- Foreground activity for package management
- System UI integration (HOME intent filter)

### AppGridAdapter
RecyclerView adapter for app display:
- App icon + label rendering
- Doppelgänger badge visibility
- Click-to-launch functionality
- Dynamic view binding

### AppInfo Data Class
Application metadata:
- Package name
- Display label
- Drawable icon
- Doppelgänger status

### PackageChangeReceiver
BroadcastReceiver for:
- PACKAGE_ADDED events
- PACKAGE_REMOVED events
- PACKAGE_CHANGED events
- Dynamic app list updates

### TrendWeaverApiClient
API communication:
- Trend fetching
- Doppelgänger pair detection
- App recommendation

## Doppelgänger Integration

The launcher identifies app pairs that function similarly:
```
App 1: "Gmail" ←→ App 2: "Outlook" (Email clients)
App 1: "Chrome" ←→ App 2: "Firefox" (Browsers)
App 1: "WhatsApp" ←→ App 2: "Telegram" (Messaging)
```

Visual indicators:
- Purple badge on app icon
- Configurable pairing themes
- Similarity score display

## App Filtering

Displays user-installed apps by filtering:
- System apps (unless updated)
- Hidden packages
- Launchable intent filters

## Configuration

Customize in LauncherActivity:
```kotlin
// Grid columns
GridLayoutManager(this, 4)

// App filtering logic
filter {
    (it.flags and ApplicationInfo.FLAG_SYSTEM) == 0
}
```

## API Integration

**GET /trends/latest?category=app**
```json
[
  {
    "id": "app_trend_001",
    "title": "Gmail",
    "category": "app",
    "package_name": "com.google.android.gm",
    "isDoppelganger": false
  }
]
```

**GET /trends/doppelganger**
```json
[
  {
    "app1_package": "com.google.android.gm",
    "app2_package": "com.microsoft.office.outlook",
    "similarity_score": 0.92,
    "theme": "email_clients"
  }
]
```

## Permissions

- INTERNET - API communication
- ACCESS_NETWORK_STATE - Network status
- QUERY_ALL_PACKAGES - Package enumeration (Android 11+)

## Architecture

```
launcher/
├── build.gradle.kts
├── AndroidManifest.xml
├── app/src/main/
│   ├── kotlin/
│   │   └── com/trendweaver/launcher/
│   │       ├── launcher/LauncherActivity.kt
│   │       └── api/ApiClient.kt
│   └── res/
│       ├── layout/
│       │   ├── activity_launcher.xml
│       │   └── item_app_icon.xml
│       ├── values/strings.xml
│       └── values/styles.xml
```

## UI Layout

```
┌─────────────────────────────────┐
│  ┌─┐ ┌─┐ ┌─┐ ┌─┐              │
│  │ │ │ │ │ │ │ │  App Grid    │
│  └─┘ └─┘ └─┘ └─┘  (4x5)       │
│  ┌─┐ ┌─┐ ┌─┐ ┌─┐              │
│  │ │ │ │ │ │ │ │              │
│  └─┘ └─┘ └─┘ └─┘              │
│                                 │
├─────────────────────────────────┤
│   Home        Settings          │
└─────────────────────────────────┘
```

## Home Key Handling

```kotlin
override fun onKeyDown(keyCode: Int, event: KeyEvent?): Boolean {
    return when (keyCode) {
        KeyEvent.KEYCODE_HOME -> true  // Consume HOME key
        else -> super.onKeyDown(keyCode, event)
    }
}
```

## Testing

```bash
# Build tests
./gradlew test

# Device tests
./gradlew connectedAndroidTest

# Manual testing steps:
# 1. Install app
# 2. Press home
# 3. Select TrendWeaver Launcher
# 4. Verify app grid displays
# 5. Install/uninstall apps, verify updates
# 6. Click app, verify launch
```

## Deployment

```bash
./gradlew bundleRelease
./gradlew assembleRelease
```

## Known Limitations

- Launcher selection may require user confirmation
- App icon themes depend on system theme
- Some apps may not have launchable intents
- Doppelgänger pairs must be predefined on backend

## Performance Considerations

- Load app list on background thread (Dispatchers.Default)
- Use DiffUtil for efficient RecyclerView updates
- Cache trend data to reduce API calls
- Efficient drawable caching with Coil

## Future Enhancements

- Customizable grid size
- App search functionality
- Folder support
- Widget integration
- Custom theming

## License

MIT License - TrendWeaver Project
