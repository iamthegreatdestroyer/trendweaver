# TrendWeaver Widget Template

A production-grade Android app widget template showcasing real-time doppelgänger trend detection and display.

## Features

- **Real-time Trend Updates** - Connects to TrendWeaver API for live trend data
- **Data Binding** - Uses Android data binding for efficient UI updates
- **Responsive Layout** - Supports all widget sizes (4x4, custom sizing)
- **Color Coding** - Visual trend severity indicators via color gradients
- **Periodic Updates** - WorkManager-based background updates every 15 minutes
- **Click to Refresh** - Manual refresh capability via widget button
- **Error Handling** - Graceful degradation with loading states

## Compilation

```bash
./gradlew build
./gradlew installDebug
```

## Key Components

### TrendWeaverWidgetProvider
Main AppWidgetProvider with:
- Widget lifecycle management
- Remote UI updates via RemoteViews
- Background update scheduling

### WidgetUpdateWorker
CoroutineWorker for periodic background updates using WorkManager

### TrendWidgetRepository
Data layer handling API communication and caching

### TrendWeaverApiClient
Retrofit-based API client for backend communication

## Configuration

Set API base URL in `TrendWeaverApiClient.kt`:
```kotlin
private const val BASE_URL = "https://api.trendweaver.app/"
```

## Doppelgänger Concept Integration

This widget displays identified doppelgänger trends - trends that emerge simultaneously across multiple independent data sources, indicating a significant cultural or digital moment.

The color gradient helps users quickly identify trend momentum:
- **Green (80+%)** - High momentum doppelgänger
- **Cyan (60-79%)** - Strong trend
- **Yellow (40-59%)** - Emerging trend
- **Red (<40%)** - Weak signal

## Architecture

```
widget/
├── build.gradle.kts              # Build config
├── AndroidManifest.xml           # Widget manifest & permissions
├── app/src/main/
│   ├── kotlin/
│   │   └── com/trendweaver/widget/
│   │       ├── TrendWeaverWidgetProvider.kt   # Main provider
│   │       ├── WidgetServices.kt               # Services
│   │       └── ApiClient.kt                    # API integration
│   └── res/
│       ├── layout/widget_layout.xml            # Widget UI
│       ├── xml/widget_provider_info.xml        # Widget metadata
│       ├── values/strings.xml                  # Resources
│       └── values/styles.xml                   # Styles
```

## Testing

```bash
# Run unit tests
./gradlew test

# Run instrumented tests
./gradlew connectedAndroidTest
```

## Dependencies

- Jetpack: androidx.core, androidx.appcompat, androidx.work
- Networking: Retrofit 2, OkHttp 3, Gson
- Coroutines: kotlinx-coroutines-android
- Logging: Timber
- UI: Material Design 3

## Deployment

1. Configure signing config in build.gradle.kts
2. Run: `./gradlew bundleRelease` for Play Store
3. Or: `./gradlew assembleRelease` for APK distribution

## API Contracts

**GET /trends/latest**
```json
[
  {
    "id": "trend_001",
    "title": "Doppelgänger Trend Name",
    "description": "Trend details",
    "score": 85,
    "timestamp": 1703337600000,
    "category": "technology",
    "image_url": "https://...",
    "is_doppelganger": true,
    "momentum": 2.5
  }
]
```

**POST /trends/track** - Optional event tracking

## License

MIT License - TrendWeaver Project
