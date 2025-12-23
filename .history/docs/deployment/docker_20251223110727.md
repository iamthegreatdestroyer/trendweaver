# TrendWeaver Docker Deployment Guide

Complete Docker setup for containerizing TrendWeaver's Python prediction engine and orchestrating the full stack.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Python Engine Dockerfile](#python-engine-dockerfile)
4. [Electron App Dockerfile](#electron-app-dockerfile)
5. [docker-compose.yml](#docker-composeyml)
6. [Building Images](#building-images)
7. [Running Containers](#running-containers)
8. [Volume Management](#volume-management)
9. [Environment Configuration](#environment-configuration)
10. [Networking](#networking)
11. [Troubleshooting](#troubleshooting)

---

## Overview

The TrendWeaver Docker setup provides three main services:

1. **Python Prediction Engine** — Isolated container for ML inference
2. **Electron App** — Desktop application with X11/Wayland support
3. **SQLite Database** — Persistent volume for data storage

### Architecture

```
┌─────────────────────────────────────┐
│        Docker Host Network           │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐  │
│  │ trendweaver-app              │  │
│  │ (Electron Container)         │  │
│  │ Port: 5173 (Vite dev)        │  │
│  │ X11 socket: /tmp/.X11-unix   │  │
│  └──────────────────────────────┘  │
│              ▲                      │
│              │ IPC pipes            │
│              ▼                      │
│  ┌──────────────────────────────┐  │
│  │ trendweaver-engine           │  │
│  │ (Python Container)           │  │
│  │ Port: 8000 (JSON-RPC)        │  │
│  └──────────────────────────────┘  │
│              ▲                      │
│              │ Network              │
│              ▼                      │
│  ┌──────────────────────────────┐  │
│  │ SQLite Database Volume       │  │
│  │ /data/trendweaver.db         │  │
│  └──────────────────────────────┘  │
│                                     │
└─────────────────────────────────────┘
```

---

## Prerequisites

### System Requirements

| Component | Requirement |
|---|---|
| **Docker** | 20.10+ |
| **Docker Compose** | 2.0+ |
| **Disk Space** | 20 GB (Python models + dependencies) |
| **RAM** | 8 GB minimum (4 GB for engine, 4 GB for app) |
| **GPU** | Optional (CUDA 11.8+ for faster inference) |

### Installation

#### Docker Desktop (Windows/macOS)

1. Download [Docker Desktop](https://www.docker.com/products/docker-desktop)
2. Install and start Docker
3. Verify:

```bash
docker --version
docker-compose --version
```

#### Docker Engine (Linux)

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker.io docker-compose-plugin

# Start and enable
sudo systemctl start docker
sudo systemctl enable docker

# Verify
docker --version
docker compose version
```

---

## Python Engine Dockerfile

Create `Dockerfile.engine` for the prediction engine:

```dockerfile
# Dockerfile.engine
# TrendWeaver Python Prediction Engine

FROM python:3.11-slim

LABEL maintainer="TrendWeaver Team"
LABEL description="Python prediction engine for TrendWeaver"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libopenblas-dev \
    liblapack-dev \
    gfortran \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create application directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
# Note: FAISS installation may take 5-10 minutes
RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install gunicorn uvicorn python-multipart

# Copy application code
COPY src/prediction ./src/prediction
COPY src/shared ./src/shared

# Download ML models during build
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Create data directory
RUN mkdir -p /data

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose port
EXPOSE 8000

# Run prediction engine
CMD ["python", "-m", "src.prediction.main", "--server"]
```

**Key Features:**

- **Multi-stage considerations:** Uses `python:3.11-slim` (lighter than `python:3.11`)
- **Model preloading:** Downloads models during build to avoid download during startup
- **Health checks:** Enables Docker to monitor container health
- **Volume mounts:** `/data` directory for persistent storage

### Build Arguments

```dockerfile
# Add build arguments for flexibility
ARG MODEL_NAME=all-MiniLM-L6-v2
ARG PYTHON_VERSION=3.11

# Use in RUN command
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('${MODEL_NAME}')"
```

---

## Electron App Dockerfile

Create `Dockerfile.app` for the Electron application:

```dockerfile
# Dockerfile.app
# TrendWeaver Electron Application

FROM node:18-alpine as builder

WORKDIR /app

# Install dependencies
COPY package.json package-lock.json ./
RUN npm ci

# Copy source
COPY src ./src
COPY tsconfig.json tsconfig.main.json vitest.config.ts ./
COPY electron-builder.yml ./

# Build TypeScript
RUN npm run build:main
RUN npm run build:renderer

# Runtime stage
FROM electronuserland/electron:18-base

LABEL maintainer="TrendWeaver Team"
LABEL description="TrendWeaver Electron Application"

WORKDIR /app

# Install system dependencies for X11 forwarding
RUN apt-get update && apt-get install -y --no-install-recommends \
    libxss1 \
    libgconf-2-4 \
    libnss3 \
    libxext6 \
    libasound2 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy built files
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./
COPY --from=builder /app/electron-builder.yml ./

# Create data directory
RUN mkdir -p /data

# Expose dev server port
EXPOSE 5173

# Set display for headless operation
ENV DISPLAY=:0
ENV QT_QPA_PLATFORM=offscreen

# Start Electron in dev mode
CMD ["npm", "run", "dev:electron"]
```

---

## docker-compose.yml

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  # Python Prediction Engine
  engine:
    build:
      context: .
      dockerfile: Dockerfile.engine
    container_name: trendweaver-engine
    ports:
      - "8000:8000"
    environment:
      # Python configuration
      PYTHONUNBUFFERED: "1"
      PYTHONDONTWRITEBYTECODE: "1"
      
      # API Keys (from .env file)
      CLAUDE_API_KEY: ${CLAUDE_API_KEY}
      REDDIT_CLIENT_ID: ${REDDIT_CLIENT_ID}
      REDDIT_CLIENT_SECRET: ${REDDIT_CLIENT_SECRET}
      NEWSAPI_KEY: ${NEWSAPI_KEY}
      
      # Database
      DATABASE_URL: sqlite:////data/trendweaver.db
      
      # Logging
      LOG_LEVEL: ${LOG_LEVEL:-info}
      LOG_FORMAT: json
    
    volumes:
      # Persistent data directory
      - trendweaver-data:/data
      
      # Optional: Source code volume for development
      - ./src/prediction:/app/src/prediction:ro
      - ./src/shared:/app/src/shared:ro
    
    networks:
      - trendweaver-net
    
    restart: unless-stopped
    
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    
    depends_on:
      - db
  
  # Electron Application
  app:
    build:
      context: .
      dockerfile: Dockerfile.app
    container_name: trendweaver-app
    ports:
      - "5173:5173"  # Vite dev server
      - "3000:3000"  # Database studio
    
    environment:
      NODE_ENV: ${NODE_ENV:-development}
      VITE_API_URL: http://localhost:5173
      DISPLAY: ${DISPLAY:-:0}  # X11 display
    
    volumes:
      # Persistent data
      - trendweaver-data:/data
      
      # X11 socket for GUI
      - /tmp/.X11-unix:/tmp/.X11-unix:rw
      - ~/.Xauthority:/root/.Xauthority:ro
      
      # Source code for hot reload
      - ./src:/app/src:ro
      - ./package.json:/app/package.json:ro
    
    networks:
      - trendweaver-net
    
    environment:
      # Pass prediction engine URL
      REACT_APP_ENGINE_URL: http://engine:8000
    
    depends_on:
      - engine
    
    restart: unless-stopped
    
    # Healthcheck for Vite server
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5173"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s
  
  # SQLite Database Volume Manager
  db:
    image: alpine:latest
    container_name: trendweaver-db
    
    volumes:
      - trendweaver-data:/data
    
    networks:
      - trendweaver-net
    
    command: /bin/sh -c "mkdir -p /data && chmod 777 /data"
    
    restart: no

volumes:
  trendweaver-data:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ${DATA_DIR:-./data}

networks:
  trendweaver-net:
    driver: bridge
```

---

## Building Images

### Build All Images

```bash
# Build engine and app images
docker-compose build

# Show build progress
docker-compose build --progress=plain

# Build specific service
docker-compose build engine
docker-compose build app
```

### Build with Custom Arguments

Create `.env` file:

```bash
# .env
CLAUDE_API_KEY=sk-ant-xxxxx
REDDIT_CLIENT_ID=xxxxx
REDDIT_CLIENT_SECRET=xxxxx
NEWSAPI_KEY=xxxxx
LOG_LEVEL=info
NODE_ENV=development
DATA_DIR=./data
DISPLAY=:0
```

---

## Running Containers

### Start All Services

```bash
# Start in foreground (see logs)
docker-compose up

# Start in background
docker-compose up -d

# Start specific service
docker-compose up engine
docker-compose up app
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f engine
docker-compose logs -f app

# Last 100 lines
docker-compose logs --tail=100
```

### Stop Services

```bash
# Stop all
docker-compose stop

# Stop specific service
docker-compose stop engine

# Stop and remove containers
docker-compose down

# Down with volume deletion
docker-compose down -v
```

### Execute Commands in Container

```bash
# Run Python command
docker-compose exec engine python -c "import torch; print(torch.__version__)"

# Run shell
docker-compose exec engine /bin/sh

# Run npm command
docker-compose exec app npm list electron
```

---

## Volume Management

### Data Persistence

```yaml
volumes:
  trendweaver-data:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ./data  # Host directory
```

### Directory Structure

```
./data/
├── trendweaver.db        # SQLite database
├── logs/                 # Application logs
│   ├── app.log
│   └── engine.log
├── models/               # ML models cache
│   └── sentence-transformers/
├── builds/               # APK/AAB outputs
└── temp/                 # Temporary files
```

### Backup Data

```bash
# Backup database
docker-compose exec -T db sh -c "cp /data/trendweaver.db /data/trendweaver.db.backup"

# Or from host
cp data/trendweaver.db data/trendweaver.db.backup

# Restore
docker-compose exec -T db sh -c "cp /data/trendweaver.db.backup /data/trendweaver.db"
```

### Named Volumes

Use named volumes for better management:

```yaml
volumes:
  trendweaver-data:  # Named volume (managed by Docker)
  trendweaver-logs:
```

```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect trendweaver_trendweaver-data

# Remove unused volumes
docker volume prune
```

---

## Environment Configuration

### Environment Variables

Create `.env` file in project root:

```bash
# Application
NODE_ENV=development
LOG_LEVEL=info

# Python Prediction Engine
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1

# API Keys
CLAUDE_API_KEY=sk-ant-xxxxx...xxxxx
REDDIT_CLIENT_ID=client_id_here
REDDIT_CLIENT_SECRET=secret_here
NEWSAPI_KEY=newsapi_key_here

# Database
DATABASE_URL=sqlite:////data/trendweaver.db

# Directories
DATA_DIR=./data

# Display (for GUI on Linux)
DISPLAY=:0
```

### Load Environment Variables

Docker Compose automatically loads `.env` file.

### Environment File Per Environment

```bash
# development environment
.env.dev

# production environment
.env.prod
```

```bash
# Use specific env file
docker-compose --env-file .env.prod up
```

---

## Networking

### Network Configuration

Services communicate via bridge network `trendweaver-net`:

```yaml
networks:
  trendweaver-net:
    driver: bridge
```

### Service-to-Service Communication

```typescript
// Electron app talks to Python engine
const engineUrl = 'http://engine:8000';  // DNS resolution

// Python engine connects to database
const dbPath = 'sqlite:////data/trendweaver.db';
```

### Port Mapping

| Service | Container Port | Host Port | Purpose |
|---|---|---|---|
| **engine** | 8000 | 8000 | JSON-RPC API |
| **app** | 5173 | 5173 | Vite dev server |
| **app** | 3000 | 3000 | DB studio |

### Expose Services Externally

If running on remote server:

```yaml
services:
  engine:
    ports:
      - "0.0.0.0:8000:8000"  # Listen on all interfaces
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs engine
docker-compose logs app

# Inspect container
docker-compose exec engine env
docker-compose exec engine ps aux

# Rebuild image
docker-compose build --no-cache engine
```

### Out of Memory

```bash
# Check resource usage
docker stats

# Limit resource usage
docker-compose up --memory=4g
```

### Database Locked

```bash
# Remove container and volume
docker-compose down -v

# Reinitialize
docker-compose up
```

### X11 Display Issues (Linux)

```bash
# Check DISPLAY variable
echo $DISPLAY  # Should output :0 or :1

# Allow Docker access to X11
xhost +local:

# Or more restrictive
xhost +local:docker
```

### Network Connectivity Issues

```bash
# Inspect network
docker network inspect trendweaver_trendweaver-net

# Test connectivity between containers
docker-compose exec engine curl http://app:5173

# Check DNS resolution
docker-compose exec engine nslookup engine
```

### Python Module Import Errors

```bash
# Rebuild with fresh dependencies
docker-compose build --no-cache engine

# Verify installation in container
docker-compose exec engine pip list | grep -E "torch|faiss|anthropic"
```

### GPU Support (Optional)

```yaml
services:
  engine:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

```bash
# Verify GPU access
docker-compose exec engine python -c "import torch; print(torch.cuda.is_available())"
```

---

## Production Deployment

### Security Considerations

1. **Use environment files** for sensitive data
2. **Don't commit** `.env` to git
3. **Use secrets management** (Docker Secrets, Vault)
4. **Enable network restrictions** between services
5. **Run containers as non-root** user

### Multi-Stage Build

Optimize image size:

```dockerfile
FROM python:3.11 as builder
# Build dependencies
RUN pip install --user -r requirements.txt

FROM python:3.11-slim
# Copy only necessary files
COPY --from=builder /root/.local /root/.local
```

### Docker Swarm Deployment

```yaml
version: '3.8'

services:
  engine:
    image: registry.example.com/trendweaver-engine:latest
    deploy:
      replicas: 2  # Run 2 instances
      resources:
        limits:
          cpus: '2'
          memory: 4G
```

### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: trendweaver-engine
spec:
  replicas: 2
  template:
    spec:
      containers:
      - name: engine
        image: registry.example.com/trendweaver-engine:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
```

---

## Summary

Docker deployment provides:

- **Isolation:** Each service runs in isolated container
- **Reproducibility:** Same environment across machines
- **Scalability:** Easy to scale services independently
- **Persistence:** Volumes maintain data across restarts
- **Networking:** Automatic service discovery

For production deployments, consider orchestration platforms like Docker Swarm or Kubernetes.
