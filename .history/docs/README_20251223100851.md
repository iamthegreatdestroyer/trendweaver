# TrendWeaver Documentation

Welcome to the TrendWeaver documentation. This guide covers everything you need to know about developing, configuring, and deploying the TrendWeaver application.

## Quick Navigation

| Section | Description |
|---------|-------------|
| [Getting Started](getting-started.md) | Installation, prerequisites, and first run |
| [Architecture](architecture.md) | System design, data flow, and component diagrams |
| [Configuration](configuration.md) | API keys, trend sources, and settings |
| [Deployment](deployment.md) | Build and deployment for all platforms |

## API Reference

| Module | Description |
|--------|-------------|
| [Prediction Engine](api/prediction-engine.md) | Python prediction engine API |
| [Electron IPC](api/electron-ipc.md) | IPC channels and message types |
| [TypeScript Services](api/services.md) | Main process service classes |

## Templates

| Guide | Description |
|-------|-------------|
| [Template System](templates/README.md) | How templates work |
| [Creating Templates](templates/creating-templates.md) | Guide for new Android templates |

## Contributing

| Document | Description |
|----------|-------------|
| [Contributing Guide](../CONTRIBUTING.md) | How to contribute to TrendWeaver |
| [Changelog](../CHANGELOG.md) | Version history and release notes |

---

## What is TrendWeaver?

TrendWeaver is an **AI-powered desktop application** that identifies emerging trends before market saturation and automatically generates production-ready Android applications. Using **Bloom filter-based probabilistic matching** and **multi-source trend aggregation**, it predicts profitable app opportunities with O(k) complexity instead of O(n²) brute-force approaches.

### Core Components

```
┌─────────────────────────────────────────────────────────────┐
│                    TrendWeaver Architecture                 │
├─────────────────────────────────────────────────────────────┤
│  Electron Desktop App (TypeScript/React)                    │
│     ↕ IPC + JSON-RPC                                        │
│  Prediction Engine (Python)                                 │
│     ↕ SQLite                                                │
│  Build Pipeline (Gradle/Android SDK)                        │
└─────────────────────────────────────────────────────────────┘
```

### Key Features

- **🔮 Predictive Intelligence** — Multi-source trend aggregation with Bloom filter matching
- **🏭 App Factory** — Template-based Android app generation
- **📦 Distribution** — Multi-channel publishing automation
- **🖥️ Desktop Experience** — Cross-platform Electron app with React UI

---

## Documentation Conventions

Throughout this documentation:

- `code blocks` indicate commands, code, or file paths
- **Bold text** highlights important concepts
- *Italic text* provides emphasis or introduces terms
- > Blockquotes provide tips or important notes

### File Path Conventions

- Windows: `C:\Users\username\trendweaver`
- macOS/Linux: `/Users/username/trendweaver` or `/home/username/trendweaver`

---

## Support

- **Issues**: [GitHub Issues](https://github.com/trendweaver/trendweaver/issues)
- **Discussions**: [GitHub Discussions](https://github.com/trendweaver/trendweaver/discussions)

---

*Last updated: December 2025*
