# TrendWeaver Notification Shade

A production notification system for TrendWeaver that displays doppelgänger trends in the notification shade with interactive custom layouts.

## Features

- **Custom Notification Layouts** - RemoteViews for rich trend previews
- **Foreground Service** - Continuous monitoring with persistent notification
- **Action Buttons** - Interactive "Explore Doppelgänger" functionality
- **Color Indicators** - Visual trend momentum representation
- **Staggered Notifications** - Multiple trends with timing separation
- **Broadcast Receivers** - Event-driven notification updates
- **WorkManager Integration** - Periodic background updates (30 min intervals)
- **Android 13+ Support** - POST_NOTIFICATIONS permission handling

## Compilation

```bash
./gradlew build
./gradlew installDebug
```

## Installation

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

## Key Components

### TrendNotificationService
Service for showing individual trend notifications:
- API communication
- Custom RemoteViews layout
- Action button handling
- Color-coded score visualization

### TrendWeaverForegroundService
Continuous monitoring service:
- Persistent notification
- WorkManager scheduling
- Network-aware updates
- Low priority background work

### NotificationUpdateReceiver
Broadcast receiver handling:
- Trend update broadcasts
- Action responses
- Doppelgänger exploration

### NotificationUpdateWorker
CoroutineWorker for periodic updates:
- 30-minute intervals
- Graceful retry logic
- Network error handling

## Custom Layout Design

RemoteViews layout displays:
- Trend title (bold headline)
- Trend score with dynamic color
- Category information
- Doppelgänger indicator

```xml
<RemoteViews>
  <TextView id="notification_title" />
  <TextView id="notification_score" />
  <TextView id="notification_category" />
  <TextView id="notification_doppelganger" />
</RemoteViews>
```

## Notification Channels

**Channel: trend_notifications**
- Importance: HIGH
- Sound: Enabled
- Vibration: Enabled
- Description: Doppelgänger trend alerts

## API Integration

**GET /trends/latest**
```json
{
  "id": "trend_001",
  "title": "Trend Name",
  "score": 85,
  "category": "technology",
  "isDoppelganger": true,
  "momentum": 2.5
}
```

**POST /trends/track** (Optional)
Track user interactions with notifications.

## Configuration

Customize in code:
```kotlin
// Notification display count
val trends = apiService.getLatestTrends(limit = 3)

// Stagger delay between notifications
delay(500)

// WorkManager update frequency
val updateWork = PeriodicWorkRequestBuilder<NotificationUpdateWorker>(
    30, TimeUnit.MINUTES
)
```

## Permissions

- INTERNET
- ACCESS_NETWORK_STATE
- POST_NOTIFICATIONS (Android 13+)

## Architecture

```
notification-shade/
├── build.gradle.kts
├── AndroidManifest.xml
├── app/src/main/
│   ├── kotlin/
│   │   └── com/trendweaver/notification/
│   │       ├── notification/TrendNotificationService.kt
│   │       └── api/ApiClient.kt
│   └── res/
│       ├── layout/notification_custom_layout.xml
│       ├── values/strings.xml
│       └── values/styles.xml
```

## Color Coding

Trend score visualization:
```kotlin
when {
    score >= 80 -> Color.holo_green_dark   // Outstanding
    score >= 60 -> Color.holo_blue_dark    // Strong
    score >= 40 -> Color.holo_orange_dark  // Emerging
    else -> Color.holo_red_dark            // Weak
}
```

## Testing

```bash
# Unit tests
./gradlew test

# Device tests
./gradlew connectedAndroidTest

# Manual testing
adb logcat | grep TrendNotification
```

## Deployment

```bash
./gradlew bundleRelease
./gradlew assembleRelease
```

## Technical Considerations

- **RemoteViews Constraints** - Limited to basic view types (TextView, ImageView, etc.)
- **Notification Limits** - Android OS may limit notification frequency
- **Battery** - Foreground service with low priority to minimize battery impact
- **Permissions** - Android 13+ requires POST_NOTIFICATIONS at runtime

## Doppelgänger Integration

Notifications highlight when trends are identified as doppelgängers:
- Marked with special badge/indicator
- "Explore Doppelgänger" action available
- Momentum score prominently displayed

## License

MIT License - TrendWeaver Project
