# TrendWeaver Installation Guide

Complete step-by-step setup instructions for TrendWeaver development environment.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Prerequisites Installation](#prerequisites-installation)
3. [Repository Setup](#repository-setup)
4. [Dependency Installation](#dependency-installation)
5. [API Key Configuration](#api-key-configuration)
6. [Database Initialization](#database-initialization)
7. [ML Model Download](#ml-model-download)
8. [Development Environment](#development-environment)
9. [Verification](#verification)
10. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Hardware

| Component | Requirement |
|---|---|
| **CPU** | Intel i5 / AMD Ryzen 5 or equivalent (quad-core minimum) |
| **RAM** | 8 GB minimum, 16 GB recommended |
| **Disk Space** | 50 GB (includes Android SDK, ML models, build cache) |
| **GPU** | Recommended for SDXL image generation (NVIDIA/AMD) |
| **Network** | Stable internet connection (≥10 Mbps) |

### Supported Operating Systems

- **Windows 10/11** (64-bit) — Fully supported
- **macOS 10.15+** (Intel & Apple Silicon)
- **Linux** (Ubuntu 20.04+, Fedora 35+)

---

## Prerequisites Installation

### 1. Node.js & npm

TrendWeaver requires Node.js 18.x or later.

#### Windows

1. Download from [nodejs.org](https://nodejs.org/) (LTS version)
2. Run installer and follow prompts
3. **Important:** Check "Add to PATH" during installation
4. Restart terminal/PowerShell
5. Verify installation:

```powershell
node --version    # Should show v18.x.x or later
npm --version     # Should show 9.x or later
```

#### macOS

```bash
# Using Homebrew (recommended)
brew install node

# Or download from nodejs.org and run installer

# Verify
node --version
npm --version
```

#### Linux (Ubuntu/Debian)

```bash
# Update package manager
sudo apt update

# Install Node.js
sudo apt install nodejs npm

# Verify
node --version
npm --version
```

---

### 2. Python 3.11+

The prediction engine requires Python 3.11 or later.

#### Windows

1. Download from [python.org](https://www.python.org/downloads/) (Python 3.11 or 3.12)
2. **Important:** Check "Add Python to PATH" during installation
3. Verify installation:

```powershell
python --version   # Should show Python 3.11.x or later
pip --version      # Should show pip version
```

#### macOS

```bash
# Using Homebrew
brew install python@3.11

# Create symlink if needed
brew link python@3.11

# Verify
python3 --version
pip3 --version
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3.11-dev python3-pip

# Verify
python3.11 --version
pip3 --version
```

---

### 3. Android SDK & Build Tools

Required for APK/AAB generation.

#### Windows

**Option A: Android Studio (Recommended)**

1. Download [Android Studio](https://developer.android.com/studio)
2. Run installer and follow setup wizard
3. When prompted, install:
   - Android SDK 34
   - Android Build Tools 34.0.0
   - Android Emulator (optional)
4. After installation, set environment variable:

```powershell
# Open System Environment Variables (Windows)
# or use PowerShell:
[Environment]::SetEnvironmentVariable("ANDROID_SDK_ROOT", "C:\Users\YourUsername\AppData\Local\Android\Sdk", "User")

# Restart PowerShell and verify
echo $env:ANDROID_SDK_ROOT
```

**Option B: Command Line Tools Only**

```powershell
# Create SDK directory
mkdir C:\Android\Sdk

# Download command-line tools
# https://developer.android.com/studio#downloads
# Unzip to: C:\Android\Sdk\cmdline-tools\latest

# Set environment variable
[Environment]::SetEnvironmentVariable("ANDROID_SDK_ROOT", "C:\Android\Sdk", "User")

# Install SDK packages using sdkmanager
cd C:\Android\Sdk\cmdline-tools\latest\bin
.\sdkmanager.bat "platforms;android-34" "build-tools;34.0.0"
```

#### macOS

```bash
# Using Homebrew
brew install android-sdk
brew install android-ndk

# Set environment variable (add to ~/.zshrc or ~/.bash_profile)
export ANDROID_SDK_ROOT=~/Library/Android/sdk
export PATH=$PATH:$ANDROID_SDK_ROOT/tools:$ANDROID_SDK_ROOT/platform-tools

# Install SDK packages
sdkmanager "platforms;android-34" "build-tools;34.0.0"
```

#### Linux (Ubuntu/Debian)

```bash
# Create SDK directory
mkdir -p ~/Android/Sdk
cd ~/Android/Sdk

# Download command-line tools from developer.android.com
# Unzip to cmdline-tools/latest

# Set environment variable (add to ~/.bashrc)
export ANDROID_SDK_ROOT=~/Android/Sdk
export PATH=$PATH:$ANDROID_SDK_ROOT/tools:$ANDROID_SDK_ROOT/platform-tools

# Install SDK packages
cmdline-tools/latest/bin/sdkmanager "platforms;android-34" "build-tools;34.0.0"
```

**Verify Installation:**

```powershell
# Windows
dir $env:ANDROID_SDK_ROOT

# macOS/Linux
ls -la $ANDROID_SDK_ROOT
```

---

### 4. Git

Required for cloning the repository.

#### Windows

1. Download [Git for Windows](https://git-scm.com/download/win)
2. Run installer with default options
3. Verify:

```powershell
git --version
```

#### macOS

```bash
# Using Homebrew
brew install git

# Or use Xcode Command Line Tools
xcode-select --install

# Verify
git --version
```

#### Linux

```bash
# Ubuntu/Debian
sudo apt install git

# Verify
git --version
```

---

### 5. Gradle (Optional - Bundled in Project)

Gradle is automatically managed by the project wrapper (`gradlew`).

---

## Repository Setup

### 1. Clone Repository

```bash
# Using HTTPS
git clone https://github.com/your-org/trendweaver.git
cd trendweaver

# Or using SSH (if configured)
git clone git@github.com:your-org/trendweaver.git
cd trendweaver
```

### 2. Verify Directory Structure

```powershell
# Windows
dir

# macOS/Linux
ls -la
```

Expected files in root directory:
```
package.json
tsconfig.json
vitest.config.ts
electron-builder.yml
requirements.txt
src/
templates/
docs/
tests/
```

---

## Dependency Installation

### 1. Node.js Dependencies

```bash
# Install npm packages
npm install

# This installs:
# - TypeScript compiler
# - React & React Router
# - Electron
# - Database (better-sqlite3, drizzle-orm)
# - Development tools (Vite, Vitest, ESLint)
```

**Installation Time:** 3-5 minutes (depends on internet speed)

**Verify:**
```bash
npm list electron
npm list react
```

### 2. Python Virtual Environment

Create isolated Python environment:

#### Windows

```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate

# You should see (.venv) in your prompt
```

#### macOS/Linux

```bash
# Create virtual environment
python3.11 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# You should see (.venv) in your prompt
```

### 3. Python Dependencies

```bash
# Ensure virtual environment is activated
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# Install Python packages
pip install -r requirements.txt

# This installs:
# - pytrends (Google Trends API)
# - PRAW (Reddit API)
# - sentence-transformers (ML embeddings)
# - FAISS (vector similarity search)
# - torch (PyTorch for ML)
# - anthropic (Claude API)
# - requests (HTTP library)
```

**Installation Time:** 5-15 minutes (downloading ML models is slow)

**Verify:**
```bash
pip list | grep -E "torch|sentence-transformers|faiss|anthropic"
python -c "import torch; print(f'PyTorch version: {torch.__version__}')"
```

---

## API Key Configuration

### 1. Create Configuration File

Create `config/api_keys.yaml` in project root:

```yaml
# API Keys Configuration
# Never commit this file to version control!

# Claude API (Anthropic)
claude:
  api_key: your_anthropic_api_key_here
  model: claude-3-haiku-20240307
  max_tokens: 1000

# Google Trends (no API key needed)
google_trends:
  enabled: true
  rate_limit: 100  # requests per hour

# Reddit API (PRAW)
reddit:
  client_id: your_reddit_client_id
  client_secret: your_reddit_client_secret
  user_agent: "TrendWeaver/1.0 (by your_reddit_username)"

# NewsAPI
news_api:
  api_key: your_newsapi_key_here
  base_url: "https://newsapi.org/v2"

# Google Play Store
google_play:
  service_account_json: "./credentials/google-play-service.json"
  package_name: "com.example.trendweaver"

# Amazon Appstore
amazon_appstore:
  api_key: your_amazon_api_key
  shared_secret: your_amazon_shared_secret

# SDXL Image Generation
sdxl:
  provider: "comfyui"  # or "huggingface"
  api_url: "http://localhost:8188"  # ComfyUI endpoint
  or_api_key: "huggingface_api_key"  # If using HuggingFace

# Database
database:
  type: "sqlite"
  path: "./data/trendweaver.db"
```

### 2. Obtain API Keys

#### Claude API (Required)

1. Go to [Anthropic Console](https://console.anthropic.com)
2. Sign up or log in
3. Navigate to API Keys
4. Create new API key
5. Copy key to `config/api_keys.yaml`

#### Reddit API (Recommended)

1. Go to [Reddit App Registration](https://www.reddit.com/prefs/apps)
2. Click "Create App"
3. Fill in:
   - **Name:** "TrendWeaver"
   - **Type:** "script"
   - **Redirect URI:** "http://localhost:8000"
4. Copy credentials to config file

#### NewsAPI (Optional)

1. Go to [NewsAPI.org](https://newsapi.org)
2. Sign up for free tier
3. Copy API key to config file

#### Google Play Store (For Publishing)

1. Go to [Google Play Console](https://play.google.com/console)
2. Create project
3. Download service account JSON
4. Save to `credentials/google-play-service.json`
5. Reference in config file

### 3. Add to .gitignore

Ensure sensitive files aren't committed:

```bash
# Add to .gitignore if not already present
echo "config/api_keys.yaml" >> .gitignore
echo "credentials/" >> .gitignore
```

---

## Database Initialization

### 1. Generate Database Schema

```bash
npm run db:generate
```

This creates Drizzle migration files based on schema definitions.

### 2. Run Database Migrations

```bash
npm run db:migrate
```

This creates SQLite database and initializes schema:

```
data/trendweaver.db (created)
├── trends (table)
├── intersections (table)
├── apps (table)
├── distributions (table)
└── logs (table)
```

### 3. Verify Database

```bash
# Use Drizzle Studio for GUI
npm run db:studio

# Opens web interface at http://localhost:3000
# You can browse tables, add/edit records
```

---

## ML Model Download

### 1. Sentence Transformer Model

Download embeddings model (~450 MB):

```python
# Run from project root with activated Python environment
python -c "from sentence_transformers import SentenceTransformer; model = SentenceTransformer('all-MiniLM-L6-v2'); print('Model loaded successfully')"
```

Model is cached in: `~/.cache/huggingface/hub/`

### 2. FAISS Index

FAISS is automatically built during first trend intersection detection.

### 3. Verify Models Loaded

```bash
# Activate Python environment
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

python
```

```python
# In Python REPL
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
sentence = "AI-powered app generation"
embedding = model.encode(sentence)
print(f"Embedding shape: {embedding.shape}")  # Should print (384,)
print("✓ Model working correctly")
```

---

## Development Environment

### 1. Environment Variables

Create `.env.local` file in project root:

```bash
# Create file
echo "NODE_ENV=development" > .env.local
echo "VITE_API_URL=http://localhost:5173" >> .env.local
```

### 2. Start Development Server

**Terminal 1 - TypeScript Compiler (Watch Mode)**

```bash
npm run dev:main
```

**Terminal 2 - React Development Server (Vite)**

```bash
npm run dev:renderer
```

**Terminal 3 - Electron App**

```bash
npm run dev:electron
```

Or run all simultaneously:

```bash
npm run dev
```

This runs all three commands in parallel using `concurrently`.

**Expected Output:**

```
[1] > trendweaver@1.0.0 dev:main
[1] $ tsc -w -p tsconfig.main.json
[1] 3:45 PM - Starting compilation in watch mode...

[2] > trendweaver@1.0.0 dev:renderer
[2] $ vite
[2] VITE v5.0.0  ready in XXX ms
[2] ➜  Local:   http://localhost:5173/

[3] > trendweaver@1.0.0 dev:electron
[3] waiting for dist/main/index.js...
[3] [28200:1223/...] Starting Electron app...
```

### 3. Hot Reload

- **React code changes:** Automatically hot-reload in Electron window
- **TypeScript changes:** Recompile automatically
- **Electron main process changes:** Requires manual restart

---

## Verification

### 1. Verify Node Modules

```bash
# Check critical packages installed
npm list electron react typescript

# Should output version numbers for each package
```

### 2. Verify Python Environment

```bash
# Activate Python environment
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# Verify key packages
pip list | grep -E "torch|sentence-transformers|FAISS|anthropic"
```

### 3. Verify Database

```bash
npm run db:studio

# Navigate to http://localhost:3000 in browser
# You should see database tables
```

### 4. Verify API Keys

```bash
# Test Claude API
python
```

```python
import os
from anthropic import Anthropic

# Load API key from environment (you'll need to set this)
api_key = "your_key_here"
client = Anthropic(api_key=api_key)

response = client.messages.create(
    model="claude-3-haiku-20240307",
    max_tokens=100,
    messages=[
        {"role": "user", "content": "Say 'TrendWeaver installation successful'"}
    ]
)

print(response.content[0].text)
```

### 5. Test TypeScript Compilation

```bash
npm run typecheck

# Should output: "No errors"
```

### 6. Run Tests

```bash
npm test

# Should run test suite and report results
```

---

## Troubleshooting

### Node.js Issues

#### Error: "npm: command not found"

**Solution:** Node.js not in PATH. Restart terminal or reinstall Node.js.

```powershell
# Windows - Check PATH
echo $env:PATH | Select-String "nodejs"

# If missing, reinstall Node.js and check "Add to PATH"
```

#### Error: "ERR! ERESOLVE unable to resolve dependency tree"

**Solution:** Delete node_modules and package-lock.json, then reinstall:

```bash
rm -rf node_modules package-lock.json
npm install
```

---

### Python Issues

#### Error: "python: command not found" (macOS/Linux)

**Solution:** Use `python3` instead or create alias:

```bash
# Use python3 explicitly
python3 --version

# Or create alias in ~/.bashrc or ~/.zshrc
alias python=python3
source ~/.bashrc
```

#### Error: "ModuleNotFoundError" for dependencies

**Solution:** Ensure virtual environment is activated:

```bash
# Activate venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# Then install
pip install -r requirements.txt
```

#### Error: "torch" requires CUDA compatibility

**Solution:** CPU-only version is installed by default. If you need GPU:

```bash
# Deactivate current environment
deactivate

# Create new environment
python3 -m venv .venv_gpu

# Activate and install GPU version
source .venv_gpu/bin/activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

---

### Android SDK Issues

#### Error: "ANDROID_SDK_ROOT not set"

**Solution:** Set environment variable:

```powershell
# Windows
[Environment]::SetEnvironmentVariable("ANDROID_SDK_ROOT", "C:\Users\YourUsername\AppData\Local\Android\Sdk", "User")

# macOS/Linux - Add to ~/.zshrc or ~/.bashrc
export ANDROID_SDK_ROOT=~/Library/Android/sdk
```

Then restart terminal and verify:

```bash
echo $ANDROID_SDK_ROOT
ls $ANDROID_SDK_ROOT
```

#### Error: "gradle: command not found"

**Solution:** Gradle is bundled. Use gradlew instead:

```bash
# Windows
gradlew.bat build

# macOS/Linux
./gradlew build
```

---

### Database Issues

#### Error: "Database not initialized"

**Solution:** Run migrations first:

```bash
npm run db:generate
npm run db:migrate
```

#### Error: "database is locked"

**Solution:** Close other connections (including db:studio), then:

```bash
# Delete database and reinitialize
rm data/trendweaver.db
npm run db:migrate
```

---

### Development Server Issues

#### Error: "Port 5173 already in use"

**Solution:** Change port in `vite.config.ts`:

```typescript
export default defineConfig({
  server: {
    port: 5174,  // Change to different port
  },
});
```

Or kill process using port:

```powershell
# Windows
netstat -ano | findstr :5173
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :5173
kill -9 <PID>
```

#### Error: "Electron fails to start"

**Solution:**

1. Ensure TypeScript compilation completed:
   ```bash
   npm run build:main
   ```

2. Check dist/main/index.js exists

3. Try clearing Electron cache:
   ```bash
   rm -rf %APPDATA%\Electron  # Windows
   rm -rf ~/Library/Caches/Electron  # macOS
   ```

---

### API Key Issues

#### Error: "Invalid API key" (Claude)

**Solution:**
1. Verify key format starts with `sk-ant-`
2. Check no extra spaces in config file
3. Ensure key not expired in Anthropic console
4. Test in Python:

```python
from anthropic import Anthropic
client = Anthropic(api_key="your_key")
response = client.messages.create(
    model="claude-3-haiku-20240307",
    max_tokens=10,
    messages=[{"role": "user", "content": "test"}]
)
print("✓ API key valid")
```

#### Error: "Rate limit exceeded"

**Solution:** Implement exponential backoff (already included in services):

```typescript
// Services automatically retry with backoff
// Default: 3 retries, 1s initial delay
```

---

## Next Steps

After successful installation:

1. **Read Documentation:**
   - [Architecture Guide](../architecture.md)
   - [API Documentation](../api/)

2. **Run Tests:**
   ```bash
   npm test
   npm run test:coverage
   ```

3. **Start Development:**
   ```bash
   npm run dev
   ```

4. **Create First Trend Analysis:**
   - Open Electron app
   - Navigate to "Trends" dashboard
   - Click "Fetch Trends"

5. **Review Code Structure:**
   - `src/main/` — Electron main process
   - `src/renderer/` — React UI
   - `src/prediction/` — Python prediction engine

---

## Getting Help

- **Documentation:** See `docs/` directory
- **Issues:** Check GitHub Issues for known problems
- **Community:** Join our Discord/Slack (if available)
- **Logs:** Check `data/logs/` for error details

---

## Quick Reference

### Common Commands

```bash
# Development
npm run dev              # Start all servers
npm run dev:main        # TypeScript watch
npm run dev:renderer    # React development
npm run dev:electron    # Electron app

# Building
npm run build           # Build all
npm run build:main      # Compile TypeScript
npm run build:renderer  # Build React bundle

# Database
npm run db:generate     # Generate migrations
npm run db:migrate      # Apply migrations
npm run db:studio       # Open GUI

# Testing
npm test                # Run tests once
npm run test:watch      # Watch mode
npm run test:coverage   # Coverage report

# Prediction Engine
npm run prediction:scan       # Fetch trends
npm run prediction:detect     # Detect intersections
npm run prediction:status     # Check engine status

# Packaging
npm run package         # Package for current OS
npm run package:win     # Windows package
npm run package:mac     # macOS package
npm run package:linux   # Linux package
```

### Environment Activation

```bash
# Python virtual environment
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

# Deactivate
deactivate
```

---

**Installation Complete!** Your TrendWeaver development environment is ready. Begin with the [Architecture Guide](../architecture.md) to understand the system design.
