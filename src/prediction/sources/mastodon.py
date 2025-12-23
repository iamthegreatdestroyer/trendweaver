"""
TrendWeaver - Mastodon Trend Source
====================================

Fetches trending topics, hashtags, and discussions from Mastodon instances.
Uses Mastodon.py library for federated social network access.

Copyright (c) 2025 TrendWeaver. All Rights Reserved.
"""

import asyncio
import os
import re
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Set

from .base import (
    AuthenticationError,
    ConfigurationError,
    RateLimitError,
    RawTrend,
    TrendSource,
    TrendSourceError,
    TrendSourceType,
)

# Popular Mastodon instances for federated trend discovery
DEFAULT_INSTANCES: List[str] = [
    "mastodon.social",
    "mastodon.online",
    "fosstodon.org",
    "techhub.social",
    "infosec.exchange",
    "hachyderm.io",
]

# Hashtags and terms that indicate app/mobile development opportunities
OPPORTUNITY_HASHTAGS: Set[str] = {
    "android",
    "androiddev",
    "mobiledev",
    "app",
    "apps",
    "appdev",
    "kotlin",
    "flutter",
    "reactnative",
    "mobile",
    "smartphone",
    "playstore",
    "googleplay",
    "apk",
    "opensource",
    "foss",
    "privacy",
    "selfhosted",
    "ai",
    "machinelearning",
    "ml",
    "gpt",
    "llm",
    "automation",
    "productivity",
    "tools",
    "utility",
    "widgets",
    "customization",
    "theming",
    "wallpaper",
    "watchface",
    "wearos",
    "fitness",
    "health",
    "music",
    "audio",
    "podcast",
    "video",
    "streaming",
    "gaming",
    "games",
    "indie",
    "startup",
    "tech",
    "technology",
    "security",
    "crypto",
    "blockchain",
    "web3",
    "fintech",
    "edtech",
    "climate",
    "sustainability",
    "accessibility",
    "a11y",
}

# Keywords that boost relevance when found in toot content
CONTENT_BOOST_KEYWORDS: Set[str] = {
    "app",
    "application",
    "android",
    "mobile",
    "download",
    "install",
    "update",
    "launch",
    "release",
    "beta",
    "alpha",
    "feature",
    "tool",
    "utility",
    "productivity",
    "automation",
    "ai",
    "machine learning",
    "widget",
    "notification",
    "background",
    "battery",
    "privacy",
    "security",
    "offline",
    "sync",
    "cloud",
    "backup",
    "share",
    "social",
}

# Instance weights based on tech/dev community presence
INSTANCE_WEIGHTS: Dict[str, float] = {
    "fosstodon.org": 1.0,       # Strong FOSS/dev community
    "techhub.social": 1.0,      # Tech-focused instance
    "infosec.exchange": 0.9,    # Security community
    "hachyderm.io": 0.9,        # Tech professionals
    "mastodon.social": 0.7,     # General but large
    "mastodon.online": 0.6,     # General instance
}


class MastodonSource(TrendSource):
    """
    Trend source implementation for Mastodon federated social network.
    
    Fetches trending hashtags, analyzes popular toots, and identifies
    emerging topics across multiple Mastodon instances.
    
    Features:
    - Multi-instance trend aggregation
    - Hashtag trend analysis
    - Content keyword extraction
    - Engagement-weighted scoring
    - Rate limiting per instance
    
    Configuration:
        MASTODON_ACCESS_TOKEN: Optional access token for authenticated requests
        MASTODON_INSTANCE: Primary instance (default: mastodon.social)
    """
    
    def __init__(
        self,
        access_token: Optional[str] = None,
        instance_url: Optional[str] = None,
        instances: Optional[List[str]] = None,
        min_request_interval: float = 1.0,
        requests_per_instance_per_hour: int = 300,
    ):
        """
        Initialize Mastodon trend source.
        
        Args:
            access_token: Optional Mastodon access token for authenticated requests.
                         Falls back to MASTODON_ACCESS_TOKEN env var.
            instance_url: Primary instance URL. Falls back to MASTODON_INSTANCE env var.
            instances: List of instance domains to query for trends.
            min_request_interval: Minimum seconds between requests.
            requests_per_instance_per_hour: Rate limit per instance per hour.
        """
        super().__init__()
        
        # Configuration
        self._access_token = access_token or os.environ.get("MASTODON_ACCESS_TOKEN")
        self._primary_instance = instance_url or os.environ.get(
            "MASTODON_INSTANCE", "mastodon.social"
        )
        self._instances = instances or DEFAULT_INSTANCES
        
        # Rate limiting
        self._min_request_interval = min_request_interval
        self._requests_per_instance_per_hour = requests_per_instance_per_hour
        self._last_request_times: Dict[str, float] = {}
        self._request_counts: Dict[str, List[float]] = {}  # Timestamps per instance
        
        # Lazy-loaded client
        self._client: Optional[Any] = None
        self._client_instance: Optional[str] = None
    
    def _get_client(self, instance: Optional[str] = None) -> Any:
        """
        Get or create Mastodon client for the specified instance.
        
        Args:
            instance: Instance domain to connect to.
        
        Returns:
            Mastodon client instance.
        
        Raises:
            ConfigurationError: If Mastodon.py is not installed.
            AuthenticationError: If authentication fails.
        """
        try:
            from mastodon import Mastodon, MastodonError
        except ImportError as e:
            raise ConfigurationError(
                "Mastodon.py library not installed. "
                "Install with: pip install Mastodon.py"
            ) from e
        
        target_instance = instance or self._primary_instance
        api_base = f"https://{target_instance}"
        
        # Reuse existing client if same instance
        if self._client is not None and self._client_instance == target_instance:
            return self._client
        
        try:
            # Create client - access token is optional for public endpoints
            if self._access_token:
                client = Mastodon(
                    access_token=self._access_token,
                    api_base_url=api_base,
                    request_timeout=30,
                )
            else:
                # Public access without authentication
                client = Mastodon(
                    api_base_url=api_base,
                    request_timeout=30,
                )
            
            self._client = client
            self._client_instance = target_instance
            return client
            
        except MastodonError as e:
            raise AuthenticationError(f"Failed to connect to {target_instance}: {e}")
    
    def _check_rate_limit(self, instance: str) -> None:
        """
        Check and enforce rate limiting for an instance.
        
        Args:
            instance: Instance domain to check.
        
        Raises:
            RateLimitError: If rate limit is exceeded.
        """
        current_time = time.time()
        
        # Check per-request interval
        last_request = self._last_request_times.get(instance, 0)
        time_since_last = current_time - last_request
        
        if time_since_last < self._min_request_interval:
            wait_time = self._min_request_interval - time_since_last
            raise RateLimitError(
                f"Rate limit: wait {wait_time:.1f}s before next request to {instance}",
                retry_after=wait_time
            )
        
        # Check hourly limit
        hour_ago = current_time - 3600
        if instance not in self._request_counts:
            self._request_counts[instance] = []
        
        # Clean old timestamps
        self._request_counts[instance] = [
            ts for ts in self._request_counts[instance] if ts > hour_ago
        ]
        
        if len(self._request_counts[instance]) >= self._requests_per_instance_per_hour:
            oldest = min(self._request_counts[instance])
            wait_time = oldest + 3600 - current_time
            raise RateLimitError(
                f"Hourly rate limit exceeded for {instance}",
                retry_after=max(wait_time, 60)
            )
    
    def _record_request(self, instance: str) -> None:
        """Record a request for rate limiting purposes."""
        current_time = time.time()
        self._last_request_times[instance] = current_time
        
        if instance not in self._request_counts:
            self._request_counts[instance] = []
        self._request_counts[instance].append(current_time)
    
    def _extract_hashtags(self, toot: Dict[str, Any]) -> List[str]:
        """
        Extract hashtags from a toot.
        
        Args:
            toot: Toot object from API.
        
        Returns:
            List of hashtag names (lowercase, without #).
        """
        tags = toot.get("tags", [])
        return [tag.get("name", "").lower() for tag in tags if tag.get("name")]
    
    def _extract_content_keywords(self, toot: Dict[str, Any]) -> Set[str]:
        """
        Extract relevant keywords from toot content.
        
        Args:
            toot: Toot object from API.
        
        Returns:
            Set of relevant keywords found in content.
        """
        content = toot.get("content", "")
        
        # Strip HTML tags
        text = re.sub(r"<[^>]+>", " ", content).lower()
        
        # Extract words
        words = set(re.findall(r"\b[a-z]{3,15}\b", text))
        
        # Return intersection with boost keywords
        return words & CONTENT_BOOST_KEYWORDS
    
    def _calculate_engagement_score(self, toot: Dict[str, Any]) -> float:
        """
        Calculate engagement score based on toot interactions.
        
        Args:
            toot: Toot object from API.
        
        Returns:
            Engagement score from 0.0 to 1.0.
        """
        reblogs = toot.get("reblogs_count", 0) or 0
        favourites = toot.get("favourites_count", 0) or 0
        replies = toot.get("replies_count", 0) or 0
        
        # Weighted engagement calculation
        # Reblogs are worth more as they indicate shareability
        raw_score = (reblogs * 3) + (favourites * 1) + (replies * 2)
        
        # Logarithmic scaling to handle viral toots
        import math
        if raw_score <= 0:
            return 0.0
        
        # Scale: 1 engagement = 0.1, 10 = 0.5, 100 = 0.75, 1000 = 0.9
        normalized = math.log10(raw_score + 1) / 4.0
        return min(1.0, max(0.0, normalized))
    
    def _calculate_recency_weight(
        self,
        created_at: datetime,
        max_age_hours: float = 168  # 1 week
    ) -> float:
        """
        Calculate recency weight for a toot.
        
        Args:
            created_at: When the toot was created.
            max_age_hours: Maximum age in hours for consideration.
        
        Returns:
            Weight from 0.0 to 1.0, higher for newer toots.
        """
        now = datetime.now(timezone.utc)
        
        # Ensure created_at is timezone-aware
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        
        age_hours = (now - created_at).total_seconds() / 3600
        
        if age_hours >= max_age_hours:
            return 0.0
        
        # Exponential decay with gentler curve
        import math
        decay_rate = 0.02  # ~50% weight at 35 hours
        return math.exp(-decay_rate * age_hours)
    
    def _get_instance_weight(self, instance: str) -> float:
        """
        Get weight multiplier for an instance.
        
        Args:
            instance: Instance domain.
        
        Returns:
            Weight from 0.5 to 1.0.
        """
        return INSTANCE_WEIGHTS.get(instance, 0.5)
    
    def _fetch_trending_tags(
        self,
        instance: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Fetch trending hashtags from an instance.
        
        Args:
            instance: Instance domain.
            limit: Maximum number of trending tags.
        
        Returns:
            List of trending tag objects.
        """
        try:
            from mastodon import MastodonError, MastodonAPIError
        except ImportError:
            return []
        
        try:
            self._check_rate_limit(instance)
            client = self._get_client(instance)
            
            # Fetch trending tags
            tags = client.trending_tags(limit=limit)
            self._record_request(instance)
            
            return tags if tags else []
            
        except MastodonAPIError as e:
            if "rate limit" in str(e).lower():
                raise RateLimitError(f"Mastodon rate limit on {instance}: {e}")
            raise TrendSourceError(f"Failed to fetch trending tags from {instance}: {e}")
        except MastodonError as e:
            raise TrendSourceError(f"Mastodon error on {instance}: {e}")
    
    def _fetch_public_timeline(
        self,
        instance: str,
        limit: int = 40,
        local: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Fetch public timeline toots from an instance.
        
        Args:
            instance: Instance domain.
            limit: Maximum number of toots.
            local: If True, fetch only local instance toots.
        
        Returns:
            List of toot objects.
        """
        try:
            from mastodon import MastodonError, MastodonAPIError
        except ImportError:
            return []
        
        try:
            self._check_rate_limit(instance)
            client = self._get_client(instance)
            
            # Fetch public timeline
            toots = client.timeline_public(limit=limit, local=local)
            self._record_request(instance)
            
            return toots if toots else []
            
        except MastodonAPIError as e:
            if "rate limit" in str(e).lower():
                raise RateLimitError(f"Mastodon rate limit on {instance}: {e}")
            raise TrendSourceError(f"Failed to fetch timeline from {instance}: {e}")
        except MastodonError as e:
            raise TrendSourceError(f"Mastodon error on {instance}: {e}")
    
    def _fetch_hashtag_timeline(
        self,
        instance: str,
        hashtag: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Fetch toots for a specific hashtag.
        
        Args:
            instance: Instance domain.
            hashtag: Hashtag to search (without #).
            limit: Maximum number of toots.
        
        Returns:
            List of toot objects.
        """
        try:
            from mastodon import MastodonError, MastodonAPIError
        except ImportError:
            return []
        
        try:
            self._check_rate_limit(instance)
            client = self._get_client(instance)
            
            # Fetch hashtag timeline
            toots = client.timeline_hashtag(hashtag, limit=limit)
            self._record_request(instance)
            
            return toots if toots else []
            
        except MastodonAPIError as e:
            if "rate limit" in str(e).lower():
                raise RateLimitError(f"Mastodon rate limit on {instance}: {e}")
            # Hashtag might not exist on instance
            return []
        except MastodonError as e:
            raise TrendSourceError(f"Mastodon error on {instance}: {e}")
    
    def _aggregate_trends(
        self,
        trending_tags: Dict[str, Dict[str, Any]],
        toot_hashtags: Counter,
        content_keywords: Counter,
        engagement_scores: Dict[str, float],
        limit: int
    ) -> List[RawTrend]:
        """
        Aggregate and score trends from multiple data sources.
        
        Args:
            trending_tags: Trending tags by name with metadata.
            toot_hashtags: Hashtag frequency from toots.
            content_keywords: Keyword frequency from toot content.
            engagement_scores: Accumulated engagement by keyword/tag.
            limit: Maximum trends to return.
        
        Returns:
            List of RawTrend objects, sorted by score.
        """
        trends: List[RawTrend] = []
        seen_keywords: Set[str] = set()
        
        # Process trending hashtags first (highest signal)
        for tag_name, tag_data in trending_tags.items():
            if tag_name in seen_keywords:
                continue
            seen_keywords.add(tag_name)
            
            # Base score from trending API
            history = tag_data.get("history", [])
            if history:
                recent_uses = sum(int(day.get("uses", 0)) for day in history[:2])
                recent_accounts = sum(int(day.get("accounts", 0)) for day in history[:2])
            else:
                recent_uses = 0
                recent_accounts = 0
            
            # Calculate composite score
            frequency_score = min(1.0, recent_uses / 1000)  # Normalize to 0-1
            diversity_score = min(1.0, recent_accounts / 100)  # Unique users
            opportunity_boost = 1.5 if tag_name in OPPORTUNITY_HASHTAGS else 1.0
            engagement_boost = engagement_scores.get(tag_name, 0.1)
            
            raw_score = (
                (frequency_score * 0.3) +
                (diversity_score * 0.3) +
                (engagement_boost * 0.4)
            ) * opportunity_boost
            
            # Calculate velocity from history
            velocity = 0.0
            if len(history) >= 2:
                try:
                    day1 = int(history[0].get("uses", 0))
                    day2 = int(history[1].get("uses", 0))
                    if day2 > 0:
                        velocity = (day1 - day2) / day2
                except (ValueError, ZeroDivisionError):
                    pass
            
            trends.append(RawTrend(
                keyword=tag_name,
                source=TrendSourceType.MASTODON,
                raw_score=min(1.0, raw_score),
                velocity=velocity,
                metadata={
                    "type": "trending_hashtag",
                    "uses_2d": recent_uses,
                    "accounts_2d": recent_accounts,
                    "is_opportunity_tag": tag_name in OPPORTUNITY_HASHTAGS,
                    "source_instances": list(tag_data.get("instances", [])),
                },
                captured_at=datetime.now(timezone.utc),
            ))
        
        # Process high-frequency toot hashtags not already included
        for hashtag, count in toot_hashtags.most_common(limit * 2):
            if hashtag in seen_keywords:
                continue
            if count < 2:  # Minimum threshold
                continue
            seen_keywords.add(hashtag)
            
            opportunity_boost = 1.3 if hashtag in OPPORTUNITY_HASHTAGS else 1.0
            engagement = engagement_scores.get(hashtag, 0.1)
            
            raw_score = min(1.0, (count / 50) * opportunity_boost * (0.5 + engagement * 0.5))
            
            trends.append(RawTrend(
                keyword=hashtag,
                source=TrendSourceType.MASTODON,
                raw_score=raw_score,
                velocity=0.0,  # No historical data for these
                metadata={
                    "type": "toot_hashtag",
                    "frequency": count,
                    "is_opportunity_tag": hashtag in OPPORTUNITY_HASHTAGS,
                },
                captured_at=datetime.now(timezone.utc),
            ))
        
        # Process content keywords (lower weight)
        for keyword, count in content_keywords.most_common(limit):
            if keyword in seen_keywords:
                continue
            if count < 3:  # Higher threshold for content keywords
                continue
            seen_keywords.add(keyword)
            
            raw_score = min(0.7, (count / 100))  # Cap lower than hashtags
            
            trends.append(RawTrend(
                keyword=keyword,
                source=TrendSourceType.MASTODON,
                raw_score=raw_score,
                velocity=0.0,
                metadata={
                    "type": "content_keyword",
                    "frequency": count,
                },
                captured_at=datetime.now(timezone.utc),
            ))
        
        # Sort by score and limit
        trends.sort(key=lambda t: t.raw_score, reverse=True)
        return trends[:limit]
    
    def fetch_trends(
        self,
        limit: int = 50,
        geo: str = "global",
        **kwargs
    ) -> List[RawTrend]:
        """
        Fetch trending topics from Mastodon.
        
        Queries multiple instances for trending hashtags and analyzes
        public timeline for emerging topics.
        
        Args:
            limit: Maximum number of trends to return.
            geo: Geographic filter (ignored for Mastodon as it's global).
            **kwargs:
                instances: Override default instances to query.
                include_timeline: Whether to analyze public timeline (default: True).
                local_only: Whether to fetch only local instance toots.
        
        Returns:
            List of RawTrend objects sorted by relevance score.
        
        Raises:
            TrendSourceError: If trend fetching fails.
            RateLimitError: If rate limits are exceeded.
        """
        instances = kwargs.get("instances", self._instances)
        include_timeline = kwargs.get("include_timeline", True)
        local_only = kwargs.get("local_only", False)
        
        # Aggregation containers
        trending_tags: Dict[str, Dict[str, Any]] = {}
        toot_hashtags: Counter = Counter()
        content_keywords: Counter = Counter()
        engagement_scores: Dict[str, float] = {}
        
        errors: List[str] = []
        
        for instance in instances:
            try:
                instance_weight = self._get_instance_weight(instance)
                
                # Fetch trending tags
                try:
                    tags = self._fetch_trending_tags(instance, limit=20)
                    for tag in tags:
                        tag_name = tag.get("name", "").lower()
                        if not tag_name:
                            continue
                        
                        # Merge trending tag data
                        if tag_name not in trending_tags:
                            trending_tags[tag_name] = {
                                "history": tag.get("history", []),
                                "instances": set(),
                            }
                        trending_tags[tag_name]["instances"].add(instance)
                        
                        # Update engagement scores
                        history = tag.get("history", [])
                        if history:
                            uses = sum(int(d.get("uses", 0)) for d in history[:2])
                            score = min(1.0, uses / 500) * instance_weight
                            engagement_scores[tag_name] = max(
                                engagement_scores.get(tag_name, 0),
                                score
                            )
                        
                        # Small delay between requests
                        time.sleep(0.2)
                        
                except RateLimitError as e:
                    errors.append(f"{instance}: {e}")
                    continue
                
                # Fetch and analyze public timeline
                if include_timeline:
                    try:
                        toots = self._fetch_public_timeline(
                            instance,
                            limit=40,
                            local=local_only
                        )
                        
                        for toot in toots:
                            # Extract hashtags
                            hashtags = self._extract_hashtags(toot)
                            for tag in hashtags:
                                toot_hashtags[tag] += 1
                                
                                # Update engagement
                                engagement = self._calculate_engagement_score(toot)
                                recency = self._calculate_recency_weight(
                                    toot.get("created_at", datetime.now(timezone.utc))
                                )
                                weighted_engagement = engagement * recency * instance_weight
                                engagement_scores[tag] = max(
                                    engagement_scores.get(tag, 0),
                                    weighted_engagement
                                )
                            
                            # Extract content keywords
                            keywords = self._extract_content_keywords(toot)
                            for keyword in keywords:
                                content_keywords[keyword] += 1
                        
                    except RateLimitError as e:
                        errors.append(f"{instance} timeline: {e}")
                        continue
                
            except (AuthenticationError, ConfigurationError) as e:
                errors.append(f"{instance}: {e}")
                continue
            except TrendSourceError as e:
                errors.append(f"{instance}: {e}")
                continue
        
        # Check if we got any data
        if not trending_tags and not toot_hashtags and not content_keywords:
            if errors:
                raise TrendSourceError(
                    f"Failed to fetch trends from all instances: {'; '.join(errors)}"
                )
            return []
        
        # Aggregate and return trends
        trends = self._aggregate_trends(
            trending_tags,
            toot_hashtags,
            content_keywords,
            engagement_scores,
            limit
        )
        
        return trends
    
    async def fetch_trends_async(
        self,
        limit: int = 50,
        geo: str = "global",
        **kwargs
    ) -> List[RawTrend]:
        """
        Async wrapper for fetch_trends.
        
        Args:
            limit: Maximum trends to return.
            geo: Geographic filter.
            **kwargs: Additional parameters.
        
        Returns:
            List of RawTrend objects.
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: self.fetch_trends(limit=limit, geo=geo, **kwargs)
        )
    
    def get_source_type(self) -> TrendSourceType:
        """Return the source type identifier."""
        return TrendSourceType.MASTODON
    
    def is_available(self) -> bool:
        """
        Check if Mastodon source is available.
        
        Returns:
            True if Mastodon.py is installed and at least one instance is reachable.
        """
        try:
            from mastodon import Mastodon
        except ImportError:
            return False
        
        # Try to connect to primary instance
        try:
            client = self._get_client(self._primary_instance)
            # Verify by fetching instance info (public endpoint)
            client.instance()
            return True
        except Exception:
            return False
    
    def search_hashtag(
        self,
        hashtag: str,
        limit: int = 40,
        instances: Optional[List[str]] = None
    ) -> List[RawTrend]:
        """
        Search for toots with a specific hashtag across instances.
        
        Args:
            hashtag: Hashtag to search (without #).
            limit: Maximum toots to analyze per instance.
            instances: Instances to query (default: all configured).
        
        Returns:
            List with a single RawTrend representing the hashtag's metrics.
        """
        target_instances = instances or self._instances
        hashtag = hashtag.lower().lstrip("#")
        
        total_engagement = 0.0
        total_toots = 0
        recent_toots = 0
        instance_count = 0
        
        for instance in target_instances:
            try:
                toots = self._fetch_hashtag_timeline(instance, hashtag, limit=limit)
                if not toots:
                    continue
                
                instance_count += 1
                total_toots += len(toots)
                
                for toot in toots:
                    engagement = self._calculate_engagement_score(toot)
                    recency = self._calculate_recency_weight(
                        toot.get("created_at", datetime.now(timezone.utc))
                    )
                    total_engagement += engagement * recency
                    
                    if recency > 0.5:  # Less than ~35 hours old
                        recent_toots += 1
                
                time.sleep(0.3)  # Rate limiting
                
            except (RateLimitError, TrendSourceError):
                continue
        
        if total_toots == 0:
            return []
        
        # Calculate composite score
        avg_engagement = total_engagement / total_toots
        spread_score = min(1.0, instance_count / len(target_instances))
        recency_ratio = recent_toots / total_toots
        opportunity_boost = 1.3 if hashtag in OPPORTUNITY_HASHTAGS else 1.0
        
        raw_score = (
            (avg_engagement * 0.4) +
            (spread_score * 0.3) +
            (recency_ratio * 0.3)
        ) * opportunity_boost
        
        return [RawTrend(
            keyword=hashtag,
            source=TrendSourceType.MASTODON,
            raw_score=min(1.0, raw_score),
            velocity=recency_ratio - 0.5,  # Positive if more recent than average
            metadata={
                "type": "hashtag_search",
                "total_toots": total_toots,
                "recent_toots": recent_toots,
                "instance_count": instance_count,
                "avg_engagement": avg_engagement,
                "is_opportunity_tag": hashtag in OPPORTUNITY_HASHTAGS,
            },
            captured_at=datetime.now(timezone.utc),
        )]


# Convenience function for quick access
def get_mastodon_source(**kwargs) -> MastodonSource:
    """
    Factory function to create a configured MastodonSource.
    
    Args:
        **kwargs: Arguments passed to MastodonSource constructor.
    
    Returns:
        Configured MastodonSource instance.
    """
    return MastodonSource(**kwargs)
