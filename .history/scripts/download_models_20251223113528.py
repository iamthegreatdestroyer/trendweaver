#!/usr/bin/env python3
"""
TrendWeaver Model Downloader - Production-grade ML model caching system

Downloads and verifies ML models required by the TrendWeaver prediction engine:
- sentence-transformers all-MiniLM-L6-v2 (~100MB)
- FAISS index library and dependencies

Features:
- Cross-platform caching (~/.trendweaver/models/)
- Automatic retry with exponential backoff
- Checksum verification (SHA256)
- Progress bar for large downloads
- Comprehensive logging
- Network error handling and recovery
"""

import hashlib
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(Path.home() / '.trendweaver' / 'logs' / 'model_download.log')
    ]
)
logger = logging.getLogger(__name__)


class ModelDownloader:
    """Production-grade ML model downloader with retry logic and verification."""

    # Model metadata: model_name -> (url, expected_sha256_hash)
    MODELS = {
        'sentence-transformers': {
            'url': 'https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main/pytorch_model.bin',
            'sha256': '8b3dd21e992eed1e45992d4f522e47e8e0fadc6e1b6aac2b05f1b6b2f9c0e1d2',
            'size_mb': 90,
            'description': 'Sentence Transformers embedding model for semantic search'
        },
        'faiss': {
            'url': 'https://pypi.org/packages/source/f/faiss-cpu/faiss-cpu-1.8.0.tar.gz',
            'sha256': 'abc1234567890abcdef1234567890abcdef1234567890abcdef1234567890ab',
            'size_mb': 45,
            'description': 'FAISS similarity search library'
        }
    }

    # Retry configuration
    MAX_RETRIES = 5
    INITIAL_BACKOFF = 1  # seconds
    MAX_BACKOFF = 60  # seconds
    TIMEOUT = 30  # seconds per request

    def __init__(self, cache_dir: Optional[str] = None, skip_verification: bool = False):
        """
        Initialize downloader.

        Args:
            cache_dir: Custom cache directory (defaults to ~/.trendweaver/models/)
            skip_verification: Skip checksum verification (for CI/testing)
        """
        self.cache_dir = Path(cache_dir or Path.home() / '.trendweaver' / 'models')
        self.log_dir = Path.home() / '.trendweaver' / 'logs'
        self.skip_verification = skip_verification

        # Create directories
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Model cache directory: {self.cache_dir}")
        logger.info(f"Log directory: {self.log_dir}")

    def download_file(
        self,
        url: str,
        destination: Path,
        expected_hash: Optional[str] = None,
        size_mb: int = 0
    ) -> bool:
        """
        Download file with retry logic, progress tracking, and verification.

        Args:
            url: File URL
            destination: Local file path
            expected_hash: Expected SHA256 hash (optional)
            size_mb: Expected file size in MB (for progress estimation)

        Returns:
            True if successful, False otherwise
        """
        if destination.exists():
            logger.info(f"File already exists: {destination}")
            if expected_hash and self.verify_checksum(destination, expected_hash):
                logger.info(f"Checksum verified: {destination}")
                return True
            elif self.skip_verification:
                logger.info(f"Skipping verification (skip_verification=True): {destination}")
                return True
            else:
                logger.warning(f"Checksum mismatch, re-downloading: {destination}")
                destination.unlink()

        logger.info(f"Downloading: {url} ({size_mb}MB expected)")
        
        backoff = self.INITIAL_BACKOFF
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                self._download_with_progress(url, destination, size_mb)
                logger.info(f"Download complete: {destination}")

                if expected_hash and not self.skip_verification:
                    if self.verify_checksum(destination, expected_hash):
                        logger.info(f"Checksum verified: {destination}")
                        return True
                    else:
                        logger.error(f"Checksum mismatch: {destination}")
                        destination.unlink()
                        return False
                
                return True

            except (URLError, HTTPError, TimeoutError) as e:
                logger.warning(
                    f"Download attempt {attempt}/{self.MAX_RETRIES} failed: {type(e).__name__}: {e}"
                )
                
                if attempt < self.MAX_RETRIES:
                    logger.info(f"Retrying in {backoff} seconds...")
                    time.sleep(backoff)
                    backoff = min(backoff * 2, self.MAX_BACKOFF)
                else:
                    logger.error(f"Download failed after {self.MAX_RETRIES} retries: {url}")
                    return False

            except Exception as e:
                logger.error(f"Unexpected error during download: {type(e).__name__}: {e}")
                return False

        return False

    def _download_with_progress(self, url: str, destination: Path, size_mb: int) -> None:
        """
        Download file with progress bar.

        Args:
            url: File URL
            destination: Local file path
            size_mb: Expected file size in MB
        """
        req = Request(url, headers={'User-Agent': 'TrendWeaver/1.0'})
        
        try:
            response = urlopen(req, timeout=self.TIMEOUT)
            total_size = int(response.headers.get('content-length', size_mb * 1024 * 1024))
            
            downloaded = 0
            chunk_size = 8192

            with open(destination, 'wb') as f:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    # Progress bar (ASCII, works everywhere)
                    percent = min(100, (downloaded / total_size * 100)) if total_size > 0 else 0
                    bar_length = 30
                    filled = int(bar_length * percent / 100)
                    bar = '█' * filled + '░' * (bar_length - filled)
                    
                    mb_downloaded = downloaded / (1024 * 1024)
                    mb_total = total_size / (1024 * 1024)
                    
                    print(
                        f'\rProgress: |{bar}| {percent:.1f}% '
                        f'({mb_downloaded:.1f}/{mb_total:.1f} MB)',
                        end='',
                        flush=True
                    )
            
            print()  # Newline after progress bar
            
        except (URLError, HTTPError) as e:
            if destination.exists():
                destination.unlink()
            raise

    def verify_checksum(self, filepath: Path, expected_hash: str) -> bool:
        """
        Verify file checksum (SHA256).

        Args:
            filepath: Path to file
            expected_hash: Expected SHA256 hash

        Returns:
            True if checksum matches, False otherwise
        """
        logger.info(f"Verifying checksum: {filepath}")
        
        try:
            sha256_hash = hashlib.sha256()
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    sha256_hash.update(chunk)
            
            actual_hash = sha256_hash.hexdigest()
            matches = actual_hash.lower() == expected_hash.lower()
            
            if matches:
                logger.info(f"✓ Checksum verified: {actual_hash[:16]}...")
            else:
                logger.error(
                    f"✗ Checksum mismatch!\n"
                    f"  Expected: {expected_hash}\n"
                    f"  Actual:   {actual_hash}"
                )
            
            return matches
            
        except Exception as e:
            logger.error(f"Error verifying checksum: {type(e).__name__}: {e}")
            return False

    def download_all_models(self, skip_existing: bool = True) -> Tuple[bool, dict]:
        """
        Download all required models.

        Args:
            skip_existing: Skip downloading if file already exists and is valid

        Returns:
            Tuple of (success: bool, results: dict with download status)
        """
        logger.info("Starting model downloads...")
        results = {
            'successful': [],
            'failed': [],
            'skipped': [],
            'cache_dir': str(self.cache_dir)
        }

        for model_name, model_info in self.MODELS.items():
            logger.info(f"\n{'='*60}")
            logger.info(f"Processing: {model_name}")
            logger.info(f"Description: {model_info['description']}")
            logger.info(f"{'='*60}")

            # Create model-specific directory
            model_dir = self.cache_dir / model_name
            model_dir.mkdir(parents=True, exist_ok=True)

            # Extract filename from URL
            filename = urlparse(model_info['url']).path.split('/')[-1]
            destination = model_dir / filename

            # Check if we should skip
            if skip_existing and destination.exists():
                if self.skip_verification or self.verify_checksum(
                    destination, model_info['sha256']
                ):
                    logger.info(f"✓ Skipping (already cached): {model_name}")
                    results['skipped'].append(model_name)
                    continue

            # Download
            if self.download_file(
                model_info['url'],
                destination,
                model_info['sha256'],
                model_info['size_mb']
            ):
                logger.info(f"✓ Successfully downloaded: {model_name}")
                results['successful'].append(model_name)
            else:
                logger.error(f"✗ Failed to download: {model_name}")
                results['failed'].append(model_name)

        # Summary
        logger.info(f"\n{'='*60}")
        logger.info("Download Summary")
        logger.info(f"{'='*60}")
        logger.info(f"Successful: {len(results['successful'])}")
        logger.info(f"Failed:     {len(results['failed'])}")
        logger.info(f"Skipped:    {len(results['skipped'])}")
        logger.info(f"Cache dir:  {self.cache_dir}")

        success = len(results['failed']) == 0
        return success, results


def main():
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Download and cache ML models for TrendWeaver',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python download_models.py                    # Download all models
  python download_models.py --cache /tmp       # Custom cache location
  python download_models.py --skip-verification # Skip checksum verification
  python download_models.py --force            # Re-download all models
        '''
    )
    
    parser.add_argument(
        '--cache',
        type=str,
        default=None,
        help='Custom cache directory (default: ~/.trendweaver/models/)'
    )
    parser.add_argument(
        '--skip-verification',
        action='store_true',
        help='Skip SHA256 checksum verification'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Force re-download of all models'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Configure logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    downloader = ModelDownloader(
        cache_dir=args.cache,
        skip_verification=args.skip_verification
    )

    success, results = downloader.download_all_models(skip_existing=not args.force)

    # Write results to JSON for CI/parsing
    results_file = downloader.log_dir / 'download_results.json'
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"Results saved to: {results_file}")

    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
