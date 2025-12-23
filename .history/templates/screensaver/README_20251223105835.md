# TrendWeaver Screensaver (Dream Service)

An elegant Android Screensaver using the Dream Service API to display doppelgänger trends.

## Features

- **Dream Service Implementation** - Android 4.2+ screensaver framework
- **Text Animation** - Smooth fade-in/out transitions between trends
- **Real-time Trend Display** - Fetches live doppelgänger data from API
- **Full-screen Immersive** - Hides system UI for clean presentation
- **Color-coded Trends** - Visual momentum indicators
- **Settings Activity** - Customization options
- **Responsive Timing** - 8-second display per trend

## Compilation

```bash
./gradlew build
./gradlew installDebug
```

## Installation

1. Build: `./gradlew assembleDebug`
2. Install: `adb install -r app/build/outputs/apk/debug/app-debug.apk`
3. System Settings > Display > Screen Saver
4. Select "Doppelgänger Screensaver"
5. Wait for lock screen or dock press to activate

## Key Components

### TrendWeaverDreamService
Main Dream Service implementation:
- Lifecycle-aware coroutines
- Full-screen rendering
- System UI hiding
- Window management

### TextSwitcher Integration
Animated transition between trends:
- Fade-in animation: 800ms
- Display duration: 8 seconds
- Fade-out animation: 800ms

### TrendWeaverApiClient
API communication for trend data

## Display Format

Each trend displays:
```
Trend Name
(blank line)
Momentum: 2.5
Score: 85%
```

Colors based on trend score:
- Green: 80%+ (Outstanding)
- Cyan: 60-79% (Strong)
- Yellow: 40-59% (Emerging)
- Red: <40% (Weak)

## Configuration

Customize display timing in service:
```kotlin
// Each trend displays for 8 seconds
delay(8000)

// Font size
textSize = 48f
```

## Lifecycle Management

- `onCreate()` - Initialize CoroutineScope
- `onAttachedToWindow()` - Setup UI, hide system chrome
- `onDreamingStarted()` - Begin trend cycle
- `onDreamingStopped()` - Cleanup resources
- `onDetachedFromWindow()` - Cancel coroutines

## API Integration

**GET /trends/latest**
```json
{
  "title": "Trend Name",
  "momentum": 2.5,
  "score": 85,
  "category": "tech"
}
```

## Architecture

```
screensaver/
├── build.gradle.kts
├── AndroidManifest.xml
├── app/src/main/
│   ├── kotlin/
│   │   └── com/trendweaver/screensaver/
│   │       ├── screensaver/TrendWeaverDreamService.kt
│   │       └── api/ApiClient.kt
│   └── res/
│       ├── xml/dream_metadata.xml
│       ├── values/strings.xml
│       └── values/styles.xml
```

## Permissions

- INTERNET - API access
- ACCESS_NETWORK_STATE - Network status

## Testing

```bash
# Test on emulator
./gradlew connectedAndroidTest

# Manual testing
# 1. Install app
# 2. Settings > Display > Screen Saver > Doppelgänger
# 3. Settings > Display > Sleep > 1 minute
# 4. Wait for screen sleep
```

## Deployment

```bash
./gradlew bundleRelease
./gradlew assembleRelease
```

## Technical Notes

- Dream Services require API 17+ (TARGET_SDKVERSION 34)
- Full-screen flags: LAYOUT_FULLSCREEN | HIDE_NAVIGATION
- TextSwitcher handles animation lifecycle automatically
- CoroutineScope bound to Activity lifecycle for safety

## License

MIT License - TrendWeaver Project
