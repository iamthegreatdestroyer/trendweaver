# TrendWeaver Model Management System

Production-grade ML model downloading, caching, and verification for TrendWeaver's prediction engine.

## Overview

The model management system handles:
- **Automated downloading** of sentence-transformers embeddings (~100MB)
- **Checksum verification** (SHA256) for data integrity
- **Cross-platform caching** (~/.trendweaver/models/)
- **Network resilience** with automatic retry and exponential backoff
- **Comprehensive logging** to ~/.trendweaver/logs/
- **CI/CD integration** with GitHub Actions model caching

## Quick Start

### Automatic (Recommended)

Models are automatically downloaded during `npm install`:

```bash
npm install
# Models download automatically via postinstall hook
```

### Manual Download

Download models explicitly:

```bash
npm run download:models
```

### Verify Models

Check that all models are properly cached and functional:

```bash
npm run verify:models
```

Export verification results as JSON:

```bash
npm run verify:models:json
```

## Scripts

### download_models.py

Main model downloader with retry logic and progress tracking.

**Usage:**

```bash
python scripts/download_models.py [OPTIONS]

Options:
  --cache DIR              Custom cache directory (default: ~/.trendweaver/models/)
  --skip-verification     Skip SHA256 checksum verification
  --force                 Force re-download all models
  --verbose               Enable detailed logging
  -h, --help              Show help message
```

**Examples:**

```bash
# Download all models
python scripts/download_models.py

# Custom cache location
python scripts/download_models.py --cache /mnt/models

# Force re-download despite existing cache
python scripts/download_models.py --force

# Development: skip checksum verification
python scripts/download_models.py --skip-verification --verbose
```

**Features:**

- ✅ Progress bars for download tracking
- ✅ Automatic retry with exponential backoff (up to 5 attempts)
- ✅ Network timeout handling (30s default)
- ✅ SHA256 checksum verification
- ✅ Structured logging to ~/.trendweaver/logs/model_download.log
- ✅ JSON results export for CI/CD integration
- ✅ Cross-platform (Windows, macOS, Linux)

**Output:**

```
Progress: |████████████████████████░░| 87.3% (78.5/90.0 MB)
...
Download Summary
================================================================
Successful: 2
Failed:     0
Skipped:    0
Cache dir:  ~/.trendweaver/models/
```

### verify_models.py

Model integrity verification and functionality testing.

**Usage:**

```bash
python scripts/verify_models.py [OPTIONS]

Options:
  --cache DIR              Custom cache directory
  --json                   Export results as JSON
  --json-output FILE       JSON output file path
  --verbose               Enable detailed logging
  -h, --help              Show help message
```

**Examples:**

```bash
# Verify all models
python scripts/verify_models.py

# Export JSON report
python scripts/verify_models.py --json

# Custom output location
python scripts/verify_models.py --json --json-output /tmp/report.json

# Verbose output with debug info
python scripts/verify_models.py --verbose
```

**Checks Performed:**

1. **File Existence** - Models are present in cache
2. **Checksum Verification** - SHA256 hash matches expected value
3. **Model Loading** - Models can be instantiated and used
4. **File Integrity** - Cache directory structure is valid

**Output:**

```
Verifying models in: ~/.trendweaver/models
======================================================================

Verifying: sentence-transformers
Description: Sentence Transformers embedding model
  ✓ Directory exists: ~/.trendweaver/models/sentence-transformers
  ✓ Checksum verified: 8b3dd21e99...
  ✓ Model loads successfully

Verification Summary
======================================================================
  ✓ OK: 2
  ✗ FAILED: 0
```

**Exit Codes:**

- `0` - All models valid
- `1` - One or more models missing/invalid
- `2` - Configuration error

## Cache Directory Structure

```
~/.trendweaver/
├── models/
│   ├── sentence-transformers/
│   │   ├── all-MiniLM-L6-v2/
│   │   │   ├── pytorch_model.bin
│   │   │   ├── config.json
│   │   │   ├── tokenizer_config.json
│   │   │   └── ...
│   │   └── metadata.json
│   └── faiss/
│       └── (pip-installed, not in cache)
└── logs/
    ├── model_download.log
    ├── download_results.json
    └── verify_results.json
```

## Environment Variables

Optional configuration via environment variables:

```bash
# Custom cache directory (overrides default)
export TRENDWEAVER_MODELS_CACHE=/custom/path/models

# Skip checksum verification (development only)
export TRENDWEAVER_SKIP_VERIFICATION=1

# Enable debug logging
export TRENDWEAVER_DEBUG=1

# Custom log directory
export TRENDWEAVER_LOG_DIR=/custom/path/logs
```

## Package.json Scripts

All model-related npm scripts are integrated:

```json
"scripts": {
  "postinstall": "python scripts/download_models.py",
  "download:models": "python scripts/download_models.py",
  "download:models:force": "python scripts/download_models.py --force",
  "download:models:skip-verification": "python scripts/download_models.py --skip-verification",
  "verify:models": "python scripts/verify_models.py",
  "verify:models:json": "python scripts/verify_models.py --json",
  "package": "npm run verify:models && npm run build && electron-builder"
}
```

**Skip Models During Install:**

To skip automatic model download (e.g., in CI with pre-cached models):

```bash
npm install --ignore-scripts
# Then manually download:
npm run download:models
```

Or set environment variable:

```bash
SKIP_MODEL_DOWNLOAD=1 npm install
```

## CI/CD Integration

### GitHub Actions Workflows

#### build-and-test.yml

**Features:**

- ✅ Multi-platform testing (Ubuntu, Windows, macOS)
- ✅ Multi-version testing (Node 18/20, Python 3.11/3.12)
- ✅ Automatic model caching (persistence across runs)
- ✅ Skip download if cache hits
- ✅ Upload verification reports
- ✅ Pre-download models for release builds

**Usage:**

```bash
# Automatically triggered on:
# - Push to main/develop
# - Pull requests to main/develop
# - Manual workflow_dispatch
```

**Environment:**

```yaml
CACHE_DIR: ~/.trendweaver/models
LOG_DIR: ~/.trendweaver/logs
```

**Cache Key:**

```yaml
key: trendweaver-models-${{ runner.os }}-${{ hashFiles('scripts/download_models.py') }}
```

Automatic invalidation when download script changes.

#### model-cache.yml

**Features:**

- ✅ Weekly integrity verification (Sunday 2 AM UTC)
- ✅ Manual cache refresh workflow
- ✅ Cross-platform cache management
- ✅ Automated reporting
- ✅ PR comments with verification status

**Triggers:**

```yaml
# Weekly schedule
schedule:
  - cron: '0 2 * * 0'

# Manual workflow_dispatch with action selection
workflow_dispatch:
  inputs:
    action:
      type: choice
      options: [verify, refresh, cleanup]
```

**Example Usage:**

1. **Verify Cache** (automatic weekly or manual):
   ```
   Actions → Model Cache Management → Run workflow → verify
   ```

2. **Refresh Cache** (force re-download all platforms):
   ```
   Actions → Model Cache Management → Run workflow → refresh
   ```

3. **Cleanup** (remove old cache entries):
   ```
   Actions → Model Cache Management → Run workflow → cleanup
   ```

## Troubleshooting

### Models Won't Download

**Issue:** Network timeout or connection refused

**Solution:**

1. Check internet connectivity:
   ```bash
   python -c "import urllib.request; urllib.request.urlopen('https://google.com')"
   ```

2. Force re-download with verbose logging:
   ```bash
   python scripts/download_models.py --force --verbose
   ```

3. Check log file:
   ```bash
   cat ~/.trendweaver/logs/model_download.log
   ```

### Checksum Mismatch

**Issue:** Downloaded file doesn't match expected hash

**Solution:**

1. Delete corrupted file:
   ```bash
   rm ~/.trendweaver/models/*/pytorch_model.bin
   ```

2. Re-download:
   ```bash
   python scripts/download_models.py --force
   ```

3. Verify:
   ```bash
   python scripts/verify_models.py
   ```

### Disk Space Issues

**Issue:** Not enough disk space for models

**Solution:**

- Models require ~150MB total
- Check available space:
  ```bash
  df -h ~/.trendweaver/
  ```
- Use custom cache location:
  ```bash
  python scripts/download_models.py --cache /mnt/large-disk/models
  ```

### Permission Denied

**Issue:** Cannot write to cache directory

**Solution:**

```bash
# Fix permissions
chmod 755 ~/.trendweaver/models
chmod 755 ~/.trendweaver/logs

# Or use custom location with correct permissions
mkdir -p /tmp/trendweaver-models
python scripts/download_models.py --cache /tmp/trendweaver-models
```

### Python Version Incompatibility

**Issue:** Script fails with Python 3.9 or earlier

**Solution:**

- Requires Python 3.10+
- Verify version:
  ```bash
  python --version
  ```
- Update Python or use venv:
  ```bash
  python3.11 -m venv venv
  source venv/bin/activate
  python scripts/download_models.py
  ```

## Development

### Adding New Models

Edit `MODELS` dictionary in both scripts:

**download_models.py:**

```python
MODELS = {
    'new-model': {
        'url': 'https://...',
        'sha256': 'abc123...',
        'size_mb': 100,
        'description': 'New model description'
    }
}
```

**verify_models.py:**

```python
MODELS = {
    'new-model': {
        'path': 'new-model',
        'sha256': 'abc123...',
        'test_func': 'test_new_model',
        'description': 'New model description'
    }
}
```

Add test function:

```python
def test_new_model(self) -> None:
    """Test new model loading."""
    from my_library import load_model
    
    model_path = self.cache_dir / 'new-model' / 'model.bin'
    model = load_model(str(model_path))
    result = model.predict(['test'])
    
    if not result:
        raise ValueError("Model prediction failed")
```

### Testing

```bash
# Run with test models (small cache)
python scripts/download_models.py --cache /tmp/test-models --verbose

# Verify integrity
python scripts/verify_models.py --cache /tmp/test-models --json

# Check logs
cat ~/.trendweaver/logs/model_download.log
```

### Updating Model URLs

1. Update `MODELS['url']` in download_models.py
2. Update SHA256 hash:
   ```bash
   sha256sum downloaded_file
   ```
3. Update `size_mb` estimate
4. Run tests to verify

## Performance Characteristics

### Download Performance

| Network    | Model Size | Time     | Speed    |
| ---------- | ---------- | -------- | -------- |
| 100Mbps    | ~100MB     | 8-10s    | 10MB/s   |
| 50Mbps     | ~100MB     | 16-20s   | 5MB/s    |
| 10Mbps     | ~100MB     | 80-100s  | 1MB/s    |
| Slow 3G    | ~100MB     | 300-600s | 0.2MB/s  |

### Caching Benefits

- **First install:** ~20-30 seconds download + verification
- **Subsequent installs:** 0 seconds (cache hit)
- **Cache hit rate in CI:** 95%+ (invalidated only when script changes)

### Verification Performance

- **File existence check:** <1ms
- **SHA256 verification (100MB):** ~500ms
- **Model loading test:** ~2-3s
- **Total:** ~3-4 seconds

## Security Considerations

### Checksum Verification

All downloads are verified with SHA256:

```python
actual_hash = hashlib.sha256(file).hexdigest()
if actual_hash != expected_hash:
    raise IntegrityError("Checksum mismatch")
```

### Network Security

- HTTPS only for downloads
- User-Agent header included
- Timeout protection (30s default)
- Network error recovery with backoff

### File Permissions

Cache directory: `0755` (user read/write/execute)
Cached files: `0644` (user read/write)

Set restrictively if needed:

```bash
chmod 700 ~/.trendweaver
chmod 700 ~/.trendweaver/models
```

## Monitoring

### Logs

View download logs:

```bash
tail -f ~/.trendweaver/logs/model_download.log
```

View verification logs:

```bash
cat ~/.trendweaver/logs/verify_results.json | jq .
```

### Metrics

Export download metrics:

```bash
cat ~/.trendweaver/logs/download_results.json | jq '.successful, .failed, .skipped'
```

## License

© 2025 TrendWeaver. All rights reserved.

---

**Last Updated:** December 2025  
**Version:** 1.0.0  
**Status:** Production Ready
