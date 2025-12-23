# TrendWeaver API Endpoint Documentation

Complete reference for all HTTP API endpoints and IPC channels.

## Table of Contents

1. [API Overview](#api-overview)
2. [REST Endpoints](#rest-endpoints)
3. [IPC Channels](#ipc-channels)
4. [Authentication](#authentication)
5. [Error Handling](#error-handling)
6. [Rate Limiting](#rate-limiting)
7. [WebSocket Events](#websocket-events)

---

## API Overview

TrendWeaver exposes three layers of APIs:

1. **Electron IPC** — Renderer ↔ Main process communication
2. **JSON-RPC** — Main process ↔ Python engine
3. **HTTP REST** (Future) — External integrations

### Current Implementation

The primary API is **Electron IPC** using typed channels with JSON serialization.

---

## REST Endpoints

Future REST API for external integrations (v2.0+).

### Base URL

```
Development:  http://localhost:5173/api
Production:   https://api.trendweaver.example.com/v1
```

### Trends Endpoints

#### GET /trends

Fetch latest trends from all sources.

```http
GET /api/trends?limit=50&offset=0&sortBy=discoveredAt
```

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `limit` | integer | No | 20 | Results per page (max 100) |
| `offset` | integer | No | 0 | Pagination offset |
| `sortBy` | enum | No | `discoveredAt` | Sort field (`searchVolume`, `growthRate`, `discoveredAt`) |
| `order` | enum | No | `DESC` | Sort order (`ASC`, `DESC`) |
| `source` | string | No | — | Filter by source (`google`, `reddit`, `mastodon`, `news`) |
| `sentiment` | enum | No | — | Filter by sentiment (`positive`, `neutral`, `negative`) |

**Response (200 OK):**

```json
{
  "data": [
    {
      "id": "trend-uuid",
      "keyword": "AI-powered app development",
      "searchVolume": 85,
      "growthRate": 42.5,
      "source": "google",
      "sentiment": "positive",
      "mentionCount": 1543,
      "trendingCategories": ["technology", "software", "ai"],
      "discoveredAt": "2024-12-23T10:30:00Z",
      "lastUpdatedAt": "2024-12-23T14:15:00Z"
    }
  ],
  "pagination": {
    "total": 2543,
    "limit": 50,
    "offset": 0,
    "hasMore": true
  },
  "timestamp": "2024-12-23T14:20:00Z"
}
```

---

#### POST /trends/scan

Manually trigger trend scanning.

```http
POST /api/trends/scan
Content-Type: application/json

{
  "sources": ["google", "reddit", "news"],
  "forceRefresh": false
}
```

**Response (202 Accepted):**

```json
{
  "scanId": "scan-uuid",
  "status": "queued",
  "sources": ["google", "reddit", "news"],
  "estimatedDuration": 300,
  "message": "Trend scan queued successfully"
}
```

---

#### GET /trends/{id}

Get detailed analysis of specific trend.

```http
GET /api/trends/trend-uuid
```

**Response (200 OK):**

```json
{
  "id": "trend-uuid",
  "keyword": "AI-powered app development",
  "analysis": {
    "keywordVariations": [
      "AI app builder",
      "AI app generation",
      "generative app factory"
    ],
    "relatedKeywords": [
      "no-code platform",
      "app development",
      "machine learning"
    ],
    "seasonality": {
      "pattern": "evergreen",
      "peakMonths": [11, 12]
    },
    "demographic": {
      "ageGroups": ["25-34", "35-44"],
      "regions": ["US", "UK", "CA", "AU"],
      "interests": ["technology", "startups", "software"]
    },
    "prediction": {
      "nextMonthVolume": 95,
      "nextQuarterVolume": 280,
      "sustainability": 0.82
    }
  },
  "sources": [
    {
      "source": "google",
      "searchVolume": 85,
      "trend": "↗ rising"
    },
    {
      "source": "reddit",
      "mentionCount": 1543,
      "trend": "↗ rising"
    }
  ]
}
```

---

### Intersection Endpoints

#### GET /intersections

Fetch detected trend intersections.

```http
GET /api/intersections?minScore=0.65&recommendedAction=BUILD
```

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `minScore` | float | No | 0.0 | Minimum composite score (0.0-1.0) |
| `recommendedAction` | enum | No | — | Filter by action (`BUILD`, `MONITOR`, `SKIP`) |
| `competitionLevel` | enum | No | — | Filter competition (`low`, `medium`, `high`) |
| `sortBy` | enum | No | `compositeScore` | Sort field |

**Response (200 OK):**

```json
{
  "data": [
    {
      "id": "intersection-uuid",
      "trendIds": ["trend-uuid-1", "trend-uuid-2"],
      "trendNames": ["AI app development", "no-code platforms"],
      "convergenceScore": 0.78,
      "categories": ["Productivity", "Developer Tools"],
      "scores": {
        "demand": 0.82,
        "feasibility": 0.75,
        "uniqueness": 0.72,
        "composite": 0.78
      },
      "marketSize": {
        "low": 500000,
        "mid": 2000000,
        "high": 5000000
      },
      "competitionLevel": "low",
      "recommendedAction": "BUILD",
      "reasoning": "Strong market demand with low competition and feasible implementation",
      "detectedAt": "2024-12-23T10:30:00Z"
    }
  ],
  "pagination": {
    "total": 127,
    "limit": 20,
    "offset": 0,
    "hasMore": true
  }
}
```

---

#### POST /intersections/detect

Trigger intersection detection.

```http
POST /api/intersections/detect
Content-Type: application/json

{
  "forceRefresh": false,
  "convergenceThreshold": 0.65
}
```

**Response (202 Accepted):**

```json
{
  "detectionId": "detection-uuid",
  "status": "running",
  "progress": 0,
  "estimatedDuration": 120,
  "message": "Intersection detection in progress"
}
```

---

#### GET /intersections/{id}

Get detailed intersection information.

```http
GET /api/intersections/intersection-uuid
```

**Response (200 OK):**

```json
{
  "id": "intersection-uuid",
  "trends": [
    {
      "id": "trend-1",
      "keyword": "AI app development",
      "contribution": 0.45
    },
    {
      "id": "trend-2",
      "keyword": "no-code platforms",
      "contribution": 0.55
    }
  ],
  "scores": {
    "demand": {
      "score": 0.82,
      "signals": ["high_search_volume", "viral_potential", "growing_market"],
      "reasoning": "Consistent growth across all sources, emerging use cases"
    },
    "feasibility": {
      "score": 0.75,
      "signals": ["template_available", "moderate_complexity", "proven_tech"],
      "difficulty": "medium",
      "estimatedHours": 40
    },
    "uniqueness": {
      "score": 0.72,
      "competitorCount": 12,
      "marketSaturation": 0.28,
      "gaps": ["Focus on AI-assisted design", "Lower learning curve"]
    }
  },
  "appOpportunities": [
    {
      "template": "utility-single",
      "estimatedMonetization": 50000,
      "difficulty": "low",
      "timeToMarket": 5
    }
  ]
}
```

---

### App Endpoints

#### GET /apps

List generated applications.

```http
GET /api/apps?status=success&limit=20
```

**Query Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `status` | enum | Filter by status (`pending`, `building`, `success`, `failed`) |
| `template` | string | Filter by template type |
| `intersectionId` | string | Filter by intersection |

**Response (200 OK):**

```json
{
  "data": [
    {
      "id": "app-uuid",
      "appName": "CodeWeaver Pro",
      "packageName": "com.trendweaver.codeweaver",
      "template": "utility-single",
      "versionCode": 1,
      "versionName": "1.0.0",
      "buildStatus": "success",
      "buildDuration": 180,
      "apkPath": "/builds/app-uuid/app-release.apk",
      "aabPath": "/builds/app-uuid/app-release.aab",
      "createdAt": "2024-12-23T10:00:00Z",
      "buildCompletedAt": "2024-12-23T10:03:00Z"
    }
  ],
  "pagination": {
    "total": 45,
    "limit": 20,
    "offset": 0
  }
}
```

---

#### POST /apps/generate-spec

Generate app specification for intersection.

```http
POST /api/apps/generate-spec
Content-Type: application/json

{
  "intersectionId": "intersection-uuid"
}
```

**Response (201 Created):**

```json
{
  "id": "app-uuid",
  "intersectionId": "intersection-uuid",
  "appName": "CodeWeaver Pro",
  "packageName": "com.trendweaver.codeweaver",
  "template": "utility-single",
  "description": "AI-powered coding assistant for developers",
  "features": [
    {
      "name": "Code Generation",
      "description": "Generate code snippets from natural language",
      "estimatedHours": 8
    },
    {
      "name": "Syntax Highlighting",
      "description": "Multi-language syntax highlighting with themes",
      "estimatedHours": 4
    },
    {
      "name": "Code Sharing",
      "description": "Share code snippets with team members",
      "estimatedHours": 6
    }
  ],
  "monetization": "free",
  "targetAudience": "Developers and software engineers",
  "colors": {
    "primary": "#6366f1",
    "secondary": "#8b5cf6",
    "accent": "#ec4899"
  },
  "assetPrompts": {
    "icon": "minimalist coding assistant icon with AI brain symbol",
    "banner": "modern developer workspace with code editor and AI elements"
  },
  "generatedAt": "2024-12-23T14:30:00Z"
}
```

---

#### POST /apps/{id}/build

Start building APK/AAB.

```http
POST /api/apps/app-uuid/build
```

**Response (202 Accepted):**

```json
{
  "buildId": "build-uuid",
  "appId": "app-uuid",
  "status": "queued",
  "estimatedDuration": 300,
  "message": "Build queued successfully"
}
```

---

#### GET /apps/{id}/build-status

Get build progress.

```http
GET /api/apps/app-uuid/build-status
```

**Response (200 OK):**

```json
{
  "appId": "app-uuid",
  "status": "building",
  "progress": 65,
  "stage": "Compiling",
  "duration": 120,
  "estimatedRemaining": 60,
  "logs": [
    {
      "timestamp": "2024-12-23T14:30:00Z",
      "level": "info",
      "message": "Starting Gradle compilation"
    },
    {
      "timestamp": "2024-12-23T14:31:30Z",
      "level": "info",
      "message": "Resolving dependencies..."
    }
  ]
}
```

---

### Distribution Endpoints

#### POST /apps/{id}/publish

Publish to distribution channels.

```http
POST /api/apps/app-uuid/publish
Content-Type: application/json

{
  "channels": ["play-store", "amazon-appstore"],
  "releaseNotes": "Initial release with core features"
}
```

**Response (202 Accepted):**

```json
{
  "publishId": "publish-uuid",
  "appId": "app-uuid",
  "channels": ["play-store", "amazon-appstore"],
  "status": "uploading",
  "message": "Publishing to 2 channels"
}
```

---

#### GET /apps/{id}/distribution-status

Get publication status.

```http
GET /api/apps/app-uuid/distribution-status
```

**Response (200 OK):**

```json
{
  "appId": "app-uuid",
  "channels": {
    "play-store": {
      "status": "approved",
      "versionCode": 1,
      "publishedAt": "2024-12-23T14:45:00Z",
      "reviewNotes": "App approved successfully",
      "storeUrl": "https://play.google.com/store/apps/details?id=com.trendweaver.codeweaver"
    },
    "amazon-appstore": {
      "status": "pending",
      "versionCode": 1,
      "uploadedAt": "2024-12-23T14:30:00Z",
      "asin": "B0CP1XSQFF"
    }
  }
}
```

---

## IPC Channels

### Trend Operations

#### `trends:fetch`

Fetch latest trends.

```typescript
// Renderer
const trends = await window.ipcRenderer.invoke('trends:fetch', {
  limit: 50,
  offset: 0
});

// Main process
ipcMain.handle('trends:fetch', async (event, params) => {
  return predictionEngine.fetchLatestTrends(params.limit);
});
```

**Request:**
```typescript
{
  limit?: number;
  offset?: number;
}
```

**Response:**
```typescript
Trend[]
```

---

#### `trends:analyze`

Analyze specific trend.

```typescript
const analysis = await window.ipcRenderer.invoke('trends:analyze', {
  trendId: 'trend-uuid'
});
```

**Request:**
```typescript
{
  trendId: string;
}
```

**Response:**
```typescript
{
  id: string;
  keywordVariations: string[];
  seasonality: { pattern: string; peakMonths?: number[] };
  demographic: { ageGroups: string[]; regions: string[] };
  prediction: { nextMonth: number; nextQuarter: number };
}
```

---

### Intersection Operations

#### `intersections:detect`

Detect trend intersections.

```typescript
const intersections = await window.ipcRenderer.invoke('intersections:detect');
```

**Response:**
```typescript
Intersection[]
```

---

#### `intersections:score`

Score specific intersection.

```typescript
const score = await window.ipcRenderer.invoke('intersections:score', {
  intersectionId: 'intersection-uuid'
});
```

**Response:**
```typescript
{
  intersectionId: string;
  demand: { score: number; signals: string[] };
  feasibility: { score: number; difficulty: string };
  uniqueness: { score: number; competitorCount: number };
  composite: number;
}
```

---

### App Generation

#### `apps:generate-spec`

Generate app specification.

```typescript
const spec = await window.ipcRenderer.invoke('apps:generate-spec', {
  intersectionId: 'intersection-uuid'
});
```

**Response:**
```typescript
AppSpecification
```

---

#### `apps:build`

Start building app.

```typescript
const result = await window.ipcRenderer.invoke('apps:build', {
  appId: 'app-uuid'
});

// Listen to progress
window.ipcRenderer.on('build:progress', (event, progress) => {
  console.log(`Build progress: ${progress}%`);
});
```

**Response:**
```typescript
{
  success: boolean;
  apkPath?: string;
  aabPath?: string;
  duration: number;
  error?: string;
}
```

---

### Distribution

#### `distribution:publish`

Publish to stores.

```typescript
const result = await window.ipcRenderer.invoke('distribution:publish', {
  appId: 'app-uuid',
  channels: ['play-store', 'amazon-appstore']
});
```

**Response:**
```typescript
{
  success: boolean;
  results: {
    channel: string;
    success: boolean;
    versionCode?: number;
    error?: string;
  }[];
}
```

---

## Authentication

### API Key Authentication (Future)

```http
Authorization: Bearer <API_KEY>
```

### Environment Setup

```bash
# .env
TRENDWEAVER_API_KEY=tw_prod_xxxxx
```

---

## Error Handling

### Error Response Format

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "limit",
      "reason": "Must be between 1 and 100"
    },
    "timestamp": "2024-12-23T14:30:00Z"
  }
}
```

### HTTP Status Codes

| Code | Meaning | Example |
|---|---|---|
| `200` | Success | Request completed |
| `201` | Created | Resource created |
| `202` | Accepted | Async operation started |
| `400` | Bad Request | Invalid parameters |
| `401` | Unauthorized | Missing API key |
| `403` | Forbidden | Insufficient permissions |
| `404` | Not Found | Resource not found |
| `429` | Too Many Requests | Rate limit exceeded |
| `500` | Server Error | Internal error |

### Error Codes

| Code | Description |
|---|---|
| `VALIDATION_ERROR` | Invalid request parameters |
| `NOT_FOUND` | Resource not found |
| `UNAUTHORIZED` | Authentication failed |
| `RATE_LIMITED` | Too many requests |
| `BUILD_FAILED` | App build failed |
| `PUBLISH_FAILED` | Publishing to store failed |
| `INTERNAL_ERROR` | Server error |

---

## Rate Limiting

API rate limits (future):

| Endpoint | Limit | Window |
|---|---|---|
| `/trends` | 60 req | 1 minute |
| `/intersections` | 30 req | 1 minute |
| `/apps/build` | 5 req | 1 hour |
| `/apps/publish` | 2 req | 1 hour |

**Response Headers:**

```http
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1703422200
```

---

## WebSocket Events

Real-time event streaming (future):

```typescript
const ws = new WebSocket('wss://api.trendweaver.example.com/events');

ws.onmessage = (event) => {
  const { type, data } = JSON.parse(event.data);
  
  switch (type) {
    case 'trend:detected':
      console.log('New trend:', data);
      break;
    case 'intersection:found':
      console.log('New intersection:', data);
      break;
    case 'build:progress':
      console.log('Build progress:', data.progress);
      break;
  }
};
```

---

## API Client Examples

### JavaScript/TypeScript

```typescript
import axios from 'axios';

const client = axios.create({
  baseURL: 'http://localhost:5173/api',
  headers: {
    'Authorization': `Bearer ${process.env.TRENDWEAVER_API_KEY}`
  }
});

// Fetch trends
const trends = await client.get('/trends', {
  params: { limit: 50 }
});

// Generate app spec
const spec = await client.post('/apps/generate-spec', {
  intersectionId: 'intersection-uuid'
});
```

### Python

```python
import requests

client = requests.Session()
client.headers.update({
    'Authorization': f"Bearer {os.getenv('TRENDWEAVER_API_KEY')}"
})

# Fetch trends
response = client.get(
    'http://localhost:5173/api/trends',
    params={'limit': 50}
)
trends = response.json()

# Build app
response = client.post(
    'http://localhost:5173/api/apps/app-uuid/build'
)
build_status = response.json()
```

### cURL

```bash
# Fetch trends
curl -H "Authorization: Bearer $API_KEY" \
  "http://localhost:5173/api/trends?limit=50"

# Generate spec
curl -X POST \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"intersectionId":"intersection-uuid"}' \
  "http://localhost:5173/api/apps/generate-spec"
```

---

## API Versioning

Future versioning strategy:

```
/api/v1/trends      # Current stable
/api/v2/trends      # Beta features
/api/beta/trends    # Experimental
```

Current version: **v1** (implicit)

---

This documentation will expand as REST API is fully implemented in v2.0+.
