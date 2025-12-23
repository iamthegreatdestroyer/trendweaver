# Electron IPC Channel Reference

This document provides a complete reference for all IPC (Inter-Process Communication) channels used between the Electron renderer and main processes.

## Overview

TrendWeaver uses Electron's IPC system for communication between the React UI (renderer) and the backend services (main process). All channels use `ipcMain.handle()` for async request/response patterns.

```mermaid
sequenceDiagram
    participant R as Renderer (React)
    participant P as Preload Script
    participant M as Main Process
    participant S as Services

    R->>P: window.api.trends.fetch()
    P->>M: ipcRenderer.invoke('trends:fetch')
    M->>S: PredictionEngineService.fetchLatestTrends()
    S-->>M: Trend[]
    M-->>P: Result
    P-->>R: Promise<Trend[]>
```

---

## Channel Categories

| Prefix | Purpose | Service |
|--------|---------|---------|
| `trends:*` | Trend data operations | PredictionEngineService |
| `intersections:*` | Intersection detection | PredictionEngineService |
| `apps:*` | App generation and building | BuildPipelineService |
| `distribution:*` | Publishing operations | DistributionService |
| `window:*` | Window controls | Built-in |
| `config:*` | Configuration management | ConfigService |

---

## Trend Channels

### `trends:fetch`

Fetches the latest trends from all configured sources.

**Request:** None

**Response:**
```typescript
interface TrendResponse {
  trends: Trend[];
  sources: {
    name: string;
    count: number;
    lastUpdated: Date;
  }[];
  totalCount: number;
}

interface Trend {
  id: string;
  source: 'google_trends' | 'reddit' | 'news_api' | 'mastodon';
  keyword: string;
  title?: string;
  volume: number;
  velocity: float;
  momentum: float;
  matchedCategories?: string[];
  capturedAt: Date;
}
```

**Example:**
```typescript
// Renderer
const { trends, totalCount } = await window.api.trends.fetch();
console.log(`Fetched ${totalCount} trends`);
```

---

### `trends:analyze`

Analyzes a specific trend for opportunity potential.

**Request:**
```typescript
interface AnalyzeRequest {
  trendId: string;
}
```

**Response:**
```typescript
interface TrendAnalysis {
  trend: Trend;
  categories: CategoryMatch[];
  relatedTrends: Trend[];
  opportunityScore: number;
  recommendation: 'pursue' | 'monitor' | 'skip';
}

interface CategoryMatch {
  categoryId: string;
  categoryName: string;
  confidence: number;
  suggestedTemplate: string;
}
```

**Example:**
```typescript
const analysis = await window.api.trends.analyze(trendId);
if (analysis.opportunityScore > 0.7) {
  console.log('High potential opportunity!');
}
```

---

### `trends:search`

Searches trends by keyword or filter criteria.

**Request:**
```typescript
interface SearchRequest {
  query?: string;
  sources?: TrendSourceType[];
  minVolume?: number;
  dateRange?: {
    start: Date;
    end: Date;
  };
  limit?: number;
  offset?: number;
}
```

**Response:**
```typescript
interface SearchResponse {
  trends: Trend[];
  total: number;
  hasMore: boolean;
}
```

---

## Intersection Channels

### `intersections:detect`

Triggers intersection detection across all current trends.

**Request:** None

**Response:**
```typescript
interface DetectionResponse {
  intersections: Intersection[];
  processedTrends: number;
  detectionTime: number; // milliseconds
}

interface Intersection {
  id: string;
  trendIds: string[];
  trends: Trend[];
  categoryId: string;
  categoryName: string;
  compositeScore: number;
  demandScore: number;
  feasibilityScore: number;
  uniquenessScore: number;
  status: 'detected' | 'analyzing' | 'approved' | 'rejected' | 'building';
  detectedAt: Date;
}
```

**Example:**
```typescript
const { intersections, processedTrends } = await window.api.intersections.detect();
console.log(`Found ${intersections.length} intersections from ${processedTrends} trends`);
```

---

### `intersections:score`

Recalculates scores for a specific intersection.

**Request:**
```typescript
interface ScoreRequest {
  intersectionId: string;
}
```

**Response:**
```typescript
interface ScoreResponse {
  intersection: Intersection;
  breakdown: {
    demandContribution: number;
    feasibilityContribution: number;
    uniquenessContribution: number;
    weightsUsed: {
      demand: number;
      feasibility: number;
      uniqueness: number;
    };
  };
  recommendation: {
    action: 'proceed' | 'consider' | 'delay' | 'avoid';
    reasoning: string;
    priority: number; // 1-10
    nextSteps: string[];
  };
}
```

---

### `intersections:list`

Lists intersections with filtering and pagination.

**Request:**
```typescript
interface ListRequest {
  status?: Intersection['status'][];
  minScore?: number;
  limit?: number;
  offset?: number;
  sortBy?: 'score' | 'detected_at' | 'demand' | 'feasibility' | 'uniqueness';
  sortOrder?: 'asc' | 'desc';
}
```

**Response:**
```typescript
interface ListResponse {
  intersections: Intersection[];
  total: number;
  hasMore: boolean;
}
```

---

### `intersections:approve`

Approves an intersection for app generation.

**Request:**
```typescript
interface ApproveRequest {
  intersectionId: string;
}
```

**Response:**
```typescript
interface ApproveResponse {
  intersection: Intersection;
  approved: boolean;
}
```

---

### `intersections:reject`

Rejects an intersection.

**Request:**
```typescript
interface RejectRequest {
  intersectionId: string;
  reason?: string;
}
```

---

## App Channels

### `apps:generate-spec`

Generates an app specification from an intersection using Claude.

**Request:**
```typescript
interface GenerateSpecRequest {
  intersectionId: string;
}
```

**Response:**
```typescript
interface AppSpec {
  id: string;
  name: string;
  packageName: string;
  displayName: string;
  description: string;
  template: string;
  variables: Record<string, any>;
  assets: AssetSpec[];
  features: string[];
  generatedAt: Date;
}

interface AssetSpec {
  type: 'drawable' | 'raw' | 'layout';
  name: string;
  description: string;
  prompt?: string; // For AI generation
}
```

**Example:**
```typescript
const spec = await window.api.apps.generateSpec(intersectionId);
console.log(`Generated spec for: ${spec.displayName}`);
```

---

### `apps:build`

Triggers the build process for an app.

**Request:**
```typescript
interface BuildRequest {
  appId: string;
}
```

**Response:**
```typescript
interface BuildResult {
  success: boolean;
  appId: string;
  apkPath?: string;
  aabPath?: string;
  error?: string;
  duration: number; // milliseconds
  logs: string[];
}
```

**Example:**
```typescript
const result = await window.api.apps.build(appId);
if (result.success) {
  console.log(`Built APK: ${result.apkPath}`);
} else {
  console.error(`Build failed: ${result.error}`);
}
```

---

### `apps:list`

Lists generated apps with filtering.

**Request:**
```typescript
interface AppsListRequest {
  status?: ('pending' | 'building' | 'success' | 'failed')[];
  limit?: number;
  offset?: number;
}
```

**Response:**
```typescript
interface AppsListResponse {
  apps: App[];
  total: number;
}

interface App {
  id: string;
  name: string;
  packageName: string;
  displayName: string;
  template: string;
  buildStatus: 'pending' | 'building' | 'success' | 'failed';
  buildPath?: string;
  versionCode: number;
  versionName: string;
  createdAt: Date;
}
```

---

### `apps:get`

Gets details for a specific app.

**Request:**
```typescript
interface GetAppRequest {
  appId: string;
}
```

**Response:**
```typescript
interface AppDetails extends App {
  intersection: Intersection;
  generatedSpec: AppSpec;
  buildLogs: string[];
  distributions: Distribution[];
}
```

---

## Distribution Channels

### `distribution:publish`

Publishes an app to one or more distribution channels.

**Request:**
```typescript
interface PublishRequest {
  appId: string;
  channels: ('google-play' | 'amazon' | 'samsung' | 'aptoide')[];
}
```

**Response:**
```typescript
interface PublishResponse {
  results: {
    channel: string;
    success: boolean;
    listingUrl?: string;
    error?: string;
  }[];
}
```

**Example:**
```typescript
const result = await window.api.distribution.publish(appId, ['google-play', 'amazon']);
for (const r of result.results) {
  if (r.success) {
    console.log(`Published to ${r.channel}: ${r.listingUrl}`);
  }
}
```

---

### `distribution:status`

Gets distribution status for an app.

**Request:**
```typescript
interface DistributionStatusRequest {
  appId: string;
}
```

**Response:**
```typescript
interface DistributionStatus {
  appId: string;
  distributions: Distribution[];
}

interface Distribution {
  id: string;
  channel: string;
  status: 'pending' | 'submitted' | 'live' | 'rejected';
  listingUrl?: string;
  price: number;
  salesCount: number;
  revenue: number;
  publishedAt?: Date;
}
```

---

## Window Channels

### `window:minimize`

Minimizes the application window.

**Request:** None (one-way, uses `ipcMain.on`)

**Example:**
```typescript
window.api.window.minimize();
```

---

### `window:maximize`

Toggles window maximize/restore.

**Request:** None

---

### `window:close`

Closes the application window.

**Request:** None

---

## Configuration Channels

### `config:get`

Gets configuration values.

**Request:**
```typescript
interface ConfigGetRequest {
  key: string; // Dot-notation path, e.g., 'sources.reddit.enabled'
}
```

**Response:**
```typescript
interface ConfigGetResponse {
  key: string;
  value: any;
}
```

---

### `config:set`

Sets a configuration value.

**Request:**
```typescript
interface ConfigSetRequest {
  key: string;
  value: any;
}
```

**Response:**
```typescript
interface ConfigSetResponse {
  success: boolean;
  previousValue: any;
}
```

---

### `config:reload`

Reloads configuration from disk.

**Request:** None

**Response:**
```typescript
interface ConfigReloadResponse {
  success: boolean;
  loadedFiles: string[];
}
```

---

## Preload API Structure

The preload script exposes a type-safe API to the renderer:

```typescript
// src/preload/index.ts
declare global {
  interface Window {
    api: {
      trends: {
        fetch: () => Promise<TrendResponse>;
        analyze: (trendId: string) => Promise<TrendAnalysis>;
        search: (request: SearchRequest) => Promise<SearchResponse>;
      };
      intersections: {
        detect: () => Promise<DetectionResponse>;
        score: (id: string) => Promise<ScoreResponse>;
        list: (request: ListRequest) => Promise<ListResponse>;
        approve: (id: string) => Promise<ApproveResponse>;
        reject: (id: string, reason?: string) => Promise<void>;
      };
      apps: {
        generateSpec: (intersectionId: string) => Promise<AppSpec>;
        build: (appId: string) => Promise<BuildResult>;
        list: (request: AppsListRequest) => Promise<AppsListResponse>;
        get: (appId: string) => Promise<AppDetails>;
      };
      distribution: {
        publish: (appId: string, channels: string[]) => Promise<PublishResponse>;
        status: (appId: string) => Promise<DistributionStatus>;
      };
      window: {
        minimize: () => void;
        maximize: () => void;
        close: () => void;
      };
      config: {
        get: (key: string) => Promise<any>;
        set: (key: string, value: any) => Promise<boolean>;
        reload: () => Promise<boolean>;
      };
    };
  }
}
```

---

## Error Handling

All IPC handlers return errors in a consistent format:

```typescript
interface IPCError {
  code: string;
  message: string;
  details?: any;
}

// Common error codes
const ERROR_CODES = {
  NOT_FOUND: 'NOT_FOUND',
  VALIDATION_ERROR: 'VALIDATION_ERROR',
  PREDICTION_ERROR: 'PREDICTION_ERROR',
  BUILD_ERROR: 'BUILD_ERROR',
  DISTRIBUTION_ERROR: 'DISTRIBUTION_ERROR',
  CONFIG_ERROR: 'CONFIG_ERROR',
  INTERNAL_ERROR: 'INTERNAL_ERROR',
};
```

**Example error handling:**
```typescript
try {
  const result = await window.api.apps.build(appId);
} catch (error) {
  if (error.code === 'BUILD_ERROR') {
    console.error('Build failed:', error.message);
  }
}
```

---

## See Also

- [TypeScript Services](services.md)
- [Prediction Engine API](prediction-engine.md)
- [Architecture Overview](../architecture.md)
