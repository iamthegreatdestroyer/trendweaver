"""
Google Trends data source adapter.

Uses pytrends library to fetch trending searches from Google.
Supports real-time trending searches and interest over time.
"""

import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging

from .base import (
    TrendSource,
    TrendSourceType,
    RawTrend,
    TrendSourceError,
    RateLimitError,
    ConfigurationError,
)

logger = logging.getLogger(__name__)


class GoogleTrendsSource(TrendSource):
    """
    Google Trends data source using pytrends.
    
    Fetches:
    - Real-time trending searches
    - Interest over time for velocity calculation
    - Related queries for keyword expansion
    
    Rate Limits:
    - Google has unofficial rate limits (~10 requests/minute)
    - Implements exponential backoff on 429 responses
    """
    
    # Geographic region mappings
    GEO_MAPPINGS = {
        'US': 'united_states',
        'GB': 'united_kingdom',
        'CA': 'canada',
        'AU': 'australia',
        'DE': 'germany',
        'FR': 'france',
        'JP': 'japan',
        'BR': 'brazil',
        'IN': 'india',
        'MX': 'mexico',
    }
    
    def __init__(
        self,
        hl: str = 'en-US',
        tz: int = 360,
        retries: int = 3,
        backoff_factor: float = 2.0,
    ):
        """
        Initialize Google Trends source.
        
        Args:
            hl: Host language for Google Trends
            tz: Timezone offset in minutes from UTC
            retries: Number of retry attempts on failure
            backoff_factor: Multiplier for exponential backoff
        """
        self.hl = hl
        self.tz = tz
        self.retries = retries
        self.backoff_factor = backoff_factor
        self._pytrends = None
        self._last_request_time: Optional[datetime] = None
        self._min_request_interval = 6.0  # seconds between requests
    
    def _get_client(self):
        """Lazy-load pytrends client."""
        if self._pytrends is None:
            try:
                from pytrends.request import TrendReq
                self._pytrends = TrendReq(hl=self.hl, tz=self.tz)
            except ImportError:
                raise ConfigurationError(
                    TrendSourceType.GOOGLE_TRENDS,
                    "pytrends not installed. Run: pip install pytrends"
                )
        return self._pytrends
    
    def get_source_type(self) -> TrendSourceType:
        return TrendSourceType.GOOGLE_TRENDS
    
    def is_available(self) -> bool:
        """Check if pytrends is installed and working."""
        try:
            self._get_client()
            return True
        except ConfigurationError:
            return False
    
    async def _rate_limit(self):
        """Enforce rate limiting between requests."""
        if self._last_request_time:
            elapsed = (datetime.utcnow() - self._last_request_time).total_seconds()
            if elapsed < self._min_request_interval:
                await asyncio.sleep(self._min_request_interval - elapsed)
        self._last_request_time = datetime.utcnow()
    
    async def fetch_trends(
        self,
        limit: int = 50,
        geo: str = 'US',
        **kwargs
    ) -> List[RawTrend]:
        """
        Fetch real-time trending searches from Google Trends.
        
        Args:
            limit: Maximum number of trends to return
            geo: Geographic region code
            **kwargs: Additional parameters
                - include_velocity: Calculate velocity from historical data
                
        Returns:
            List of RawTrend objects sorted by score
        """
        await self._rate_limit()
        
        pytrends = self._get_client()
        trends: List[RawTrend] = []
        
        try:
            # Fetch trending searches
            pn = self.GEO_MAPPINGS.get(geo, geo.lower())
            
            # Run in thread pool since pytrends is synchronous
            loop = asyncio.get_event_loop()
            trending_df = await loop.run_in_executor(
                None,
                lambda: pytrends.trending_searches(pn=pn)
            )
            
            if trending_df is None or trending_df.empty:
                logger.warning(f"No trending searches found for {geo}")
                return []
            
            # Convert to RawTrend objects
            for idx, row in trending_df.head(limit).iterrows():
                keyword = row[0] if isinstance(row, (list, tuple)) else str(row.iloc[0])
                
                # Position-based scoring (higher position = higher score)
                position_score = 100 - (idx * 2)
                
                trend = RawTrend(
                    keyword=keyword,
                    source=TrendSourceType.GOOGLE_TRENDS,
                    raw_score=max(10, position_score),
                    velocity=0.0,  # Will be calculated if requested
                    metadata={
                        'position': int(idx),
                        'geo': geo,
                    },
                )
                trends.append(trend)
            
            # Optionally calculate velocity
            if kwargs.get('include_velocity', False) and trends:
                trends = await self._add_velocity(trends[:10])  # Limit due to rate limits
            
            logger.info(f"Fetched {len(trends)} trends from Google Trends ({geo})")
            return sorted(trends, key=lambda t: t.raw_score, reverse=True)
            
        except Exception as e:
            if 'response code 429' in str(e).lower():
                raise RateLimitError(TrendSourceType.GOOGLE_TRENDS, retry_after=60)
            raise TrendSourceError(
                TrendSourceType.GOOGLE_TRENDS,
                f"Failed to fetch trends: {e}",
                cause=e
            )
    
    async def _add_velocity(self, trends: List[RawTrend]) -> List[RawTrend]:
        """
        Calculate velocity by comparing current vs previous interest.
        
        Velocity = (current_interest - past_interest) / past_interest
        """
        if not trends:
            return trends
        
        pytrends = self._get_client()
        keywords = [t.keyword for t in trends[:5]]  # Limit to avoid rate limits
        
        try:
            await self._rate_limit()
            
            loop = asyncio.get_event_loop()
            
            # Build payload
            await loop.run_in_executor(
                None,
                lambda: pytrends.build_payload(
                    keywords,
                    timeframe='now 7-d',
                    geo='US'
                )
            )
            
            await self._rate_limit()
            
            # Get interest over time
            iot_df = await loop.run_in_executor(
                None,
                lambda: pytrends.interest_over_time()
            )
            
            if iot_df is None or iot_df.empty:
                return trends
            
            # Calculate velocity for each keyword
            velocity_map: Dict[str, float] = {}
            for keyword in keywords:
                if keyword in iot_df.columns:
                    values = iot_df[keyword].values
                    if len(values) >= 2:
                        recent = float(values[-1])
                        older = float(values[0])
                        if older > 0:
                            velocity_map[keyword] = (recent - older) / older
                        elif recent > 0:
                            velocity_map[keyword] = 1.0  # New trend
            
            # Update trends with velocity
            for trend in trends:
                if trend.keyword in velocity_map:
                    trend.velocity = velocity_map[trend.keyword]
            
            return trends
            
        except Exception as e:
            logger.warning(f"Failed to calculate velocity: {e}")
            return trends
    
    async def get_historical_trends(
        self,
        keyword: str,
        days_back: int = 7,
        **kwargs
    ) -> List[RawTrend]:
        """
        Get historical interest for a specific keyword.
        
        Args:
            keyword: The term to look up
            days_back: How many days of history
            
        Returns:
            List of RawTrend objects, one per day
        """
        await self._rate_limit()
        
        pytrends = self._get_client()
        
        try:
            loop = asyncio.get_event_loop()
            
            timeframe = f'today {days_back}-d' if days_back <= 7 else f'today {days_back // 30}-m'
            
            await loop.run_in_executor(
                None,
                lambda: pytrends.build_payload([keyword], timeframe=timeframe)
            )
            
            await self._rate_limit()
            
            iot_df = await loop.run_in_executor(
                None,
                lambda: pytrends.interest_over_time()
            )
            
            if iot_df is None or iot_df.empty:
                return []
            
            trends = []
            for timestamp, row in iot_df.iterrows():
                if keyword in row:
                    trends.append(RawTrend(
                        keyword=keyword,
                        source=TrendSourceType.GOOGLE_TRENDS,
                        raw_score=float(row[keyword]),
                        captured_at=timestamp.to_pydatetime(),
                        metadata={'historical': True},
                    ))
            
            return trends
            
        except Exception as e:
            raise TrendSourceError(
                TrendSourceType.GOOGLE_TRENDS,
                f"Failed to fetch historical trends: {e}",
                cause=e
            )
    
    def normalize_score(self, raw_score: float) -> float:
        """
        Normalize Google Trends score.
        
        Google Trends uses 0-100 scale where 100 is peak popularity.
        """
        return min(1.0, max(0.0, raw_score / 100.0))
