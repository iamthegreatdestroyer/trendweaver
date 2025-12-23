# Getting Started with TrendWeaver

This guide walks you through setting up TrendWeaver for local development and running your first trend analysis.

## Prerequisites

### Required Software

| Software | Version | Purpose |
|----------|---------|---------|
| Node.js | 18.x or 20.x | Electron main process & build tools |
| Python | 3.11+ | Prediction engine |
| Android SDK | API 34 | Building Android apps |
| Gradle | 8.4+ | Android build system |
| Git | Latest | Version control |

### Optional Software

| Software | Version | Purpose |
|----------|---------|---------|
| ComfyUI | Latest | AI image generation |
| Ollama | Latest | Local LLM (Code Llama 13B) |

### System Requirements

- **RAM**: 8GB minimum, 16GB recommended
- **Disk**: 10GB for dependencies + SDK
- **OS**: Windows 10/11, macOS 12+, Ubuntu 20.04+

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/trendweaver/trendweaver.git
cd trendweaver
```

### Step 2: Install Node.js Dependencies

```bash
npm install
```

### Step 3: Set Up Python Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 4: Download ML Models

The prediction engine requires sentence transformer models:

```bash
# Models are downloaded automatically on first run, or pre-download:
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

### Step 5: Configure Android SDK (Optional)

If you want to build Android apps:

```bash
# Set environment variable
export ANDROID_SDK_ROOT=/path/to/android/sdk  # Linux/macOS
$env:ANDROID_SDK_ROOT = "C:\Users\username\AppData\Local\Android\Sdk"  # Windows
```

---

## Configuration

### API Keys Setup

Create `config/api_keys.yaml`:

```yaml
# Required for trend sources
google_trends:
  # No API key required (uses pytrends)
  enabled: true

reddit:
  client_id: "your_client_id"
  client_secret: "your_client_secret"
  user_agent: "TrendWeaver/1.0"

news_api:
  api_key: "your_newsapi_key"

mastodon:
  instance_url: "https://mastodon.social"
  access_token: "your_access_token"  # Optional

# Required for spec generation
anthropic:
  api_key: "your_claude_api_key"
```

### Trend Sources Configuration

Create `config/trend_sources.yaml`:

```yaml
sources:
  google_trends:
    enabled: true
    geo: "US"
    timeframe: "now 7-d"
    limit: 50

  reddit:
    enabled: true
    subreddits:
      - technology
      - gaming
      - android
    limit: 100

  news_api:
    enabled: true
    categories:
      - technology
      - entertainment
    limit: 200

  mastodon:
    enabled: true
    limit: 50
```

> **Note**: See [Configuration Guide](configuration.md) for complete options.

---

## First Run

### Start Development Mode

```bash
npm run dev
```

This starts:
1. TypeScript compiler in watch mode
2. Vite dev server for React
3. Electron application

### Verify Services

The application logs show service status:

```
[TrendWeaver] Initializing services...
[TrendWeaver] Database initialized
[TrendWeaver] Prediction engine ready
[TrendWeaver] Build pipeline ready
[TrendWeaver] Distribution service ready
[TrendWeaver] Application ready
```

---

## Your First Trend Scan

### Using the CLI

```bash
# Scan for current trends
npm run prediction:scan

# Detect trend intersections
npm run prediction:detect

# Check prediction engine status
npm run prediction:status
```

### Using the UI

1. Open the TrendWeaver application
2. Navigate to **Dashboard** → **Trend Radar**
3. Click **Scan Trends** to fetch latest data
4. View detected intersections in the **Opportunities** panel

---

## Project Structure Overview

```
trendweaver/
├── src/
│   ├── main/              # Electron main process
│   │   ├── index.ts       # Entry point
│   │   ├── database/      # Drizzle ORM schema
│   │   └── services/      # Business logic
│   ├── renderer/          # React UI
│   │   ├── main.tsx       # React entry
│   │   └── styles/        # TailwindCSS
│   └── prediction/        # Python engine
│       ├── sources/       # Trend sources
│       ├── intersection/  # Bloom matching
│       ├── scoring/       # Opportunity scoring
│       └── spec_generator/# Claude integration
├── templates/             # Android app templates
├── config/                # YAML configuration
├── builds/                # Generated app builds
└── output/                # Distribution assets
```

---

## Running Tests

```bash
# Run all tests
npm test

# Run with watch mode
npm run test:watch

# Run with coverage
npm run test:coverage
```

---

## Common Issues

### Python Virtual Environment Not Found

```
Error: Prediction engine startup timeout
```

**Solution**: Ensure the virtual environment is activated and dependencies installed:

```bash
.venv\Scripts\Activate.ps1  # Windows
pip install -r requirements.txt
```

### Database Lock Errors

```
Error: SQLITE_BUSY: database is locked
```

**Solution**: Close other instances of TrendWeaver or database tools accessing `data/trendweaver.db`.

### Missing API Keys

```
Error: Missing required API key for 'anthropic'
```

**Solution**: Add missing keys to `config/api_keys.yaml`. See [Configuration](configuration.md).

---

## Next Steps

- [Architecture Overview](architecture.md) — Understand system design
- [Template System](templates/README.md) — Learn about Android templates
- [API Reference](api/prediction-engine.md) — Explore the prediction engine

---

*See [Troubleshooting](troubleshooting.md) for additional help.*
