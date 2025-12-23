# TrendWeaver Live Wallpaper

An animated live wallpaper displaying real-time doppelgänger trends with interactive graphics.

## Features

- **Custom Canvas Rendering** - Hardware-accelerated 2D graphics rendering
- **Animated Trend Orbs** - Visual representation of trends in motion
- **Real-time Updates** - Connects to TrendWeaver API for live data
- **Touch Interaction** - Refresh trends with wallpaper tap
- **Color-coded Visualization** - Trend score visualization through color
- **Low Power Consumption** - Optimized frame rate (~60 FPS)
- **Settings Activity** - Customizable wallpaper behavior

## Compilation

```bash
./gradlew build
./gradlew installDebug
```

## Installation

1. Build: `./gradlew assembleDebug`
2. Install: `adb install -r app/build/outputs/apk/debug/app-debug.apk`
3. System Settings > Display > Wallpaper > Live Wallpapers
4. Select "Doppelgänger Trends Live"

## Key Components

### TrendWeaverWallpaperService
Main WallpaperService implementation:
- Engine lifecycle management
- Surface drawing with custom thread
- Touch event handling
- Lifecycle-aware coroutines

### DrawThread
Custom drawing thread for rendering:
- Frame-based animation loop
- Trend orb positioning
- Dynamic color mapping
- Information overlay

### TrendWeaverApiClient
Retrofit-based API communication

## Visual Design

The wallpaper displays animated orbs representing trends:
- Each trend is positioned in a circular orbit
- Orbital rotation creates continuous animation
- Colors indicate trend momentum:
  - Green: 80%+ (Hot trends)
  - Cyan: 60-79% (Strong trends)
  - Yellow: 40-59% (Emerging trends)
  - Red: <40% (Weak signals)

## Configuration

Customize in `TrendWeaverWallpaperService`:
```kotlin
// Animation speed (radians per second)
val time = animationTime / 1000f

// Orbit radius
val radius = width / 4

// Update frequency
Thread.sleep(16) // 60 FPS
```

## Performance Optimization

- Render at ~60 FPS (16ms per frame)
- Efficient Canvas drawing with paint reuse
- Reduced alpha transparency for depth effects
- Thread pooling via custom DrawThread

## API Integration

**GET /trends/latest**
Returns top trending items for visualization:
```json
{
  "score": 85,
  "title": "Trend Name",
  "category": "tech",
  "isDoppelganger": true
}
```

## Architecture

```
live-wallpaper/
├── build.gradle.kts
├── AndroidManifest.xml
├── app/src/main/
│   ├── kotlin/
│   │   └── com/trendweaver/livewallpaper/
│   │       ├── wallpaper/TrendWeaverWallpaperService.kt
│   │       └── api/ApiClient.kt
│   └── res/
│       ├── xml/wallpaper_metadata.xml
│       ├── values/strings.xml
│       └── values/styles.xml
```

## Permissions

- INTERNET - API communication
- ACCESS_NETWORK_STATE - Network status check

## Testing

```bash
./gradlew test
./gradlew connectedAndroidTest
```

## Deployment

```bash
./gradlew bundleRelease
./gradlew assembleRelease
```

## License

MIT License - TrendWeaver Project
