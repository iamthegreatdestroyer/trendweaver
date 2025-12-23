"""
Reddit data source adapter.

Uses PRAW (Python Reddit API Wrapper) to fetch trending topics
from subreddits relevant to app development opportunities.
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


class RedditSource(TrendSource):
    """
    Reddit data source using PRAW.
    
    Monitors specific subreddits for trending topics that could
    indicate app development opportunities:
    - r/androidapps, r/Android
    - r/technology, r/gadgets
    - r/gaming, r/Games
    - r/productivity
    - r/wallpapers, r/Amoledbackgrounds
    
    Scoring is based on:
    - Upvote ratio and total upvotes
    - Comment activity
    - Award count
    - Velocity (upvotes per hour)
    """
    
    # Default subreddits to monitor for app trends
    DEFAULT_SUBREDDITS = [
        'androidapps',
        'Android',
        'technology',
        'gadgets',
        'gaming',
        'Games',
        'productivity',
        'wallpapers',
        'Amoledbackgrounds',
        'wearOS',
        'smartwatch',
        'apple',  # Know the competition
    ]
    
    # Keywords that indicate app opportunity
    OPPORTUNITY_KEYWORDS = {
        'wish there was an app',
        'looking for an app',
        'need an app',
        'anyone know an app',
        'recommendation',
        'alternative to',
        'better than',
        'why isn\'t there',
        'would pay for',
        'i would use',
    }
    
    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        user_agent: str = 'TrendWeaver/1.0',
        subreddits: Optional[List[str]] = None,
    ):
        """
        Initialize Reddit source.
        
        Args:
            client_id: Reddit API client ID
            client_secret: Reddit API client secret
            user_agent: User agent string for API requests
            subreddits: List of subreddits to monitor
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent
        self.subreddits = subreddits or self.DEFAULT_SUBREDDITS
        self._reddit = None
        self._last_request_time: Optional[datetime] = None
        self._min_request_interval = 1.0  # Reddit allows ~60 requests/minute
    
    def _get_client(self):
        """Lazy-load PRAW client."""
        if self._reddit is None:
            try:
                import praw
            except ImportError:
                raise ConfigurationError(
                    TrendSourceType.REDDIT,
                    "praw not installed. Run: pip install praw"
                )
            
            if not self.client_id or not self.client_secret:
                raise ConfigurationError(
                    TrendSourceType.REDDIT,
                    "Reddit API credentials not configured"
                )
            
            try:
                self._reddit = praw.Reddit(
                    client_id=self.client_id,
                    client_secret=self.client_secret,
                    user_agent=self.user_agent,
                )
            except Exception as e:
                raise AuthenticationError(
                    TrendSourceType.REDDIT,
                    f"Failed to authenticate with Reddit: {e}",
                    cause=e
                )
        
        return self._reddit
    
    def get_source_type(self) -> TrendSourceType:
        return TrendSourceType.REDDIT
    
    def is_available(self) -> bool:
        """Check if Reddit credentials are configured."""
        return bool(self.client_id and self.client_secret)
    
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
        Fetch trending topics from monitored subreddits.
        
        Args:
            limit: Maximum number of trends to return
            geo: Not used for Reddit (global platform)
            **kwargs: Additional parameters
                - time_filter: 'hour', 'day', 'week' (default: 'day')
                - min_upvotes: Minimum upvotes threshold (default: 50)
                - include_comments: Parse comments for opportunities
                
        Returns:
            List of RawTrend objects sorted by score
        """
        await self._rate_limit()
        
        reddit = self._get_client()
        time_filter = kwargs.get('time_filter', 'day')
        min_upvotes = kwargs.get('min_upvotes', 50)
        include_comments = kwargs.get('include_comments', True)
        
        trends: List[RawTrend] = []
        keyword_scores: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'total_score': 0,
            'posts': 0,
            'max_upvotes': 0,
            'velocities': [],
            'sources': [],
        })
        
        try:
            loop = asyncio.get_event_loop()
            
            for subreddit_name in self.subreddits:
                await self._rate_limit()
                
                try:
                    subreddit = await loop.run_in_executor(
                        None,
                        lambda: reddit.subreddit(subreddit_name)
                    )
                    
                    # Fetch hot posts
                    hot_posts = await loop.run_in_executor(
                        None,
                        lambda: list(subreddit.hot(limit=25))
                    )
                    
                    for post in hot_posts:
                        if post.stickied or post.score < min_upvotes:
                            continue
                        
                        # Extract keywords from title
                        keywords = self._extract_keywords(post.title)
                        
                        # Calculate post score and velocity
                        age_hours = max(1, (datetime.utcnow().timestamp() - post.created_utc) / 3600)
                        velocity = post.score / age_hours
                        
                        post_score = self._calculate_post_score(post, velocity)
                        
                        for keyword in keywords:
                            keyword_scores[keyword]['total_score'] += post_score
                            keyword_scores[keyword]['posts'] += 1
                            keyword_scores[keyword]['max_upvotes'] = max(
                                keyword_scores[keyword]['max_upvotes'],
                                post.score
                            )
                            keyword_scores[keyword]['velocities'].append(velocity)
                            keyword_scores[keyword]['sources'].append({
                                'subreddit': subreddit_name,
                                'post_id': post.id,
                                'title': post.title[:100],
                            })
                        
                        # Check for opportunity indicators in title
                        if include_comments:
                            opportunities = self._find_opportunities(post.title)
                            for opp_keyword in opportunities:
                                keyword_scores[opp_keyword]['total_score'] += post_score * 1.5
                                keyword_scores[opp_keyword]['posts'] += 1
                
                except Exception as e:
                    logger.warning(f"Error fetching from r/{subreddit_name}: {e}")
                    continue
            
            # Convert to RawTrend objects
            for keyword, data in keyword_scores.items():
                if data['posts'] < 1:
                    continue
                
                avg_velocity = sum(data['velocities']) / len(data['velocities']) if data['velocities'] else 0
                
                trends.append(RawTrend(
                    keyword=keyword,
                    source=TrendSourceType.REDDIT,
                    raw_score=data['total_score'],
                    velocity=avg_velocity,
                    metadata={
                        'post_count': data['posts'],
                        'max_upvotes': data['max_upvotes'],
                        'sources': data['sources'][:5],  # Limit metadata size
                    },
                ))
            
            # Sort by score and limit
            trends = sorted(trends, key=lambda t: t.raw_score, reverse=True)[:limit]
            
            logger.info(f"Fetched {len(trends)} trends from Reddit ({len(self.subreddits)} subreddits)")
            return trends
            
        except Exception as e:
            if 'ratelimit' in str(e).lower():
                raise RateLimitError(TrendSourceType.REDDIT, retry_after=60)
            raise TrendSourceError(
                TrendSourceType.REDDIT,
                f"Failed to fetch trends: {e}",
                cause=e
            )
    
    def _extract_keywords(self, text: str) -> Set[str]:
        """
        Extract meaningful keywords from text.
        
        Removes common words and returns significant terms.
        """
        # Remove special characters, keep alphanumeric and spaces
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        words = text.split()
        
        # Common stop words to filter out
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'it', 'this', 'that', 'from', 'as', 'are',
            'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do',
            'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
            'must', 'can', 'just', 'now', 'new', 'like', 'get', 'got', 'i', 'you',
            'we', 'they', 'my', 'your', 'our', 'their', 'what', 'which', 'who',
            'when', 'where', 'why', 'how', 'all', 'each', 'every', 'both', 'few',
            'more', 'most', 'other', 'some', 'such', 'only', 'own', 'same', 'so',
            'than', 'too', 'very', 'just', 'also', 'back', 'after', 'before',
            'here', 'there', 'out', 'up', 'down', 'about', 'into', 'over',
        }
        
        # Keep words that are:
        # - Not stop words
        # - At least 3 characters
        # - Not purely numeric
        keywords = {
            word for word in words
            if word not in stop_words
            and len(word) >= 3
            and not word.isnumeric()
        }
        
        # Also extract 2-grams for compound terms
        for i in range(len(words) - 1):
            if words[i] not in stop_words and words[i+1] not in stop_words:
                bigram = f"{words[i]} {words[i+1]}"
                if len(bigram) >= 7:  # Minimum length for bigrams
                    keywords.add(bigram)
        
        return keywords
    
    def _find_opportunities(self, text: str) -> Set[str]:
        """
        Find keywords near opportunity-indicating phrases.
        
        Returns keywords that appear in contexts suggesting
        unmet user needs.
        """
        text_lower = text.lower()
        opportunities = set()
        
        for phrase in self.OPPORTUNITY_KEYWORDS:
            if phrase in text_lower:
                # Extract the context around the phrase
                idx = text_lower.find(phrase)
                context = text_lower[max(0, idx-50):min(len(text_lower), idx+len(phrase)+50)]
                
                # Extract keywords from this context
                keywords = self._extract_keywords(context)
                opportunities.update(keywords)
        
        return opportunities
    
    def _calculate_post_score(self, post, velocity: float) -> float:
        """
        Calculate a composite score for a Reddit post.
        
        Factors:
        - Upvotes (log scale to normalize)
        - Upvote ratio
        - Comment engagement
        - Velocity (upvotes per hour)
        - Awards
        """
        import math
        
        # Base score from upvotes (log scale)
        upvote_score = math.log10(max(1, post.score)) * 20
        
        # Ratio bonus (high ratio = quality content)
        ratio_bonus = post.upvote_ratio * 20
        
        # Comment engagement
        comment_score = min(30, math.log10(max(1, post.num_comments)) * 15)
        
        # Velocity bonus
        velocity_bonus = min(20, velocity * 2)
        
        # Award bonus
        award_count = getattr(post, 'total_awards_received', 0)
        award_bonus = min(10, award_count * 2)
        
        return upvote_score + ratio_bonus + comment_score + velocity_bonus + award_bonus
    
    def normalize_score(self, raw_score: float) -> float:
        """
        Normalize Reddit score to 0-1 range.
        
        Reddit scores can vary wildly, so we use log normalization.
        """
        import math
        # Assume max reasonable score is ~1000
        normalized = math.log10(max(1, raw_score)) / 3.0
        return min(1.0, max(0.0, normalized))
