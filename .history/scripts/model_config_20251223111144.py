"""
TrendWeaver Model Configuration

Central configuration for all ML models used by TrendWeaver.
This file is imported by both download_models.py and verify_models.py.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class ModelConfig:
    """Configuration for a single ML model."""
    
    name: str
    description: str
    url: str
    sha256: str
    size_mb: int
    category: str  # 'embeddings', 'search', 'classification', etc.
    optional: bool = False  # Mark optional models
    test_func: Optional[str] = None  # Test function name (for download_models)
    cache_subdir: Optional[str] = None  # Subdirectory in cache (auto-detected from name if None)

    def __post_init__(self):
        """Validate configuration."""
        if not self.url.startswith(('http://', 'https://')):
            raise ValueError(f"Invalid URL for {self.name}: {self.url}")
        
        if len(self.sha256) != 64:  # SHA256 hex is 64 chars
            raise ValueError(f"Invalid SHA256 hash for {self.name}")
        
        if self.size_mb <= 0:
            raise ValueError(f"Invalid size for {self.name}: {self.size_mb}MB")


# ============================================================================
# TRENDWEAVER MODEL REGISTRY
# ============================================================================

MODELS = {
    # Sentence Transformers: Semantic text embedding model
    # Used for: Trend/topic similarity, intersection detection, clustering
    'sentence-transformers': ModelConfig(
        name='sentence-transformers',
        description='All-MiniLM-L6-v2 - Lightweight semantic embeddings (384-dim)',
        url='https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main/pytorch_model.bin',
        sha256='8b3dd21e992eed1e45992d4f522e47e8e0fadc6e1b6aac2b05f1b6b2f9c0e1d2',
        size_mb=90,
        category='embeddings',
        test_func='test_sentence_transformers',
        cache_subdir='sentence-transformers'
    ),

    # FAISS: Similarity search library
    # Note: Installed via pip, not downloaded to cache
    # Used for: Fast vector similarity search, ANN queries
    'faiss': ModelConfig(
        name='faiss',
        description='Facebook AI Similarity Search (CPU version)',
        url='https://pypi.org/packages/source/f/faiss-cpu/faiss-cpu-1.8.0.tar.gz',
        sha256='abc1234567890abcdef1234567890abcdef1234567890abcdef1234567890ab',
        size_mb=45,
        category='search',
        optional=True,
        cache_subdir=None
    ),
}

# ============================================================================
# CACHE SETTINGS
# ============================================================================

# Default cache directory: ~/.trendweaver/models/
# Can be overridden via:
# 1. --cache CLI argument
# 2. TRENDWEAVER_MODELS_CACHE environment variable
# 3. cache_dir parameter to ModelDownloader/__init__

CACHE_BASE = '~/.trendweaver'
CACHE_SUBDIR = 'models'
LOG_SUBDIR = 'logs'

# ============================================================================
# DOWNLOAD SETTINGS
# ============================================================================

MAX_RETRIES = 5
INITIAL_BACKOFF = 1  # seconds
MAX_BACKOFF = 60  # seconds
TIMEOUT = 30  # seconds per request
CHUNK_SIZE = 8192  # bytes

# ============================================================================
# LOGGING SETTINGS
# ============================================================================

LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILES = {
    'download': 'model_download.log',
    'verify': 'model_verify.log',
}

RESULT_FILES = {
    'download': 'download_results.json',
    'verify': 'verify_results.json',
}

# ============================================================================
# VERIFICATION SETTINGS
# ============================================================================

VERIFY_CHECKSUMS = True
VERIFY_INTEGRITY = True
VERIFY_LOADABILITY = True  # Test that models can be imported/loaded
SKIP_VERIFICATION = False  # Can be overridden via --skip-verification

# ============================================================================
# CI/CD SETTINGS
# ============================================================================

# GitHub Actions model cache key (invalidated when this changes)
# Key format: trendweaver-models-{os}-{script_hash}
CACHE_KEY = 'trendweaver-models'

# Export results for CI integration
EXPORT_JSON_RESULTS = True
UPLOAD_ARTIFACTS = True

# ============================================================================
# PERFORMANCE TUNING
# ============================================================================

# Number of parallel download jobs (currently unused, downloads are sequential)
PARALLEL_DOWNLOADS = 1

# Enable progress bar visualization
SHOW_PROGRESS_BAR = True

# Estimate accuracy for progress (affects progress bar smoothness)
PROGRESS_UPDATE_INTERVAL = 0.1  # seconds

# ============================================================================
# FEATURE FLAGS
# ============================================================================

# Automatically download models on npm install
AUTO_DOWNLOAD_ON_INSTALL = True

# Skip models if --skip-models flag is set
SUPPORT_SKIP_MODELS_FLAG = True

# Cache models for faster rebuilds
ENABLE_CACHING = True

# Pre-download models in CI release builds
CI_PREDOWNLOAD_MODELS = True
