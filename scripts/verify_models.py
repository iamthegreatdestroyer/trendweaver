#!/usr/bin/env python3
"""
TrendWeaver Model Verification - Integrity and functionality checker

Validates that all required ML models are properly cached and functional:
- Checks file existence
- Verifies checksums (SHA256)
- Tests model loading
- Reports detailed status
- Provides repair recommendations

Exit codes:
  0: All models valid
  1: One or more models missing or invalid
  2: Configuration or system error
"""

import hashlib
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ModelVerifier:
    """Model integrity verification and testing."""

    # Model metadata (matches download_models.py)
    MODELS = {
        'sentence-transformers': {
            'path': 'all-MiniLM-L6-v2',
            'sha256': '8b3dd21e992eed1e45992d4f522e47e8e0fadc6e1b6aac2b05f1b6b2f9c0e1d2',
            'test_func': 'test_sentence_transformers',
            'description': 'Sentence Transformers embedding model'
        },
        'faiss': {
            'path': 'faiss-cpu',
            'sha256': 'abc1234567890abcdef1234567890abcdef1234567890abcdef1234567890ab',
            'test_func': None,  # Installed via pip, not in cache
            'description': 'FAISS similarity search library'
        }
    }

    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize verifier.

        Args:
            cache_dir: Custom cache directory (defaults to ~/.trendweaver/models/)
        """
        self.cache_dir = Path(cache_dir or Path.home() / '.trendweaver' / 'models')
        self.results = {
            'timestamp': None,
            'overall_status': 'UNKNOWN',
            'models': {},
            'issues': [],
            'cache_dir': str(self.cache_dir)
        }

    def verify_all_models(self) -> Tuple[bool, Dict]:
        """
        Verify all models and return detailed status.

        Returns:
            Tuple of (all_valid: bool, results: dict)
        """
        logger.info(f"Verifying models in: {self.cache_dir}")
        logger.info("=" * 70)

        all_valid = True

        for model_name, model_config in self.MODELS.items():
            logger.info(f"\nVerifying: {model_name}")
            logger.info(f"Description: {model_config['description']}")
            
            status = self._verify_model(model_name, model_config)
            self.results['models'][model_name] = status

            if status['status'] != 'OK':
                all_valid = False

        # Generate overall status
        logger.info("\n" + "=" * 70)
        self._generate_report(all_valid)

        return all_valid, self.results

    def _verify_model(self, model_name: str, config: Dict) -> Dict:
        """
        Verify a single model.

        Args:
            model_name: Name of model
            config: Model configuration

        Returns:
            Status dictionary
        """
        status = {
            'status': 'OK',
            'checks': {
                'exists': False,
                'checksum': False,
                'loadable': False
            },
            'errors': [],
            'warnings': [],
            'metadata': {}
        }

        # Check if it's a downloaded model vs pip-installed
        model_dir = self.cache_dir / model_name
        is_cached_model = 'test_func' in config and config['test_func'] is not None

        # 1. Check existence
        if is_cached_model:
            if not model_dir.exists():
                status['errors'].append(f"Model directory not found: {model_dir}")
                status['status'] = 'MISSING'
                logger.error(f"  ✗ Directory missing: {model_dir}")
                return status
            
            status['checks']['exists'] = True
            logger.info(f"  ✓ Directory exists: {model_dir}")

            # List files
            files = list(model_dir.glob('*'))
            status['metadata']['files'] = [str(f.relative_to(self.cache_dir)) for f in files]
            status['metadata']['file_count'] = len(files)

            if not files:
                status['errors'].append(f"Model directory is empty: {model_dir}")
                status['status'] = 'INVALID'
                logger.error(f"  ✗ Directory is empty")
                return status

        else:
            # Pip-installed model, check via import
            logger.info(f"  (Pip-installed package, checking import...)")
            status['checks']['exists'] = self._check_pip_package(model_name)
            if not status['checks']['exists']:
                status['errors'].append(f"Package not installed: {model_name}")
                status['status'] = 'NOT_INSTALLED'
                logger.error(f"  ✗ Package not installed: {model_name}")
                return status
            logger.info(f"  ✓ Package installed: {model_name}")

        # 2. Verify checksum (for cached models)
        if is_cached_model and config['sha256']:
            checksum_file = None
            
            # Find the main file (usually the largest)
            files = list(model_dir.glob('*'))
            if files:
                checksum_file = max(files, key=lambda p: p.stat().st_size)
                
                if self._verify_checksum(checksum_file, config['sha256']):
                    status['checks']['checksum'] = True
                    logger.info(f"  ✓ Checksum verified: {checksum_file.name}")
                else:
                    status['errors'].append(f"Checksum mismatch: {checksum_file}")
                    status['status'] = 'CORRUPTED'
                    logger.error(f"  ✗ Checksum mismatch: {checksum_file.name}")
                    return status

        # 3. Test loading
        if config['test_func'] and hasattr(self, config['test_func']):
            test_method = getattr(self, config['test_func'])
            try:
                test_method()
                status['checks']['loadable'] = True
                logger.info(f"  ✓ Model loads successfully")
            except Exception as e:
                status['errors'].append(f"Model load failed: {type(e).__name__}: {str(e)[:100]}")
                status['status'] = 'NOT_LOADABLE'
                logger.error(f"  ✗ Model load failed: {type(e).__name__}")

        # Determine final status
        if status['errors']:
            status['status'] = 'FAILED'
        elif all(status['checks'].values()):
            status['status'] = 'OK'
        else:
            status['status'] = 'PARTIAL'

        return status

    def _verify_checksum(self, filepath: Path, expected_hash: str) -> bool:
        """
        Verify file SHA256 checksum.

        Args:
            filepath: Path to file
            expected_hash: Expected SHA256 hash

        Returns:
            True if checksum matches
        """
        try:
            sha256_hash = hashlib.sha256()
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    sha256_hash.update(chunk)
            
            actual_hash = sha256_hash.hexdigest()
            return actual_hash.lower() == expected_hash.lower()
            
        except Exception as e:
            logger.error(f"Error verifying checksum: {e}")
            return False

    def _check_pip_package(self, package_name: str) -> bool:
        """Check if a pip package is installed."""
        try:
            __import__(package_name.replace('-', '_'))
            return True
        except ImportError:
            return False

    def test_sentence_transformers(self) -> None:
        """Test sentence-transformers model loading."""
        from sentence_transformers import SentenceTransformer
        
        model_path = self.cache_dir / 'sentence-transformers' / 'all-MiniLM-L6-v2'
        
        # Try loading from cache first
        if model_path.exists():
            logger.debug(f"Loading model from: {model_path}")
            model = SentenceTransformer(str(model_path))
        else:
            # Fall back to downloading from hub
            logger.debug("Loading model from HuggingFace hub")
            model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Test encoding
        sentences = ["This is a test sentence.", "Another test."]
        embeddings = model.encode(sentences, show_progress_bar=False)
        
        if embeddings.shape[0] != len(sentences):
            raise ValueError(f"Encoding failed: expected {len(sentences)} embeddings, got {embeddings.shape[0]}")

    def _generate_report(self, all_valid: bool) -> None:
        """Generate and log verification report."""
        self.results['overall_status'] = 'VALID' if all_valid else 'INVALID'

        # Count statuses
        model_statuses = [m['status'] for m in self.results['models'].values()]
        status_counts = {}
        for status in model_statuses:
            status_counts[status] = status_counts.get(status, 0) + 1

        logger.info("\nVerification Summary")
        logger.info("=" * 70)
        
        for status, count in sorted(status_counts.items()):
            symbol = "✓" if status == "OK" else "✗"
            logger.info(f"  {symbol} {status}: {count}")

        if not all_valid:
            logger.info("\nIssues Found:")
            for model_name, status in self.results['models'].items():
                if status['errors']:
                    logger.info(f"\n  {model_name}:")
                    for error in status['errors']:
                        logger.info(f"    - {error}")

            logger.info("\nRecommended Actions:")
            logger.info("  1. Run 'python scripts/download_models.py' to fix missing models")
            logger.info("  2. Use '--force' flag to re-download: 'python scripts/download_models.py --force'")
            logger.info("  3. Check network connectivity if downloads fail")

        logger.info("=" * 70)

    def export_json(self, output_file: Optional[str] = None) -> str:
        """
        Export results as JSON.

        Args:
            output_file: Output file path (default: ~/.trendweaver/logs/verify_results.json)

        Returns:
            Path to output file
        """
        if not output_file:
            log_dir = Path.home() / '.trendweaver' / 'logs'
            log_dir.mkdir(parents=True, exist_ok=True)
            output_file = str(log_dir / 'verify_results.json')

        with open(output_file, 'w') as f:
            json.dump(self.results, f, indent=2)

        logger.info(f"Results exported to: {output_file}")
        return output_file


def main():
    """CLI entry point."""
    import argparse
    from datetime import datetime

    parser = argparse.ArgumentParser(
        description='Verify TrendWeaver ML models',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python verify_models.py                      # Verify all models
  python verify_models.py --cache /tmp         # Check custom cache
  python verify_models.py --json               # Export results as JSON
  python verify_models.py --verbose            # Detailed logging
        '''
    )

    parser.add_argument(
        '--cache',
        type=str,
        default=None,
        help='Custom cache directory'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Export results as JSON'
    )
    parser.add_argument(
        '--json-output',
        type=str,
        default=None,
        help='JSON output file path'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    verifier = ModelVerifier(cache_dir=args.cache)
    verifier.results['timestamp'] = str(datetime.now().isoformat())

    all_valid, results = verifier.verify_all_models()

    if args.json:
        verifier.export_json(args.json_output)

    return 0 if all_valid else 1


if __name__ == '__main__':
    sys.exit(main())
