"""
NewsAPI data source adapter.

Uses newsapi-python library to fetch trending news topics
that may indicate emerging app opportunities.
"""

import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set
import logging
import re
from collections import defaultdict

from .base import (
    TrendSource,
    TrendSourceType,
    RawTrend,
    TrendSourceError,
    RateLimitError,
    AuthenticationError,
    ConfigurationError,
)

logger = logging.getLogger(__name__)


class NewsAPISource(TrendSource):
    """
    NewsAPI data source for trending news topics.
    
    Fetches:
    - Top headlines by category
    - Everything endpoint for keyword searches
    - Technology and business news relevant to app opportunities
    
    Scoring is based on:
    - Source reputation/tier
    - Publication recency
    - Keyword relevance
    - Cross-source mention frequency
    
    Rate Limits:
    - Free tier: 100 requests/day
    - Developer tier: 500 requests/day
    - Implements request tracking and rate limiting
    """
    
    # Categories relevant to app development opportunities
    RELEVANT_CATEGORIES = [
        'technology',
        'business',
        'science',
        'entertainment',
        'sports',
        'health',
    ]
    
    # High-tier sources (higher weight)
    TIER_1_SOURCES = {
        'techcrunch.com',
        'theverge.com',
        'wired.com',
        'arstechnica.com',
        'engadget.com',
        'reuters.com',
        'bloomberg.com',
        'bbc.com',
        'cnn.com',
    }
    
    # Mid-tier sources
    TIER_2_SOURCES = {
        '9to5google.com',
        'androidauthority.com',
        'androidcentral.com',
        'mashable.com',
        'venturebeat.com',
        'zdnet.com',
        'cnet.com',
    }
    
    # Keywords indicating app opportunity
    OPPORTUNITY_KEYWORDS = {
        'app', 'mobile', 'android', 'ios', 'smartphone',
        'startup', 'launch', 'release', 'update', 'feature',
        'ai', 'machine learning', 'automation', 'productivity',
        'gaming', 'fitness', 'health', 'finance', 'social',
    }
    
    # Country code mappings for NewsAPI
    COUNTRY_MAPPINGS = {
        'US': 'us',
        'GB': 'gb',
        'CA': 'ca',
        'AU': 'au',
        'DE': 'de',
        'FR': 'fr',
        'JP': 'jp',
        'BR': 'br',
        'IN': 'in',
        'MX': 'mx',
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        categories: Optional[List[str]] = None,
        page_size: int = 100,
        max_requests_per_day: int = 100,
    ):
        """
        Initialize NewsAPI source.
        
        Args:
            api_key: NewsAPI API key
            categories: List of news categories to fetch
            page_size: Number of articles per request
            max_requests_per_day: Rate limit for daily requests
        """
        self.api_key = api_key
        self.categories = categories or self.RELEVANT_CATEGORIES
        self.page_size = min(page_size, 100)  # API max is 100
        self.max_requests_per_day = max_requests_per_day
        
        self._client = None
        self._request_count = 0
        self._last_reset: Optional[datetime] = None
        self._min_request_interval = 1.0  # seconds between requests
        self._last_request_time: Optional[datetime] = None
    
    def _get_client(self):
        """Lazy-load NewsAPI client."""
        if self._client is None:
            if not self.api_key:
                raise ConfigurationError(
                    TrendSourceType.NEWS_API,
                    "NewsAPI key not configured. Set NEWS_API_KEY environment variable."
                )
            try:
                from newsapi import NewsApiClient
                self._client = NewsApiClient(api_key=self.api_key)
            except ImportError:
                raise ConfigurationError(
                    TrendSourceType.NEWS_API,
                    "newsapi-python not installed. Run: pip install newsapi-python"
                )
        return self._client
    
    def get_source_type(self) -> TrendSourceType:
        return TrendSourceType.NEWS_API
    
    def is_available(self) -> bool:
        """Check if NewsAPI client is configured and working."""
        if not self.api_key:
            return False
        try:
            self._get_client()
            return True
        except ConfigurationError:
            return False
    
    async def _rate_limit(self):
        """Enforce rate limiting between requests."""
        # Reset daily counter if needed
        now = datetime.utcnow()
        if self._last_reset is None or (now - self._last_reset).days >= 1:
            self._request_count = 0
            self._last_reset = now
        
        # Check daily limit
        if self._request_count >= self.max_requests_per_day:
            raise RateLimitError(
                TrendSourceType.NEWS_API,
                retry_after=int((self._last_reset + timedelta(days=1) - now).total_seconds())
            )
        
        # Enforce minimum interval
        if self._last_request_time:
            elapsed = (now - self._last_request_time).total_seconds()
            if elapsed < self._min_request_interval:
                await asyncio.sleep(self._min_request_interval - elapsed)
        
        self._last_request_time = datetime.utcnow()
        self._request_count += 1
    
    def _extract_keywords(self, text: str) -> Set[str]:
        """Extract potential trend keywords from article text."""
        if not text:
            return set()
        
        # Normalize and tokenize
        text = text.lower()
        words = re.findall(r'\b[a-z]+(?:[a-z\-]+[a-z])?\b', text)
        
        # Filter to opportunity-related keywords
        keywords = set()
        for word in words:
            if len(word) >= 3 and word in self.OPPORTUNITY_KEYWORDS:
                keywords.add(word)
        
        # Extract multi-word phrases
        for keyword in self.OPPORTUNITY_KEYWORDS:
            if ' ' in keyword and keyword in text:
                keywords.add(keyword)
        
        return keywords
    
    def _calculate_source_weight(self, source_domain: str) -> float:
        """Calculate weight based on source tier."""
        if source_domain in self.TIER_1_SOURCES:
            return 1.0
        elif source_domain in self.TIER_2_SOURCES:
            return 0.7
        else:
            return 0.4
    
    def _calculate_recency_weight(self, published_at: datetime) -> float:
        """Calculate weight based on how recent the article is."""
        age = datetime.utcnow() - published_at
        hours = age.total_seconds() / 3600
        
        if hours < 1:
            return 1.0
        elif hours < 6:
            return 0.9
        elif hours < 24:
            return 0.7
        elif hours < 72:
            return 0.5
        else:
            return 0.3
    
    def _parse_article_datetime(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parse article publication datetime."""
        if not date_str:
            return None
        try:
            # NewsAPI uses ISO 8601 format
            return datetime.fromisoformat(date_str.replace('Z', '+00:00').replace('+00:00', ''))
        except (ValueError, AttributeError):
            return datetime.utcnow()
    
    async def fetch_trends(
        self,
        limit: int = 50,
        geo: str = 'US',
        **kwargs
    ) -> List[RawTrend]:
        """
        Fetch trending topics from NewsAPI.
        
        Args:
            limit: Maximum number of trends to return
            geo: Geographic region code
            **kwargs: Additional parameters
                - categories: Override default categories
                - query: Additional query filter
                
        Returns:
            List of RawTrend objects sorted by score
        """
        await self._rate_limit()
        
        client = self._get_client()
        keyword_scores: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'score': 0.0,
            'mentions': 0,
            'sources': set(),
            'latest_date': None,
            'articles': [],
        })
        
        categories = kwargs.get('categories', self.categories)
        country = self.COUNTRY_MAPPINGS.get(geo, geo.lower())
        
        try:
            # Fetch top headlines for each category
            loop = asyncio.get_event_loop()
            
            for category in categories:
                await self._rate_limit()
                
                try:
                    response = await loop.run_in_executor(
                        None,
                        lambda cat=category: client.get_top_headlines(
                            category=cat,
                            country=country,
                            page_size=self.page_size,
                        )
                    )
                    
                    if response.get('status') != 'ok':
                        logger.warning(
                            f"NewsAPI returned status {response.get('status')} "
                            f"for category {category}"
                        )
                        continue
                    
                    articles = response.get('articles', [])
                    
                    for article in articles:
                        # Extract keywords from title and description
                        title = article.get('title', '')
                        description = article.get('description', '')
                        content = f"{title} {description}"
                        
                        keywords = self._extract_keywords(content)
                        if not keywords:
                            # Use title words as fallback
                            title_words = re.findall(r'\b[A-Za-z]{4,}\b', title)
                            keywords = {w.lower() for w in title_words[:3]}
                        
                        # Calculate article score
                        source_url = article.get('source', {}).get('id', '') or ''
                        source_weight = self._calculate_source_weight(source_url)
                        
                        published_str = article.get('publishedAt')
                        published_at = self._parse_article_datetime(published_str)
                        recency_weight = self._calculate_recency_weight(
                            published_at or datetime.utcnow()
                        )
                        
                        article_score = source_weight * recency_weight
                        
                        # Update keyword scores
                        for keyword in keywords:
                            keyword_scores[keyword]['score'] += article_score
                            keyword_scores[keyword]['mentions'] += 1
                            keyword_scores[keyword]['sources'].add(source_url)
                            keyword_scores[keyword]['articles'].append({
                                'title': title,
                                'url': article.get('url'),
                                'source': article.get('source', {}).get('name'),
                                'published_at': published_str,
                            })
                            
                            if published_at:
                                latest = keyword_scores[keyword]['latest_date']
                                if latest is None or published_at > latest:
                                    keyword_scores[keyword]['latest_date'] = published_at
                
                except Exception as e:
                    logger.error(f"Error fetching category {category}: {e}")
                    continue
            
            # Convert to RawTrend objects
            trends: List[RawTrend] = []
            
            for keyword, data in keyword_scores.items():
                # Skip keywords with low mention count
                if data['mentions'] < 2:
                    continue
                
                # Calculate composite score
                raw_score = data['score'] * (1 + 0.1 * len(data['sources']))
                
                # Calculate velocity (mentions per hour based on article spread)
                velocity = 0.0
                if data['latest_date']:
                    age_hours = max(1, (datetime.utcnow() - data['latest_date']).total_seconds() / 3600)
                    velocity = data['mentions'] / age_hours
                
                trend = RawTrend(
                    keyword=keyword,
                    source=TrendSourceType.NEWS_API,
                    raw_score=raw_score,
                    velocity=velocity,
                    metadata={
                        'mentions': data['mentions'],
                        'sources': list(data['sources']),
                        'source_count': len(data['sources']),
                        'sample_articles': data['articles'][:5],
                        'categories': categories,
                        'country': country,
                    },
                    captured_at=datetime.utcnow(),
                )
                trends.append(trend)
            
            # Sort by score and return top results
            trends.sort(key=lambda t: t.raw_score, reverse=True)
            return trends[:limit]
        
        except Exception as e:
            if 'rateLimited' in str(e) or '429' in str(e):
                raise RateLimitError(TrendSourceType.NEWS_API, retry_after=3600)
            elif 'unauthorized' in str(e).lower() or '401' in str(e):
                raise AuthenticationError(
                    TrendSourceType.NEWS_API,
                    "Invalid API key or unauthorized access"
                )
            else:
                raise TrendSourceError(
                    TrendSourceType.NEWS_API,
                    f"Failed to fetch news trends: {str(e)}",
                    cause=e
                )
    
    async def get_historical_trends(
        self,
        keyword: str,
        days_back: int = 7,
        **kwargs
    ) -> List[RawTrend]:
        """
        Fetch historical articles mentioning a keyword.
        
        Args:
            keyword: The term to search for
            days_back: How many days of history to retrieve
            **kwargs: Additional parameters
            
        Returns:
            List of historical RawTrend objects
        """
        await self._rate_limit()
        
        client = self._get_client()
        
        from_date = (datetime.utcnow() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        to_date = datetime.utcnow().strftime('%Y-%m-%d')
        
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: client.get_everything(
                    q=keyword,
                    from_param=from_date,
                    to=to_date,
                    language='en',
                    sort_by='publishedAt',
                    page_size=self.page_size,
                )
            )
            
            if response.get('status') != 'ok':
                return []
            
            articles = response.get('articles', [])
            trends: List[RawTrend] = []
            
            # Group articles by day for trend analysis
            daily_counts: Dict[str, int] = defaultdict(int)
            
            for article in articles:
                published_str = article.get('publishedAt')
                published_at = self._parse_article_datetime(published_str)
                if published_at:
                    day_key = published_at.strftime('%Y-%m-%d')
                    daily_counts[day_key] += 1
            
            # Create trend entries for each day
            for day_str, count in sorted(daily_counts.items()):
                try:
                    day_date = datetime.strptime(day_str, '%Y-%m-%d')
                except ValueError:
                    continue
                
                trend = RawTrend(
                    keyword=keyword,
                    source=TrendSourceType.NEWS_API,
                    raw_score=float(count * 10),  # Scale by 10 for scoring
                    velocity=0.0,
                    metadata={
                        'date': day_str,
                        'article_count': count,
                        'historical': True,
                    },
                    captured_at=day_date,
                )
                trends.append(trend)
            
            return trends
        
        except Exception as e:
            logger.error(f"Error fetching historical news for '{keyword}': {e}")
            return []
    
    def normalize_score(self, raw_score: float) -> float:
        """
        Normalize NewsAPI score to 0.0-1.0 range.
        
        Based on empirical observation:
        - Score of 10+ is very high (trending topic)
        - Score of 5+ is notable
        - Score of 1-5 is moderate
        """
        # Use logarithmic scaling for better distribution
        import math
        if raw_score <= 0:
            return 0.0
        normalized = math.log1p(raw_score) / math.log1p(50)  # Assuming 50 is max expected
        return min(1.0, max(0.0, normalized))
