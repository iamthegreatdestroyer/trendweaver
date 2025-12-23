"""
TrendWeaver Intersection Module
Sub-linear trend intersection detection using Bloom filters
"""

from .bloom_matcher import BloomTrendMatcher, CategorySignature
from .intersection_detector import (
    IntersectionDetector,
    IntersectionCandidate,
    TrendData,
    ScoreBreakdown
)

__all__ = [
    'BloomTrendMatcher',
    'CategorySignature',
    'IntersectionDetector',
    'IntersectionCandidate',
    'TrendData',
    'ScoreBreakdown',
]
