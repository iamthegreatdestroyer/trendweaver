#!/usr/bin/env python3
"""
TrendWeaver postinstall hook for npm

This script is executed by npm install as the postinstall hook.
It handles model downloading with environment-aware behavior.
"""

import os
import sys
import subprocess
from pathlib import Path


def main():
    """Execute postinstall tasks."""
    
    # Check for skip flags
    skip_models = os.environ.get('SKIP_MODEL_DOWNLOAD', '').lower() in ('1', 'true', 'yes')
    
    if skip_models:
        print("ℹ Skipping model download (SKIP_MODEL_DOWNLOAD=1)")
        return 0
    
    # Check if we're in CI environment
    in_ci = os.environ.get('CI', '').lower() in ('1', 'true') or \
            os.environ.get('GITHUB_ACTIONS') == 'true' or \
            os.environ.get('GITLAB_CI') == 'true'
    
    # In CI, only download if cache was not hit
    if in_ci:
        cache_hit = os.environ.get('CACHE_HIT', 'false').lower() == 'true'
        if cache_hit:
            print("✓ Using cached models (cache hit)")
            return 0
        else:
            print("⬇ Downloading models (cache miss)...")
    else:
        print("⬇ Downloading ML models...")
    
    # Run download script
    script_path = Path(__file__).parent / 'download_models.py'
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            check=False,
            capture_output=False
        )
        
        if result.returncode != 0:
            print("✗ Model download failed")
            # Don't fail the entire npm install if models fail
            # (they might already be cached)
            return 0
        
        return 0
        
    except Exception as e:
        print(f"✗ Error running model download: {e}")
        return 0  # Don't fail npm install


if __name__ == '__main__':
    sys.exit(main())
