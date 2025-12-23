# TrendWeaver System Architecture

Comprehensive overview of TrendWeaver's architecture, components, data flow, and design decisions.

## Table of Contents

1. [High-Level Architecture](#high-level-architecture)
2. [Electron-React Frontend](#electron-react-frontend)
3. [Python Prediction Engine](#python-prediction-engine)
4. [IPC Communication](#ipc-communication)
5. [Database Schema](#database-schema)
6. [Data Flow Diagrams](#data-flow-diagrams)
7. [Component Relationships](#component-relationships)
8. [Technology Stack](#technology-stack)

---

## High-Level Architecture

TrendWeaver follows a **three-layer distributed architecture**:

```
┌─────────────────────────────────────────────────────────────────────┐
│                      TRENDWEAVER ARCHITECTURE                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  PRESENTATION LAYER (Electron 28.x + React 18)            │   │
│  │  ─────────────────────────────────────────────────────────  │   │
│  │  • React UI Components                                     │   │
│  │  • Real-time Dashboard (Trends, Intersections, Apps)       │   │
│  │  • Recharts & D3.js Visualizations                         │   │
│  │  • Zustand State Management                                │   │
│  └────────────────────────────────────────────────────────────┘   │
│                          ▲                                          │
│                          │ IPC Messages                             │
│                          ▼                                          │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  APPLICATION LAYER (Electron Main Process - TypeScript)    │   │
│  │  ─────────────────────────────────────────────────────────  │   │
│  │  • IPC Handlers (trends, apps, distribution)               │   │
│  │  • Service Layer (Build, Asset, Prediction)                │   │
│  │  • tRPC Router for typed communication                      │   │
│  │  • Event Emitters for progress tracking                     │   │
│  └────────────────────────────────────────────────────────────┘   │
│                          ▲                                          │
│        ┌─────────────────┼─────────────────┬──────────────┐        │
│        │                 │                 │              │        │
│        ▼                 ▼                 ▼              ▼        │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────┐ │
│  │   SQLite     │ │ Python       │ │ Gradle       │ │ APIs     │ │
│  │   Database   │ │ Subprocess   │ │ Build Tools  │ │ (Store)  │ │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────┘ │
│        │                 │                 │              │        │
│        └─────────────────┼─────────────────┴──────────────┘        │
│                          │                                          │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  DATA LAYER                                                │   │
│  │  ─────────────────────────────────────────────────────────  │   │
│  │  • SQLite Database (Trends, Intersections, Apps)           │   │
│  │  • File System (APK, Assets, Configs)                      │   │
│  │  • ML Models Cache (Embeddings, FAISS Index)               │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Electron-React Frontend

### Architecture

```
src/renderer/
├── main.tsx              # Entry point
├── App.tsx               # Root component
├── index.html            # HTML shell
├── styles/               # TailwindCSS styles
└── components/
    ├── Dashboard/        # Main dashboard
    ├── TrendAnalysis/    # Trend viewing/analysis
    ├── AppGenerator/     # App creation UI
    ├── BuildStatus/      # Build monitoring
    └── Distribution/     # Publishing interface
```

### Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Framework** | Electron 28.x | Cross-platform desktop |
| **UI Framework** | React 18 | Component-based UI |
| **State Management** | Zustand | Global app state |
| **Styling** | TailwindCSS 3.4 | Utility-first CSS |
| **Routing** | React Router v6 | Client-side routing |
| **Visualization** | Recharts + D3.js | Trend graphs, charts |
| **HTTP Client** | axios | API requests |
| **Type Safety** | TypeScript 5.3 | Type checking |

### Key Components

#### Dashboard Component

Main application interface showing:
- **Trends Section:** Current trending keywords with search volume
- **Intersections:** Convergence points between trends
- **Apps:** Generated apps and their status
- **Distribution:** Publishing status across stores

```typescript
// src/renderer/components/Dashboard/Dashboard.tsx
export function Dashboard() {
  const trends = useQuery(['trends'], fetchTrends);
  const intersections = useQuery(['intersections'], detectIntersections);
  
  return (
    <div className="grid grid-cols-4 gap-4">
      <TrendGrid trends={trends.data} />
      <IntersectionGrid intersections={intersections.data} />
      <AppGrid apps={apps} />
      <DistributionStatus apps={apps} />
    </div>
  );
}
```

#### Trend Analysis Component

Displays detailed analysis of selected trend:
- Search volume over time
- Related keywords
- Geographic distribution
- Sentiment analysis
- Intersection opportunities

#### App Generator Component

Interactive form for creating app specifications:
- Select intersection
- Choose template
- Configure features
- Set monetization
- Preview generated spec

### State Management (Zustand)

```typescript
// src/renderer/store/appStore.ts
interface AppState {
  apps: App[];
  selectedApp: App | null;
  buildProgress: number;
  
  setApps: (apps: App[]) => void;
  selectApp: (app: App) => void;
  updateBuildProgress: (progress: number) => void;
}

export const useAppStore = create<AppState>((set) => ({
  apps: [],
  selectedApp: null,
  buildProgress: 0,
  
  setApps: (apps) => set({ apps }),
  selectApp: (app) => set({ selectedApp: app }),
  updateBuildProgress: (progress) => set({ buildProgress: progress }),
}));
```

---

## Python Prediction Engine

### Architecture

```
src/prediction/
├── main.py                  # Entry point
├── trend_sources/           # Data collection
│   ├── base_source.py       # Abstract base class
│   ├── google_trends.py     # Google Trends
│   ├── reddit_scanner.py    # Reddit PRAW
│   ├── mastodon_api.py      # Mastodon
│   └── news_api.py          # NewsAPI
├── intersection/            # Trend matching
│   ├── bloom_matcher.py     # Bloom filter (O(k))
│   ├── embedding_engine.py  # Sentence transformers
│   ├── faiss_index.py       # Vector search
│   └── intersection_detector.py  # Convergence detection
├── scoring/                 # Multi-factor scoring
│   ├── demand_scorer.py     # Market demand
│   ├── feasibility_scorer.py# Build complexity
│   ├── uniqueness_scorer.py # Competition analysis
│   └── composite_scorer.py  # Weighted combination
└── spec_generator/          # App spec generation
    ├── claude_client.py     # Claude API
    └── spec_templates.py    # Prompt templates
```

### Prediction Pipeline

The engine processes trends through a multi-stage pipeline:

```
1. DATA COLLECTION
   ├── Fetch from Google Trends
   ├── Scan Reddit discussions
   ├── Gather Mastodon hashtags
   └── Check NewsAPI coverage
   
2. DEDUPLICATION
   ├── Bloom filter matching
   ├── Exact string comparison
   └── Semantic similarity (embeddings)
   
3. EMBEDDING
   ├── sentence-transformers (all-MiniLM-L6-v2)
   ├── Generate 384-dim vectors
   └── Store in FAISS index
   
4. INTERSECTION DETECTION
   ├── Retrieve similar trend combinations
   ├── Compute convergence scores
   └── Filter by threshold (0.65)
   
5. SCORING
   ├── Demand: Search volume + growth
   ├── Feasibility: Template fit + complexity
   ├── Uniqueness: Competitor count + gap
   └── Composite: Weighted average
   
6. APP SPEC GENERATION
   ├── Claude API (claude-3-haiku)
   ├── Generate app name, features
   ├── Create color scheme
   └── Generate asset prompts
```

### Key Algorithms

#### Bloom Filter Matching (O(k) complexity)

Efficient probabilistic matching for trend deduplication:

```python
# src/prediction/intersection/bloom_matcher.py
from pybloom_live import BloomFilter

class BloomMatcher:
    def __init__(self, capacity=100000, error_rate=0.01):
        self.filter = BloomFilter(capacity=capacity, error_rate=error_rate)
    
    def add_trend(self, keyword: str) -> None:
        self.filter.add(keyword)
    
    def has_trend(self, keyword: str) -> bool:
        """O(k) lookup where k = number of hash functions"""
        return keyword in self.filter
```

**Benefits:**
- O(1) insert/lookup (with k hash functions)
- Fixed memory footprint (~1% false positive rate)
- Suitable for millions of trends

#### Sentence Transformers Embeddings

Semantic similarity using pre-trained model:

```python
# src/prediction/intersection/embedding_engine.py
from sentence_transformers import SentenceTransformer

class EmbeddingEngine:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def embed_trend(self, keyword: str) -> np.ndarray:
        """Generate 384-dimensional embedding"""
        return self.model.encode(keyword, convert_to_numpy=True)
    
    def similarity(self, keyword1: str, keyword2: str) -> float:
        """Cosine similarity between trends"""
        e1 = self.embed_trend(keyword1)
        e2 = self.embed_trend(keyword2)
        return np.dot(e1, e2) / (np.linalg.norm(e1) * np.linalg.norm(e2))
```

#### FAISS Vector Search

Fast approximate nearest neighbor search:

```python
# src/prediction/intersection/faiss_index.py
import faiss
import numpy as np

class FAISSIndex:
    def __init__(self, dimension=384):
        self.index = faiss.IndexFlatL2(dimension)
        self.trends = []
    
    def add(self, trend: str, embedding: np.ndarray) -> None:
        self.index.add(np.array([embedding]))
        self.trends.append(trend)
    
    def search(self, query_embedding: np.ndarray, k=10) -> List[str]:
        """Find k nearest trends"""
        distances, indices = self.index.search(np.array([query_embedding]), k)
        return [self.trends[i] for i in indices[0]]
```

#### Multi-Factor Scoring

```python
# src/prediction/scoring/composite_scorer.py
class CompositeScorer:
    def score_intersection(self, intersection: Intersection) -> float:
        # Individual scores (0.0-1.0)
        demand_score = self.demand_scorer.score(intersection)
        feasibility_score = self.feasibility_scorer.score(intersection)
        uniqueness_score = self.uniqueness_scorer.score(intersection)
        
        # Weighted average
        composite = (
            0.40 * demand_score +      # 40% market demand
            0.35 * feasibility_score + # 35% technical feasibility
            0.25 * uniqueness_score    # 25% uniqueness/gap
        )
        
        return min(1.0, composite)
```

### Claude API Integration

```python
# src/prediction/spec_generator/claude_client.py
from anthropic import Anthropic

class ClaudeSpecGenerator:
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
    
    def generate_spec(self, intersection: Intersection) -> AppSpec:
        prompt = self._build_prompt(intersection)
        
        response = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=1000,
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}]
        )
        
        spec_json = response.content[0].text
        return AppSpec.parse_raw(spec_json)
    
    def _build_prompt(self, intersection: Intersection) -> str:
        """Create detailed prompt for spec generation"""
        # Format intersection data and request spec
        # Includes examples, constraints, format requirements
```

---

## IPC Communication

### IPC Protocol

TrendWeaver uses **Electron IPC** for main↔renderer communication:

```typescript
// Main process (src/main/index.ts)
ipcMain.handle('trends:fetch', async () => {
  return predictionEngine.fetchLatestTrends();
});

// Renderer process (src/renderer/components/Dashboard.tsx)
const trends = await window.ipcRenderer.invoke('trends:fetch');
```

### IPC Channels

| Channel | Direction | Purpose | Request Type | Response Type |
|---|---|---|---|---|
| `trends:fetch` | ↔ | Fetch latest trends | `{}` | `Trend[]` |
| `trends:analyze` | → | Deep trend analysis | `{ trendId }` | `TrendAnalysis` |
| `intersections:detect` | ↔ | Detect convergences | `{}` | `Intersection[]` |
| `intersections:score` | → | Score intersection | `{ id }` | `IntersectionScore` |
| `apps:generate-spec` | → | Generate spec | `{ intersectionId }` | `AppSpec` |
| `apps:build` | → | Start build | `{ appId }` | `BuildResult` |
| `distribution:publish` | → | Publish to stores | `{ appId, channels }` | `PublishResult` |

### IPC Data Types

```typescript
// Core data structures for IPC
interface Trend {
  id: string;
  keyword: string;
  searchVolume: number;      // 0-100
  growthRate: number;        // percentage
  source: 'google' | 'reddit' | 'mastodon' | 'news';
}

interface Intersection {
  id: string;
  trendIds: string[];
  convergenceScore: number;  // 0.0-1.0
  recommendedAction: 'BUILD' | 'MONITOR' | 'SKIP';
}

interface AppSpec {
  appName: string;
  template: string;
  features: string[];
  colors: { primary: string; secondary: string };
}
```

### JSON-RPC Over IPC

For typed communication, services use electron-trpc:

```typescript
// src/main/trpc.ts
import { createElectronIPCTransport } from 'electron-trpc/main';

const router = t.router({
  trends: t.procedure
    .input(z.object({ limit: z.number().optional() }))
    .query(async ({ input }) => {
      return predictionEngine.fetchLatestTrends(input?.limit);
    }),
});

createElectronIPCTransport({
  router,
  ipcMain,
});
```

---

## Database Schema

SQLite database with Drizzle ORM. Located at `data/trendweaver.db`.

### Core Tables

#### `trends` Table

```typescript
// src/main/database/schema.ts
export const trends = sqliteTable('trends', {
  id: text('id').primaryKey(),
  keyword: text('keyword').notNull().unique(),
  source: text('source').notNull(),  // 'google' | 'reddit' | 'mastodon' | 'news'
  searchVolume: integer('search_volume'),  // 0-100 scale
  growthRate: real('growth_rate'),   // percentage
  mentionCount: integer('mention_count'),
  sentiment: text('sentiment'),      // 'positive' | 'neutral' | 'negative'
  categories: text('categories'),    // JSON array
  embedding: text('embedding'),      // Serialized 384-dim vector
  discoveredAt: integer('discovered_at'),  // UNIX timestamp
  lastUpdatedAt: integer('last_updated_at'),
  createdAt: integer('created_at').default(sql`CURRENT_TIMESTAMP`),
});
```

**Indexes:**
```sql
CREATE INDEX idx_trends_keyword ON trends(keyword);
CREATE INDEX idx_trends_source ON trends(source);
CREATE INDEX idx_trends_discovered ON trends(discoveredAt DESC);
CREATE INDEX idx_trends_search_volume ON trends(searchVolume DESC);
```

#### `intersections` Table

```typescript
export const intersections = sqliteTable('intersections', {
  id: text('id').primaryKey(),
  trendIds: text('trend_ids').notNull(),  // JSON array
  convergenceScore: real('convergence_score').notNull(),  // 0.0-1.0
  categories: text('categories').notNull(),  // JSON array
  demandScore: real('demand_score'),
  feasibilityScore: real('feasibility_score'),
  uniquenessScore: real('uniqueness_score'),
  compositeScore: real('composite_score'),
  marketSizeLow: integer('market_size_low'),
  marketSizeMid: integer('market_size_mid'),
  marketSizeHigh: integer('market_size_high'),
  competitionLevel: text('competition_level'),  // 'low' | 'medium' | 'high'
  recommendedAction: text('recommended_action'),  // 'BUILD' | 'MONITOR' | 'SKIP'
  detectedAt: integer('detected_at'),
  createdAt: integer('created_at').default(sql`CURRENT_TIMESTAMP`),
});
```

#### `apps` Table

```typescript
export const apps = sqliteTable('apps', {
  id: text('id').primaryKey(),
  intersectionId: text('intersection_id').references(() => intersections.id),
  appName: text('app_name').notNull(),
  packageName: text('package_name').notNull().unique(),
  template: text('template').notNull(),  // Template type
  versionCode: integer('version_code').default(1),
  versionName: text('version_name').default('1.0.0'),
  description: text('description'),
  features: text('features'),  // JSON array
  generatedSpec: text('generated_spec'),  // Full spec JSON
  buildStatus: text('build_status'),  // 'pending' | 'building' | 'success' | 'failed'
  buildPath: text('build_path'),  // Path to APK/AAB
  buildError: text('build_error'),
  buildStartedAt: integer('build_started_at'),
  buildCompletedAt: integer('build_completed_at'),
  createdAt: integer('created_at').default(sql`CURRENT_TIMESTAMP`),
});
```

#### `distributions` Table

```typescript
export const distributions = sqliteTable('distributions', {
  id: text('id').primaryKey(),
  appId: text('app_id').notNull().references(() => apps.id),
  channel: text('channel').notNull(),  // 'play-store' | 'amazon' | 'samsung'
  status: text('status').notNull(),  // 'pending' | 'uploaded' | 'approved' | 'published' | 'rejected'
  versionCode: integer('version_code'),
  externalId: text('external_id'),  // Store-specific ID (e.g., Release ID for Play Store)
  storeUrl: text('store_url'),
  publishedAt: integer('published_at'),
  reviewStatus: text('review_status'),
  reviewNotes: text('review_notes'),
  createdAt: integer('created_at').default(sql`CURRENT_TIMESTAMP`),
});
```

#### `logs` Table

```typescript
export const logs = sqliteTable('logs', {
  id: text('id').primaryKey(),
  level: text('level').notNull(),  // 'debug' | 'info' | 'warn' | 'error'
  message: text('message').notNull(),
  context: text('context'),  // JSON object
  timestamp: integer('timestamp').default(sql`CURRENT_TIMESTAMP`),
});
```

### Entity Relationship Diagram

```
┌──────────────┐
│ trends       │
│──────────────│
│ id (PK)      │
│ keyword      │
│ searchVolume │
│ source       │
└──────────────┘
       ▲
       │ (foreign key in)
       │
┌──────────────────┐
│ intersections    │
│──────────────────│
│ id (PK)          │
│ trend_ids (JSON) │
│ composite_score  │
└──────────────────┘
       ▲
       │ (foreign key in)
       │
┌──────────────────┐
│ apps             │
│──────────────────│
│ id (PK)          │
│ intersection_id  │
│ packageName      │
│ buildStatus      │
└──────────────────┘
       │
       │ (foreign key out)
       ▼
┌──────────────────┐
│ distributions    │
│──────────────────│
│ id (PK)          │
│ app_id           │
│ channel          │
│ status           │
└──────────────────┘
```

---

## Data Flow Diagrams

### Trend Analysis Flow

```
User clicks "Fetch Trends"
        │
        ▼
  ┌─────────────────────────────────────┐
  │ Renderer sends IPC: trends:fetch    │
  └─────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────┐
  │ Main Process IPC Handler            │
  │ → PredictionEngineService.fetch()   │
  └─────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────┐
  │ Python Subprocess (JSON-RPC)        │
  │ → TrendSources.collect()            │
  └─────────────────────────────────────┘
        │
        ├─→ Google Trends API
        ├─→ Reddit PRAW
        ├─→ Mastodon API
        └─→ NewsAPI
        │
        ▼
  ┌─────────────────────────────────────┐
  │ Bloom Filter Deduplication          │
  │ (O(k) complexity)                   │
  └─────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────┐
  │ Store in SQLite                     │
  │ trends table                        │
  └─────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────┐
  │ Return trends via IPC               │
  │ to Renderer                         │
  └─────────────────────────────────────┘
        │
        ▼
  Dashboard displays trends in real-time
```

### Intersection Detection Flow

```
User clicks "Detect Intersections"
        │
        ▼
  ┌──────────────────────────────┐
  │ IPC: intersections:detect    │
  └──────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────────┐
  │ Python: IntersectionDetector.detect()│
  └──────────────────────────────────────┘
        │
        ├─→ Generate embeddings via
        │   sentence-transformers
        │
        ├─→ Search FAISS index for
        │   similar combinations
        │
        ├─→ Apply Bloom filter matching
        │   for trend pairs
        │
        └─→ Compute convergence scores
        │
        ▼
  ┌──────────────────────────────────┐
  │ Composite Scoring:               │
  │ • Demand (40%)                   │
  │ • Feasibility (35%)              │
  │ • Uniqueness (25%)               │
  └──────────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────┐
  │ Filter by threshold (0.65)       │
  │ and rank by score                │
  └──────────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────┐
  │ Store in SQLite                  │
  │ intersections table              │
  └──────────────────────────────────┘
        │
        ▼
  Dashboard displays top intersections
```

### App Generation Flow

```
User selects intersection + "Generate App"
        │
        ▼
  ┌─────────────────────────────────────────┐
  │ IPC: apps:generate-spec                 │
  │ + intersectionId                        │
  └─────────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────────┐
  │ Python: SpecGenerator.generate()        │
  │ • Build Claude prompt                   │
  │ • Include intersection data             │
  │ • Include template metadata             │
  └─────────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────────┐
  │ Claude API (claude-3-haiku)             │
  │ max_tokens: 1000                        │
  │ temperature: 0.7                        │
  └─────────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────────┐
  │ Parse Claude response:                  │
  │ • App name                              │
  │ • Features list                         │
  │ • Color scheme                          │
  │ • Asset prompts (icon, banner)          │
  └─────────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────────┐
  │ Store in SQLite                         │
  │ apps table                              │
  │ + generatedSpec JSON                    │
  └─────────────────────────────────────────┘
        │
        ▼
  ┌─────────────────────────────────────────┐
  │ Return spec to Renderer                 │
  │ Display in UI for review                │
  └─────────────────────────────────────────┘
```

### App Build Flow

```
User clicks "Build APK/AAB"
        │
        ▼
  ┌─────────────────────────────┐
  │ IPC: apps:build (appId)     │
  └─────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────────┐
  │ BuildPipelineService.buildApp()      │
  │ 1. Verify app exists                 │
  │ 2. Set buildStatus = 'building'      │
  │ 3. Load app config + spec            │
  └──────────────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────────┐
  │ Template Rendering:                  │
  │ • Apply spec variables to template   │
  │ • Generate Kotlin/Java sources       │
  │ • Create resources (colors, strings) │
  │ • Generate AndroidManifest.xml       │
  └──────────────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────────┐
  │ Gradle Build Process:                │
  │ gradle assembleRelease                │
  │ (or gradlew.bat on Windows)          │
  │                                       │
  │ • Compilation                        │
  │ • Dependency resolution              │
  │ • Resource processing                │
  │ • Dexing (Dalvik executable)        │
  │ • APK packaging                      │
  │ • Alignment & signing                │
  └──────────────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────────┐
  │ Artifact Generation:                 │
  │ • APK (debug)                        │
  │ • APK (release)                      │
  │ • AAB (for Play Store)               │
  └──────────────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────────┐
  │ Validation:                          │
  │ • Verify artifact exists             │
  │ • Calculate SHA-256 checksum         │
  │ • Validate signing certificate       │
  └──────────────────────────────────────┘
        │
        ▼
  ┌──────────────────────────────────────┐
  │ Update Database:                     │
  │ • buildStatus = 'success'            │
  │ • buildPath = artifact location      │
  │ • buildCompletedAt = timestamp       │
  └──────────────────────────────────────┘
        │
        ▼
  Dashboard shows build complete
  + link to APK/AAB
```

---

## Component Relationships

### Service Dependencies

```
PredictionEngineService
├── Python Subprocess (JSON-RPC)
├── SQLite Database (read/write trends, intersections)
├── Claude API (spec generation)
└── EventEmitter (progress events)

BuildPipelineService
├── SQLite Database (read/write apps)
├── Gradle (child process)
├── Android SDK
├── Template files
└── EventEmitter (progress events)

DistributionService
├── SQLite Database (read/write distributions)
├── Google Play API
├── Amazon Appstore API
├── Samsung Galaxy Store API
└── EventEmitter (progress events)
```

### React Component Hierarchy

```
App
├── Navbar
├── Sidebar
└── MainContent
    ├── Dashboard (/)
    │   ├── TrendGrid
    │   │   ├── TrendCard
    │   │   └── TrendChart (Recharts)
    │   ├── IntersectionGrid
    │   │   ├── IntersectionCard
    │   │   └── ScoreVisualization (D3.js)
    │   ├── AppGrid
    │   │   ├── AppCard
    │   │   └── BuildProgress
    │   └── DistributionStatus
    │       ├── ChannelStatus
    │       └── PublishLog
    ├── TrendDetail (/trends/:id)
    │   ├── TrendChart
    │   ├── RelatedTrends
    │   └── IntersectionOpportunities
    ├── AppDetail (/apps/:id)
    │   ├── SpecViewer
    │   ├── BuildStatus
    │   └── DistributionChannels
    └── Settings (/settings)
        ├── APIKeyConfig
        ├── DatabaseStatus
        └── LogViewer
```

---

## Technology Stack

### Frontend

| Technology | Version | Purpose |
|---|---|---|
| Electron | 28.x | Desktop framework |
| React | 18.x | UI library |
| TypeScript | 5.3 | Type safety |
| Vite | 5.x | Build tool |
| TailwindCSS | 3.4 | Styling |
| Zustand | 4.x | State management |
| Recharts | 2.x | React charts |
| D3.js | 7.x | Advanced visualization |
| axios | 1.x | HTTP client |

### Backend

| Technology | Version | Purpose |
|---|---|---|
| Node.js | 18.x+ | Runtime |
| TypeScript | 5.3 | Type safety |
| better-sqlite3 | 9.x | Database driver |
| Drizzle ORM | 0.29.x | ORM framework |
| Electron IPC | 28.x | Main↔Renderer comm |
| electron-trpc | 0.5.x | Typed RPC |
| Winston | 3.x | Logging |

### Python (Prediction Engine)

| Library | Version | Purpose |
|---|---|---|
| Python | 3.11+ | Runtime |
| pytrends | 4.x | Google Trends |
| PRAW | 7.x | Reddit API |
| sentence-transformers | 2.x | Text embeddings |
| FAISS | 1.x | Vector search |
| torch | 2.x | ML framework |
| anthropic | latest | Claude API |
| requests | 2.x | HTTP client |

### Build & Deployment

| Tool | Version | Purpose |
|---|---|---|
| Gradle | 8.4 | Android builds |
| Android SDK | 34 | Android tools |
| Electron Builder | 24.x | App packaging |
| Vitest | 1.x | Testing |
| ESLint | 8.x | Linting |
| Prettier | 3.x | Code formatting |

---

## Summary

TrendWeaver's three-layer architecture enables:

1. **Separation of Concerns** — Desktop UI, business logic, and data processing clearly separated
2. **Scalability** — Python engine can run independently or on remote server
3. **Type Safety** — TypeScript throughout ensures reliability
4. **Real-time Updates** — IPC events enable responsive UI updates
5. **Sub-Linear Algorithms** — Bloom filters and FAISS enable efficient processing of thousands of trends
6. **Extensibility** — New trend sources, templates, or stores easily added

The system is designed to be maintained, extended, and deployed across multiple platforms.
