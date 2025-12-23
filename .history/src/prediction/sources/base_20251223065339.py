"""
Base classes and protocols for trend sources.

Defines the common interface all trend sources must implement,
along with data structures for raw trend data.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any, Protocol


class TrendSourceType(Enum):
    """Enumeration of supported trend data sources."""
    GOOGLE_TRENDS = "google_trends"
    REDDIT = "reddit"
    NEWS_API = "news_api"
    MASTODON = "mastodon"


@dataclass
class RawTrend:
    """
    Raw trend data from any source before normalization.
    
    Attributes:
        keyword: The trending term or phrase
        source: Origin of the trend data
        raw_score: Source-specific score (to be normalized)
        velocity: Rate of change in popularity (positive = growing)
        metadata: Source-specific additional data
        captured_at: When this trend was captured
    """
    keyword: str
    source: TrendSourceType
    raw_score: float
    velocity: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    captured_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'keyword': self.keyword,
            'source': self.source.value,
            'raw_score': self.raw_score,
            'velocity': self.velocity,
            'metadata': self.metadata,
            'captured_at': self.captured_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RawTrend':
        """Create from dictionary."""
        return cls(
            keyword=data['keyword'],
            source=TrendSourceType(data['source']),
            raw_score=data['raw_score'],
            velocity=data.get('velocity', 0.0),
            metadata=data.get('metadata', {}),
            captured_at=datetime.fromisoformat(data['captured_at']),
        )


class TrendSource(ABC):
    """
    Abstract base class for all trend data sources.
    
    Each source must implement:
    - fetch_trends(): Retrieve current trending topics
    - get_source_type(): Return the source type enum
    - is_available(): Check if the source is configured and accessible
    
    Optional:
    - get_historical_trends(): Retrieve past trend data
    """
    
    @abstractmethod
    async def fetch_trends(
        self,
        limit: int = 50,
        geo: str = 'US',
        **kwargs
    ) -> List[RawTrend]:
        """
        Fetch current trending topics from this source.
        
        Args:
            limit: Maximum number of trends to return
            geo: Geographic region code (e.g., 'US', 'GB')
            **kwargs: Source-specific parameters
            
        Returns:
            List of RawTrend objects
            
        Raises:
            TrendSourceError: If fetching fails
        """
        pass
    
    @abstractmethod
    def get_source_type(self) -> TrendSourceType:
        """Return the type of this trend source."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if this source is properly configured and accessible.
        
        Returns:
            True if the source can be used, False otherwise
        """
        pass
    
    async def get_historical_trends(
        self,
        keyword: str,
        days_back: int = 7,
        **kwargs
    ) -> List[RawTrend]:
        """
        Fetch historical trend data for a specific keyword.
        
        Not all sources support this. Default implementation returns empty list.
        
        Args:
            keyword: The term to look up
            days_back: How many days of history to retrieve
            **kwargs: Source-specific parameters
            
        Returns:
            List of historical RawTrend objects
        """
        return []
    
    def normalize_score(self, raw_score: float) -> float:
        """
        Normalize a source-specific score to 0.0-1.0 range.
        
        Override in subclasses for source-specific normalization.
        Default implementation assumes raw_score is already in 0-100 range.
        
        Args:
            raw_score: The source's native score
            
        Returns:
            Normalized score between 0.0 and 1.0
        """
        return min(1.0, max(0.0, raw_score / 100.0))


class TrendSourceError(Exception):
    """Base exception for trend source errors."""
    
    def __init__(self, source: TrendSourceType, message: str, cause: Optional[Exception] = None):
        self.source = source
        self.cause = cause
        super().__init__(f"[{source.value}] {message}")


class RateLimitError(TrendSourceError):
    """Raised when a source's rate limit is exceeded."""
    
    def __init__(self, source: TrendSourceType, retry_after: Optional[int] = None):
        self.retry_after = retry_after
        message = "Rate limit exceeded"
        if retry_after:
            message += f", retry after {retry_after} seconds"
        super().__init__(source, message)


class AuthenticationError(TrendSourceError):
    """Raised when authentication with a source fails."""
    pass


class ConfigurationError(TrendSourceError):
    """Raised when a source is not properly configured."""
    pass
