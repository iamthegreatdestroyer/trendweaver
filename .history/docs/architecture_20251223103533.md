# TrendWeaver Architecture

This document provides a comprehensive overview of TrendWeaver's system architecture, including data flows, component relationships, and design decisions.

## System Overview

TrendWeaver follows a **three-layer architecture**:

1. **Desktop Layer** — Electron + React for cross-platform UI
2. **Prediction Layer** — Python engine for ML-based trend analysis
3. **Build Layer** — Gradle + Android SDK for app generation

```mermaid
graph TB
    subgraph Desktop["Desktop Layer (Electron)"]
        UI[React UI]
        IPC[IPC Layer]
        DB[(SQLite)]
        Services[TypeScript Services]
    end

    subgraph Prediction["Prediction Layer (Python)"]
        Sources[Trend Sources]
        Bloom[Bloom Matcher]
        Scorer[Composite Scorer]
        Claude[Claude API]
    end

    subgraph Build["Build Layer"]
        Templates[Android Templates]
        Gradle[Gradle Build]
        Assets[Asset Generator]
    end

    UI <-->|Events| IPC
    IPC <-->|JSON-RPC| Services
    Services <-->|Drizzle ORM| DB
    Services <-->|Subprocess| Prediction
    
    Sources --> Bloom
    Bloom --> Scorer
    Scorer --> Claude
    
    Services --> Templates
    Templates --> Gradle
    Assets --> Gradle
```

---

## Core Components

### 1. Electron Main Process

The main process orchestrates all services and manages the application lifecycle.

```mermaid
graph LR
    subgraph Main["Main Process (index.ts)"]
        Init[Initialize]
        Window[BrowserWindow]
        IPC[IPC Handlers]
    end

    subgraph Services["Service Layer"]
        PE[PredictionEngineService]
        BP[BuildPipelineService]
        DS[DistributionService]
    end

    Init --> Window
    Init --> Services
    IPC <--> Services
    Window <--> IPC
```

**Key Files:**
- [src/main/index.ts](../src/main/index.ts) — Entry point
- [src/main/services/](../src/main/services/) — Service classes

### 2. Renderer Process

React-based UI with TailwindCSS styling.

**Technology Stack:**
- React 18 with functional components
- React Router for navigation
- Zustand for state management
- Recharts + D3.js for visualization
- TailwindCSS for styling

### 3. Python Prediction Engine

Subprocess managed by `PredictionEngineService`, communicating via JSON-RPC over stdin/stdout.

```mermaid
graph TB
    subgraph TypeScript["TypeScript (Main Process)"]
        PES[PredictionEngineService]
    end

    subgraph Python["Python (Subprocess)"]
        Main[main.py]
        Sources[TrendSources]
        Intersection[IntersectionDetector]
        Scoring[CompositeScorer]
        Spec[SpecGenerator]
    end

    PES <-->|JSON-RPC| Main
    Main --> Sources
    Sources --> Intersection
    Intersection --> Scoring
    Scoring --> Spec
```

---

## Prediction Engine Pipeline

The prediction engine follows a multi-stage pipeline for trend detection and app opportunity scoring.

```mermaid
flowchart LR
    subgraph Sources["1. Data Collection"]
        GT[Google Trends]
        RD[Reddit API]
        NA[NewsAPI]
        MA[Mastodon]
    end

    subgraph Processing["2. Processing"]
        NRM[Normalize]
        EMB[Embed<br/>MiniLM-L6]
        BLM[Bloom Match]
    end

    subgraph Detection["3. Detection"]
        INT[Find<br/>Intersections]
        CLU[Cluster<br/>Similar]
    end

    subgraph Scoring["4. Scoring"]
        DEM[Demand<br/>0.4 weight]
        FEA[Feasibility<br/>0.35 weight]
        UNQ[Uniqueness<br/>0.25 weight]
        COM[Composite<br/>Score]
    end

    subgraph Output["5. Output"]
        RNK[Rank<br/>Opportunities]
        GEN[Generate<br/>App Spec]
    end

    GT & RD & NA & MA --> NRM
    NRM --> EMB
    EMB --> BLM
    BLM --> INT
    INT --> CLU
    CLU --> DEM & FEA & UNQ
    DEM & FEA & UNQ --> COM
    COM --> RNK
    RNK --> GEN
```

### Bloom Filter Matching

The core innovation: **O(k) trend-category matching** instead of O(n²).

```mermaid
flowchart TB
    subgraph Phase1["Phase 1: Bloom Pre-Screening O(k)"]
        Trend[Trend Keyword]
        Variations[Generate Variations]
        BloomLookup[Bloom Filter Lookup]
        Candidates[Candidate Categories]
    end

    subgraph Phase2["Phase 2: Embedding Refinement O(d)"]
        Encode[Encode with MiniLM]
        Similarity[Cosine Similarity]
        Threshold{"> 0.6?"}
        Match[Confirmed Match]
    end

    Trend --> Variations
    Variations --> BloomLookup
    BloomLookup -->|k hash functions| Candidates
    Candidates --> Encode
    Encode --> Similarity
    Similarity --> Threshold
    Threshold -->|Yes| Match
    Threshold -->|No| Reject[Reject]
```

**Complexity Analysis:**

| Approach | Time Complexity | Space |
|----------|-----------------|-------|
| Brute Force | O(n × m × d) | O(n + m) |
| Bloom + Embedding | O(n × k) + O(c × d) | O(m × b) |

Where:
- n = number of trends
- m = number of categories  
- d = embedding dimension (384)
- k = hash functions (~7)
- c = candidates (≪ m)
- b = bits per Bloom filter

---

## Build Process

The build pipeline transforms an approved opportunity into a signed Android APK/AAB.

```mermaid
flowchart TB
    subgraph Input["Input"]
        Opp[Approved Opportunity]
        Spec[Generated Spec]
    end

    subgraph Preparation["1. Preparation"]
        Select[Select Template]
        Copy[Copy Template Files]
        Replace[Replace Variables]
    end

    subgraph Generation["2. Code Generation"]
        Assets[Generate Assets<br/>ComfyUI/SDXL]
        Code[Modify Code<br/>Copilot/Ollama]
        Resources[Generate Resources]
    end

    subgraph Build["3. Build"]
        Gradle[Gradle assembleRelease]
        Sign[Sign APK/AAB]
        Output[Output Artifacts]
    end

    Opp --> Select
    Spec --> Replace
    Select --> Copy
    Copy --> Replace
    Replace --> Assets & Code & Resources
    Assets & Code & Resources --> Gradle
    Gradle --> Sign
    Sign --> Output
```

---

## Data Model

### Entity Relationship Diagram

```mermaid
erDiagram
    CATEGORIES ||--o{ TRENDS : matches
    TRENDS ||--o{ INTERSECTIONS : contains
    INTERSECTIONS ||--o| APPS : generates
    APPS ||--o{ DISTRIBUTIONS : publishes

    CATEGORIES {
        string id PK
        string name
        blob bloom_signature
        json keywords
    }

    TRENDS {
        string id PK
        int source
        string keyword
        int volume
        float velocity
        blob embedding
    }

    INTERSECTIONS {
        string id PK
        json trend_ids
        float demand_score
        float feasibility_score
        float uniqueness_score
        float composite_score
        string status
    }

    APPS {
        string id PK
        string intersection_id FK
        string package_name
        string template
        json generated_spec
        string build_status
    }

    DISTRIBUTIONS {
        string id PK
        string app_id FK
        string channel
        float price
        int sales_count
    }
```

### Key Tables

| Table | Purpose | Records |
|-------|---------|---------|
| `categories` | App categories with Bloom signatures | ~100 |
| `trends` | Captured trend data from all sources | ~1000/day |
| `intersections` | Detected multi-trend opportunities | ~50/day |
| `apps` | Generated app specifications | Varies |
| `distributions` | Publishing channel records | Per app |

---

## IPC Communication

Communication between Electron renderer and main process uses typed IPC channels.

```mermaid
sequenceDiagram
    participant R as Renderer (React)
    participant I as IPC Layer
    participant M as Main Process
    participant P as Python Engine

    R->>I: invoke('trends:fetch')
    I->>M: ipcMain.handle
    M->>P: JSON-RPC request
    P-->>M: JSON-RPC response
    M-->>I: Promise resolve
    I-->>R: Trend data
```

**Channel Categories:**

| Prefix | Purpose |
|--------|---------|
| `trends:*` | Trend data operations |
| `intersections:*` | Intersection detection |
| `apps:*` | App generation and building |
| `distribution:*` | Publishing operations |
| `window:*` | Window controls |

---

## Technology Decisions

### Why Electron?

- Cross-platform desktop support (Windows, macOS, Linux)
- Native file system access for builds
- Subprocess management for Python engine
- Familiar web technologies (React, TypeScript)

### Why Python for Prediction?

- Rich ML ecosystem (sentence-transformers, FAISS, pytrends)
- pybloom-live for Bloom filter implementation
- Claude API SDK support
- Easy integration with data science tools

### Why Bloom Filters?

- Sub-linear O(k) lookup time
- Space-efficient (~10 bits per element)
- No false negatives (guaranteed detection)
- Acceptable 1% false positive rate for pre-screening

### Why SQLite?

- Local-first architecture (no server needed)
- File-based (portable, backup-friendly)
- Sufficient for single-user desktop app
- Drizzle ORM provides type safety

---

## Performance Characteristics

| Operation | Typical Time | Notes |
|-----------|-------------|-------|
| Trend scan (all sources) | 5-15 seconds | API rate limited |
| Bloom filter lookup | <1ms | O(k) per trend |
| Embedding generation | 10-50ms | Per batch of 32 |
| Intersection detection | 100-500ms | Depends on trend count |
| Composite scoring | 50-200ms | Per intersection |
| App spec generation | 2-5 seconds | Claude API call |
| Android build | 1-5 minutes | Gradle compile |

---

## Security Considerations

1. **API Keys** — Stored in `config/api_keys.yaml` (git-ignored)
2. **Context Isolation** — Enabled in Electron preload
3. **No Node Integration** — Renderer process sandboxed
4. **IPC Validation** — All handlers validate input
5. **Subprocess Isolation** — Python runs in separate process

---

## Scalability

Current architecture supports:

- **~100 categories** with Bloom filter signatures
- **~10,000 trends/day** processing
- **~50 intersections/day** detection
- **Single-user** desktop operation

For multi-user/server deployment, consider:

- PostgreSQL instead of SQLite
- Redis for caching
- Job queue for builds (Bull/BullMQ)
- Container orchestration

---

## Further Reading

- [Prediction Engine API](api/prediction-engine.md)
- [IPC Channel Reference](api/electron-ipc.md)
- [Service Classes](api/services.md)
