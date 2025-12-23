"""
TrendWeaver Trend Sources Package

Provides adapters for aggregating trends from multiple data sources:
- Google Trends (pytrends)
- Reddit (PRAW)
- NewsAPI
- Mastodon

Each source implements the TrendSource protocol for unified access.
"""

from .google_trends import GoogleTrendsSource
from .reddit import RedditSource
from .news_api import NewsAPISource
from .mastodon import MastodonSource
from .base import TrendSource, RawTrend

__all__ = [
    'TrendSource',
    'RawTrend',
    'GoogleTrendsSource',
    'RedditSource',
    'NewsAPISource',
    'MastodonSource',
]
