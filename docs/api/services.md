# TypeScript Services Reference

This document provides a complete reference for the TypeScript service classes in the Electron main process.

## Service Architecture

```mermaid
graph TB
    subgraph Main["Main Process"]
        Index[index.ts]
        IPC[IPC Handlers]
    end

    subgraph Services["Service Layer"]
        PES[PredictionEngineService]
        BPS[BuildPipelineService]
        DS[DistributionService]
    end

    subgraph External["External Dependencies"]
        Python[Python Subprocess]
        Gradle[Gradle Build]
        APIs[Store APIs]
    end

    Index --> Services
    IPC <--> Services
    PES <--> Python
    BPS <--> Gradle
    DS <--> APIs
```

---

## PredictionEngineService

Bridge between Electron main process and Python prediction engine.

**Location:** [src/main/services/prediction-engine.ts](../../src/main/services/prediction-engine.ts)

### Class Definition

```typescript
class PredictionEngineService extends EventEmitter {
  constructor();
  
  // Lifecycle
  async initialize(): Promise<void>;
  async shutdown(): Promise<void>;
  
  // Trend Operations
  async fetchLatestTrends(): Promise<Trend[]>;
  async analyzeTrend(trendId: string): Promise<TrendAnalysis>;
  
  // Intersection Operations
  async detectIntersections(): Promise<Intersection[]>;
  async scoreIntersection(intersectionId: string): Promise<ScoreResult>;
  
  // Spec Generation
  async generateAppSpec(intersectionId: string): Promise<AppSpec>;
}
```

### Initialization

```typescript
const predictionEngine = new PredictionEngineService();
await predictionEngine.initialize();

// Service is ready when 'ready' event fires
predictionEngine.on('ready', () => {
  console.log('Prediction engine ready');
});
```

### Communication Protocol

The service uses JSON-RPC 2.0 over stdin/stdout with the Python subprocess:

```typescript
interface RPCMessage {
  jsonrpc: '2.0';
  id?: string;
  method?: string;
  params?: unknown;
  result?: unknown;
  error?: { code: number; message: string; data?: unknown };
}
```

### Methods

#### `initialize()`

Starts the Python subprocess and waits for ready signal.

```typescript
async initialize(): Promise<void>
```

**Throws:** `Error` if startup times out (10 seconds)

---

#### `shutdown()`

Gracefully terminates the Python subprocess.

```typescript
async shutdown(): Promise<void>
```

---

#### `fetchLatestTrends()`

Fetches trends from all configured sources.

```typescript
async fetchLatestTrends(): Promise<Trend[]>
```

**Returns:** Array of normalized trend objects

**Example:**
```typescript
const trends = await predictionEngine.fetchLatestTrends();
console.log(`Fetched ${trends.length} trends`);
```

---

#### `analyzeTrend(trendId)`

Analyzes a specific trend for opportunity potential.

```typescript
async analyzeTrend(trendId: string): Promise<TrendAnalysis>
```

**Parameters:**
- `trendId` — UUID of the trend to analyze

**Returns:** Analysis result with category matches and recommendations

---

#### `detectIntersections()`

Runs intersection detection across all current trends.

```typescript
async detectIntersections(): Promise<Intersection[]>
```

**Returns:** Array of detected intersections sorted by composite score

---

#### `scoreIntersection(intersectionId)`

Calculates detailed scores for an intersection.

```typescript
async scoreIntersection(intersectionId: string): Promise<ScoreResult>
```

**Parameters:**
- `intersectionId` — UUID of the intersection

**Returns:** Detailed score breakdown and recommendations

---

#### `generateAppSpec(intersectionId)`

Generates an app specification using Claude API.

```typescript
async generateAppSpec(intersectionId: string): Promise<AppSpec>
```

**Parameters:**
- `intersectionId` — UUID of the intersection

**Returns:** Complete app specification for building

---

### Events

| Event | Payload | Description |
|-------|---------|-------------|
| `ready` | None | Engine is initialized and ready |
| `log` | `string` | Log message from Python |
| `error` | `Error` | Error from Python subprocess |
| `exit` | `{ code: number, signal: string }` | Subprocess exited |

---

## BuildPipelineService

Manages Android app build process using Gradle.

**Location:** [src/main/services/build-pipeline.ts](../../src/main/services/build-pipeline.ts)

### Class Definition

```typescript
class BuildPipelineService extends EventEmitter {
  constructor();
  
  // Lifecycle
  async initialize(): Promise<void>;
  
  // Build Operations
  async buildApp(appId: string): Promise<BuildResult>;
  async cancelBuild(appId: string): Promise<void>;
  
  // Template Operations
  async listTemplates(): Promise<Template[]>;
  async validateTemplate(templateId: string): Promise<ValidationResult>;
}
```

### Interfaces

```typescript
interface BuildConfig {
  appId: string;
  packageName: string;
  displayName: string;
  template: string;
  versionCode: number;
  versionName: string;
  spec: Record<string, unknown>;
}

interface BuildResult {
  success: boolean;
  apkPath?: string;
  aabPath?: string;
  error?: string;
  duration: number;
}

interface Template {
  name: string;
  displayName: string;
  description: string;
  category: string;
  variables: TemplateVariable[];
  assets: AssetDefinition[];
}
```

### Methods

#### `initialize()`

Verifies Android SDK and template availability.

```typescript
async initialize(): Promise<void>
```

**Checks:**
- `ANDROID_SDK_ROOT` environment variable
- Template directories exist
- Gradle wrapper available

---

#### `buildApp(appId)`

Executes the complete build pipeline for an app.

```typescript
async buildApp(appId: string): Promise<BuildResult>
```

**Pipeline Steps:**
1. Fetch app configuration from database
2. Prepare project from template
3. Generate code from spec
4. Run Gradle build (`assembleRelease` + `bundleRelease`)
5. Update database with results

**Example:**
```typescript
const result = await buildPipeline.buildApp(appId);

if (result.success) {
  console.log(`APK: ${result.apkPath}`);
  console.log(`AAB: ${result.aabPath}`);
  console.log(`Duration: ${result.duration}ms`);
} else {
  console.error(`Build failed: ${result.error}`);
}
```

---

#### `cancelBuild(appId)`

Cancels an in-progress build.

```typescript
async cancelBuild(appId: string): Promise<void>
```

---

#### `listTemplates()`

Lists all available Android templates.

```typescript
async listTemplates(): Promise<Template[]>
```

**Returns:** Array of template definitions from `templates/*/template.yaml`

---

### Build Process Flow

```mermaid
flowchart TB
    Start[Start Build]
    GetApp[Get App from DB]
    UpdateStatus[Update Status: building]
    PrepareDir[Prepare Build Directory]
    CopyTemplate[Copy Template Files]
    ReplaceVars[Replace Variables]
    GenAssets[Generate Assets]
    Gradle[Run Gradle]
    Success{Build OK?}
    UpdateSuccess[Status: success]
    UpdateFailed[Status: failed]
    End[End]

    Start --> GetApp
    GetApp --> UpdateStatus
    UpdateStatus --> PrepareDir
    PrepareDir --> CopyTemplate
    CopyTemplate --> ReplaceVars
    ReplaceVars --> GenAssets
    GenAssets --> Gradle
    Gradle --> Success
    Success -->|Yes| UpdateSuccess
    Success -->|No| UpdateFailed
    UpdateSuccess --> End
    UpdateFailed --> End
```

---

### Events

| Event | Payload | Description |
|-------|---------|-------------|
| `build:start` | `{ appId: string }` | Build started |
| `build:progress` | `{ appId: string, stage: string, progress: number }` | Build progress update |
| `build:complete` | `BuildResult` | Build completed |
| `build:error` | `{ appId: string, error: Error }` | Build error |

---

## DistributionService

Manages multi-channel app distribution.

**Location:** [src/main/services/distribution.ts](../../src/main/services/distribution.ts)

### Class Definition

```typescript
class DistributionService extends EventEmitter {
  constructor();
  
  // Lifecycle
  async initialize(): Promise<void>;
  
  // Publishing
  async publishToChannels(appId: string, channels: string[]): Promise<PublishResult[]>;
  async getDistributionStatus(appId: string): Promise<Distribution[]>;
  
  // Channel Management
  async listChannels(): Promise<Channel[]>;
  async configureChannel(channelId: string, config: ChannelConfig): Promise<void>;
}
```

### Interfaces

```typescript
interface Channel {
  id: string;
  name: string;
  type: 'google-play' | 'amazon' | 'samsung' | 'aptoide' | 'f-droid';
  isConfigured: boolean;
  requiresAAB: boolean;
}

interface ChannelConfig {
  credentials: Record<string, string>;
  defaultTrack?: 'internal' | 'alpha' | 'beta' | 'production';
  autoPublish?: boolean;
}

interface PublishResult {
  channel: string;
  success: boolean;
  listingUrl?: string;
  trackingId?: string;
  error?: string;
}

interface Distribution {
  id: string;
  appId: string;
  channel: string;
  status: 'pending' | 'submitted' | 'processing' | 'live' | 'rejected';
  listingUrl?: string;
  price: number;
  salesCount: number;
  revenue: number;
  publishedAt?: Date;
  lastUpdated: Date;
}
```

### Methods

#### `publishToChannels(appId, channels)`

Publishes an app to specified distribution channels.

```typescript
async publishToChannels(appId: string, channels: string[]): Promise<PublishResult[]>
```

**Parameters:**
- `appId` — UUID of the app to publish
- `channels` — Array of channel IDs

**Returns:** Results for each channel (may include partial failures)

**Example:**
```typescript
const results = await distribution.publishToChannels(appId, [
  'google-play',
  'amazon',
  'samsung'
]);

for (const result of results) {
  if (result.success) {
    console.log(`${result.channel}: ${result.listingUrl}`);
  } else {
    console.error(`${result.channel} failed: ${result.error}`);
  }
}
```

---

#### `getDistributionStatus(appId)`

Gets distribution status across all channels.

```typescript
async getDistributionStatus(appId: string): Promise<Distribution[]>
```

---

#### `listChannels()`

Lists all available distribution channels.

```typescript
async listChannels(): Promise<Channel[]>
```

---

### Supported Channels

| Channel | AAB Required | Notes |
|---------|--------------|-------|
| Google Play | Yes | Requires Play Console API credentials |
| Amazon Appstore | No | APK supported |
| Samsung Galaxy Store | No | Seller Office API |
| Aptoide | No | Direct APK upload |
| F-Droid | No | Open source only |

---

## Database Access

All services access the database through Drizzle ORM.

```typescript
import { getDatabase, apps, trends, intersections } from '../database';
import { eq, desc, and } from 'drizzle-orm';

// Query example
const db = getDatabase();
const app = await db.select()
  .from(apps)
  .where(eq(apps.id, appId))
  .get();

// Insert example
await db.insert(apps).values({
  id: uuidv4(),
  name: 'My App',
  packageName: 'com.trendweaver.myapp',
  // ...
});

// Update example
await db.update(apps)
  .set({ buildStatus: 'success', buildPath: '/path/to/apk' })
  .where(eq(apps.id, appId));
```

---

## Error Handling

Services use typed errors for consistent handling:

```typescript
class ServiceError extends Error {
  constructor(
    public code: string,
    message: string,
    public details?: unknown
  ) {
    super(message);
  }
}

// Specific error types
class PredictionError extends ServiceError {}
class BuildError extends ServiceError {}
class DistributionError extends ServiceError {}

// Usage
try {
  await buildPipeline.buildApp(appId);
} catch (error) {
  if (error instanceof BuildError) {
    console.error(`Build failed [${error.code}]: ${error.message}`);
  }
}
```

---

## Logging

Services use Winston for structured logging:

```typescript
import { createLogger } from '../utils/logger';

const logger = createLogger('BuildPipeline');

logger.info('Build started', { appId, template });
logger.error('Build failed', { appId, error: error.message });
logger.debug('Gradle output', { output });
```

---

## See Also

- [IPC Channels](electron-ipc.md)
- [Prediction Engine API](prediction-engine.md)
- [Architecture Overview](../architecture.md)
