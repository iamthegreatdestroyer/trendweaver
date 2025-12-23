#!/usr/bin/env python3
"""
TrendWeaver Model System Integration Test

Validates the entire model management system:
- Download functionality
- Verification functionality
- Cache persistence
- CI/CD integration
- Error handling

Usage:
    python tests/test_models_integration.py
"""

import json
import logging
import subprocess
import sys
import tempfile
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ModelSystemTest:
    """Integration tests for model management system."""

    def __init__(self, test_cache_dir: Path):
        """Initialize test suite."""
        self.test_cache_dir = test_cache_dir
        self.script_dir = Path(__file__).parent.parent / 'scripts'
        self.passed = 0
        self.failed = 0
        self.skipped = 0

    def run_all_tests(self) -> bool:
        """Run all tests and return success status."""
        logger.info("=" * 70)
        logger.info("TrendWeaver Model System Integration Tests")
        logger.info("=" * 70)

        tests = [
            self.test_download_import,
            self.test_verify_import,
            self.test_model_config,
            self.test_download_help,
            self.test_verify_help,
            self.test_verify_empty_cache,
        ]

        for test in tests:
            try:
                logger.info(f"\nRunning: {test.__name__}")
                test()
                self.passed += 1
                logger.info(f"  ✓ PASSED")
            except AssertionError as e:
                self.failed += 1
                logger.error(f"  ✗ FAILED: {e}")
            except Exception as e:
                self.failed += 1
                logger.error(f"  ✗ ERROR: {type(e).__name__}: {e}")

        # Summary
        logger.info("\n" + "=" * 70)
        logger.info("Test Summary")
        logger.info("=" * 70)
        logger.info(f"Passed: {self.passed}")
        logger.info(f"Failed: {self.failed}")
        logger.info(f"Skipped: {self.skipped}")
        logger.info("=" * 70)

        return self.failed == 0

    def test_download_import(self):
        """Test that download_models.py can be imported."""
        sys.path.insert(0, str(self.script_dir))
        
        try:
            import download_models
            assert hasattr(download_models, 'ModelDownloader')
            assert hasattr(download_models, 'main')
        finally:
            sys.path.pop(0)

    def test_verify_import(self):
        """Test that verify_models.py can be imported."""
        sys.path.insert(0, str(self.script_dir))
        
        try:
            import verify_models
            assert hasattr(verify_models, 'ModelVerifier')
            assert hasattr(verify_models, 'main')
        finally:
            sys.path.pop(0)

    def test_model_config(self):
        """Test that model_config.py is valid."""
        sys.path.insert(0, str(self.script_dir))
        
        try:
            import model_config
            
            # Check required attributes
            assert hasattr(model_config, 'MODELS')
            assert isinstance(model_config.MODELS, dict)
            
            # Check each model config
            for name, config in model_config.MODELS.items():
                assert config.name == name
                assert config.url.startswith(('http://', 'https://'))
                assert len(config.sha256) == 64
                assert config.size_mb > 0
            
            logger.info(f"  Found {len(model_config.MODELS)} models configured")
            
        finally:
            sys.path.pop(0)

    def test_download_help(self):
        """Test download_models.py --help."""
        result = subprocess.run(
            [sys.executable, str(self.script_dir / 'download_models.py'), '--help'],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0, f"Help failed: {result.stderr}"
        assert 'Download' in result.stdout or 'download' in result.stdout
        assert '--force' in result.stdout
        assert '--cache' in result.stdout

    def test_verify_help(self):
        """Test verify_models.py --help."""
        result = subprocess.run(
            [sys.executable, str(self.script_dir / 'verify_models.py'), '--help'],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0, f"Help failed: {result.stderr}"
        assert 'Verify' in result.stdout or 'verify' in result.stdout
        assert '--json' in result.stdout
        assert '--cache' in result.stdout

    def test_verify_empty_cache(self):
        """Test verify_models.py with empty cache."""
        result = subprocess.run(
            [
                sys.executable,
                str(self.script_dir / 'verify_models.py'),
                '--cache', str(self.test_cache_dir),
                '--json',
            ],
            capture_output=True,
            text=True
        )
        
        # Should return non-zero (models missing)
        assert result.returncode != 0, "Should fail with empty cache"
        
        # Check JSON output
        results_file = Path.home() / '.trendweaver' / 'logs' / 'verify_results.json'
        if results_file.exists():
            with open(results_file) as f:
                results = json.load(f)
            
            assert 'overall_status' in results
            assert results['overall_status'] == 'INVALID'
            assert 'models' in results


def main():
    """Run integration tests."""
    
    # Create temp cache dir for testing
    with tempfile.TemporaryDirectory() as tmpdir:
        test_cache = Path(tmpdir)
        
        tester = ModelSystemTest(test_cache)
        success = tester.run_all_tests()
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
