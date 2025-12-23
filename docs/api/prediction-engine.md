# Prediction Engine API Reference

This document provides a complete API reference for TrendWeaver's Python prediction engine, including all modules, classes, and functions.

## Module Overview

```
src/prediction/
├── sources/           # Trend data collection
│   ├── base.py        # Abstract base class
│   ├── google_trends.py
│   ├── reddit.py
│   ├── news_api.py
│   └── mastodon.py
├── intersection/      # Bloom matching & detection
│   ├── bloom_matcher.py
│   └── intersection_detector.py
├── scoring/           # Opportunity scoring
│   ├── demand_scorer.py
│   ├── feasibility_scorer.py
│   ├── uniqueness_scorer.py
│   └── composite_scorer.py
└── spec_generator/    # App specification
    └── claude_client.py
```

---

## Trend Sources (`sources/`)

### `base.py` — Base Classes

#### `TrendSourceType` (Enum)

Enumeration of supported trend data sources.

```python
class TrendSourceType(Enum):
    GOOGLE_TRENDS = "google_trends"
    REDDIT = "reddit"
    NEWS_API = "news_api"
    MASTODON = "mastodon"
```

#### `RawTrend` (Dataclass)

Raw trend data from any source before normalization.

```python
@dataclass
class RawTrend:
    keyword: str              # The trending term or phrase
    source: TrendSourceType   # Origin of the trend data
    raw_score: float          # Source-specific score (to be normalized)
    velocity: float = 0.0     # Rate of change in popularity
    metadata: Dict[str, Any]  # Source-specific additional data
    captured_at: datetime     # When this trend was captured
```

**Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `to_dict()` | `Dict[str, Any]` | Convert to dictionary for serialization |
| `from_dict(data)` | `RawTrend` | Create from dictionary (class method) |

#### `TrendSource` (Abstract Base Class)

Abstract base class for all trend data sources.

```python
class TrendSource(ABC):
    @abstractmethod
    async def fetch_trends(
        self,
        limit: int = 50,
        geo: str = 'US',
        **kwargs
    ) -> List[RawTrend]:
        """Fetch current trending topics from this source."""
        
    @abstractmethod
    def get_source_type(self) -> TrendSourceType:
        """Return the source type enum."""
        
    @abstractmethod
    async def is_available(self) -> bool:
        """Check if the source is configured and accessible."""
```

---

### `google_trends.py` — Google Trends Source

#### `GoogleTrendsSource`

Fetches trending topics from Google Trends using pytrends.

```python
class GoogleTrendsSource(TrendSource):
    def __init__(
        self,
        geo: str = 'US',
        timeframe: str = 'now 7-d',
        tz: int = 360
    ):
        """
        Initialize Google Trends source.
        
        Args:
            geo: Geographic region code (e.g., 'US', 'GB')
            timeframe: Time range ('now 1-H', 'now 7-d', 'today 1-m')
            tz: Timezone offset in minutes
        """
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `fetch_trends()` | `limit: int = 50` | `List[RawTrend]` | Fetch current Google Trends |
| `get_related_queries(keyword)` | `keyword: str` | `List[str]` | Get related search queries |
| `get_interest_over_time(keywords)` | `keywords: List[str]` | `pd.DataFrame` | Historical interest data |

**Example:**

```python
source = GoogleTrendsSource(geo='US', timeframe='now 7-d')
trends = await source.fetch_trends(limit=50)

for trend in trends:
    print(f"{trend.keyword}: score={trend.raw_score}, velocity={trend.velocity}")
```

---

### `reddit.py` — Reddit Source

#### `RedditSource`

Fetches trending topics from Reddit subreddits using PRAW.

```python
class RedditSource(TrendSource):
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        user_agent: str = 'TrendWeaver/1.0',
        subreddits: List[str] = None
    ):
        """
        Initialize Reddit source.
        
        Args:
            client_id: Reddit API client ID
            client_secret: Reddit API client secret
            user_agent: User agent string for API requests
            subreddits: List of subreddits to scan
        """
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `fetch_trends()` | `limit: int = 100` | `List[RawTrend]` | Fetch trending posts |
| `get_hot_posts(subreddit)` | `subreddit: str` | `List[RawTrend]` | Get hot posts from subreddit |
| `get_rising_posts(subreddit)` | `subreddit: str` | `List[RawTrend]` | Get rising posts |

---

### `news_api.py` — NewsAPI Source

#### `NewsAPISource`

Fetches trending news articles from NewsAPI.

```python
class NewsAPISource(TrendSource):
    def __init__(
        self,
        api_key: str,
        categories: List[str] = None,
        country: str = 'us'
    ):
        """
        Initialize NewsAPI source.
        
        Args:
            api_key: NewsAPI API key
            categories: Categories to fetch (technology, entertainment, etc.)
            country: Country code for top headlines
        """
```

---

### `mastodon.py` — Mastodon Source

#### `MastodonSource`

Fetches trending hashtags from Mastodon instances.

```python
class MastodonSource(TrendSource):
    def __init__(
        self,
        instance_url: str = 'https://mastodon.social',
        access_token: str = None
    ):
        """
        Initialize Mastodon source.
        
        Args:
            instance_url: Mastodon instance URL
            access_token: Optional access token for authenticated requests
        """
```

---

## Intersection Module (`intersection/`)

### `bloom_matcher.py` — Bloom Filter Matching

#### `CategorySignature` (Dataclass)

Signature for a category enabling O(k) trend matching.

```python
@dataclass
class CategorySignature:
    category_id: str                    # Unique identifier
    name: str                           # Human-readable name
    bloom_filter: ScalableBloomFilter   # Keyword Bloom filter
    centroid_embedding: np.ndarray      # 384-dim centroid vector
    keywords: List[str]                 # Original keywords
```

#### `BloomTrendMatcher`

Two-phase trend-to-category matcher using Bloom filters and embeddings.

```python
class BloomTrendMatcher:
    def __init__(self):
        """Initialize with lazy-loaded sentence transformer."""
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `register_category()` | `category_id, name, keywords` | `None` | Register a category with keywords |
| `find_intersections()` | `trends: List[Tuple[str, float]], threshold: float = 0.6` | `List[Tuple[str, str, float]]` | Find trend-category matches |
| `save(path)` | `path: str` | `None` | Save signatures to file |
| `load(path)` | `path: str` | `None` | Load signatures from file |

**Example:**

```python
matcher = BloomTrendMatcher()

# Register categories
matcher.register_category(
    category_id="tech",
    name="Technology",
    keywords=["AI", "machine learning", "software", "app", "coding"]
)

matcher.register_category(
    category_id="fitness",
    name="Fitness",
    keywords=["workout", "exercise", "health", "gym", "training"]
)

# Find intersections
trends = [("AI fitness apps", 1000), ("workout tracking", 800)]
matches = matcher.find_intersections(trends, threshold=0.6)

for keyword, category_id, score in matches:
    print(f"{keyword} → {category_id}: {score:.3f}")
```

**Algorithm Details:**

```
Phase 1: Bloom Pre-Screening (O(k))
├── Generate keyword variations (lowercase, no-space, trigrams)
├── Test against each category's Bloom filter
└── Collect candidates with positive matches

Phase 2: Embedding Refinement (O(d))
├── Encode candidate keywords with MiniLM-L6-v2
├── Compute cosine similarity to category centroid
└── Filter by similarity threshold (default 0.6)
```

---

### `intersection_detector.py` — Intersection Detection

#### `TrendData` (Dataclass)

Complete trend data with embedding.

```python
@dataclass
class TrendData:
    keyword: str
    source: str
    volume: int
    velocity: float
    embedding: np.ndarray
    captured_at: datetime
```

#### `IntersectionCandidate` (Dataclass)

A detected intersection between multiple trends.

```python
@dataclass
class IntersectionCandidate:
    id: str
    trends: List[TrendData]
    category_id: str
    category_name: str
    composite_score: float
    demand_score: float
    feasibility_score: float
    uniqueness_score: float
    detected_at: datetime
```

#### `IntersectionDetector`

Detects where multiple micro-trends converge into app opportunities.

```python
class IntersectionDetector:
    def __init__(
        self,
        bloom_matcher: BloomTrendMatcher,
        scorer: CompositeScorer,
        min_trends_for_intersection: int = 2,
        intersection_threshold: float = 0.7
    ):
        """
        Initialize detector.
        
        Args:
            bloom_matcher: Configured BloomTrendMatcher instance
            scorer: CompositeScorer for opportunity scoring
            min_trends_for_intersection: Minimum trends for valid intersection
            intersection_threshold: Minimum similarity for grouping
        """
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `detect_intersections()` | `trends: List[TrendData], max_results: int = 10` | `List[IntersectionCandidate]` | Detect intersections |
| `cluster_trends()` | `trends: List[TrendData]` | `List[List[TrendData]]` | Group similar trends |
| `score_intersection()` | `trends: List[TrendData], category_id: str` | `IntersectionCandidate` | Score a single intersection |

---

## Scoring Module (`scoring/`)

### `demand_scorer.py` — Demand Scoring

#### `DemandTier` (Enum)

```python
class DemandTier(Enum):
    EXCEPTIONAL = auto()  # 0.85+ - Viral potential
    HIGH = auto()         # 0.70+ - Strong demand
    MODERATE = auto()     # 0.50+ - Average interest
    LOW = auto()          # 0.30+ - Limited demand
    MINIMAL = auto()      # <0.30 - Insufficient demand
```

#### `DemandScore` (Dataclass)

```python
@dataclass
class DemandScore:
    score: float              # Normalized 0-1 score
    tier: DemandTier          # Classification tier
    volume_component: float   # Volume contribution
    velocity_component: float # Growth rate contribution
    confidence: float         # Score confidence
```

#### `DemandScorer`

```python
class DemandScorer:
    def score(
        self,
        trends: List[TrendMetrics],
        category_baseline: float = None
    ) -> DemandScore:
        """
        Calculate demand score from trend metrics.
        
        Args:
            trends: List of trend metrics (volume, velocity, etc.)
            category_baseline: Optional baseline for normalization
            
        Returns:
            DemandScore with normalized score and tier
        """
```

---

### `feasibility_scorer.py` — Feasibility Scoring

#### `FeasibilityTier` (Enum)

```python
class FeasibilityTier(Enum):
    TRIVIAL = auto()      # 0.90+ - Template-ready
    EASY = auto()         # 0.75+ - Minor customization
    MODERATE = auto()     # 0.55+ - Standard development
    CHALLENGING = auto()  # 0.35+ - Significant effort
    DIFFICULT = auto()    # <0.35 - Major development
```

#### `FeasibilityScorer`

```python
class FeasibilityScorer:
    def score(
        self,
        template_type: TemplateType,
        requirements: List[str],
        complexity_factors: Dict[str, Any] = None
    ) -> FeasibilityScore:
        """
        Calculate feasibility score for an app opportunity.
        
        Args:
            template_type: Type of template to use
            requirements: List of required features
            complexity_factors: Additional complexity modifiers
            
        Returns:
            FeasibilityScore with estimated effort
        """
```

---

### `uniqueness_scorer.py` — Uniqueness Scoring

#### `UniquenessLevel` (Enum)

```python
class UniquenessLevel(Enum):
    NOVEL = auto()        # 0.85+ - First mover advantage
    DISTINCTIVE = auto()  # 0.70+ - Clear differentiation
    COMPETITIVE = auto()  # 0.50+ - Some competition
    CROWDED = auto()      # 0.30+ - Many similar apps
    SATURATED = auto()    # <0.30 - Market saturation
```

#### `UniquenessScorer`

```python
class UniquenessScorer:
    def score(
        self,
        keywords: List[str],
        existing_apps: List[ExistingApp] = None,
        market_data: Dict[str, Any] = None
    ) -> UniquenessScore:
        """
        Calculate uniqueness score for an opportunity.
        
        Args:
            keywords: Opportunity keywords
            existing_apps: Known competing apps
            market_data: Additional market intelligence
            
        Returns:
            UniquenessScore with competition analysis
        """
```

---

### `composite_scorer.py` — Composite Scoring

#### `OpportunityTier` (Enum)

```python
class OpportunityTier(Enum):
    EXCEPTIONAL = auto()  # 0.85+ - Rare, high-value
    EXCELLENT = auto()    # 0.75+ - Strong candidates
    PROMISING = auto()    # 0.60+ - Worth considering
    MODERATE = auto()     # 0.45+ - Trade-offs
    MARGINAL = auto()     # 0.30+ - Proceed with caution
    POOR = auto()         # <0.30 - Not recommended
```

#### `CompositeScore` (Dataclass)

```python
@dataclass
class CompositeScore:
    score: float                  # Final composite score (0-1)
    tier: OpportunityTier         # Classification tier
    demand: DemandScore           # Demand component
    feasibility: FeasibilityScore # Feasibility component
    uniqueness: UniquenessScore   # Uniqueness component
    breakdown: ScoreBreakdown     # Weight contributions
    recommendation: Recommendation # Action recommendation
```

#### `CompositeScorer`

```python
class CompositeScorer:
    def __init__(
        self,
        demand_weight: float = 0.4,
        feasibility_weight: float = 0.35,
        uniqueness_weight: float = 0.25
    ):
        """
        Initialize with scoring weights.
        
        Args:
            demand_weight: Weight for demand score (default 0.4)
            feasibility_weight: Weight for feasibility (default 0.35)
            uniqueness_weight: Weight for uniqueness (default 0.25)
        """
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `score()` | `trends, template_type, keywords` | `CompositeScore` | Calculate composite score |
| `batch_score()` | `opportunities: List[...]` | `List[CompositeScore]` | Score multiple opportunities |
| `rank()` | `scores: List[CompositeScore]` | `List[CompositeScore]` | Rank by score descending |

**Example:**

```python
scorer = CompositeScorer(
    demand_weight=0.4,
    feasibility_weight=0.35,
    uniqueness_weight=0.25
)

result = scorer.score(
    trends=trend_metrics,
    template_type=TemplateType.SOUNDBOARD,
    keywords=["cat sounds", "meme audio"]
)

print(f"Score: {result.score:.3f} ({result.tier.name})")
print(f"  Demand: {result.demand.score:.3f}")
print(f"  Feasibility: {result.feasibility.score:.3f}")
print(f"  Uniqueness: {result.uniqueness.score:.3f}")
print(f"Recommendation: {result.recommendation.action}")
```

---

## Spec Generator (`spec_generator/`)

### `claude_client.py` — Claude API Integration

#### `ClaudeClient`

Generates app specifications using Claude 3 Haiku.

```python
class ClaudeClient:
    def __init__(
        self,
        api_key: str,
        model: str = 'claude-3-haiku-20240307'
    ):
        """
        Initialize Claude client.
        
        Args:
            api_key: Anthropic API key
            model: Claude model to use
        """
```

**Methods:**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `generate_spec()` | `intersection: IntersectionCandidate, template: str` | `AppSpec` | Generate app specification |
| `refine_spec()` | `spec: AppSpec, feedback: str` | `AppSpec` | Refine existing spec |

**Example:**

```python
client = ClaudeClient(api_key="sk-ant-...")

spec = await client.generate_spec(
    intersection=candidate,
    template="soundboard"
)

print(f"App Name: {spec.name}")
print(f"Description: {spec.description}")
print(f"Features: {spec.features}")
```

---

## Error Handling

All modules use custom exceptions:

```python
class PredictionError(Exception):
    """Base exception for prediction engine."""

class TrendSourceError(PredictionError):
    """Error fetching from trend source."""

class BloomMatcherError(PredictionError):
    """Error in Bloom filter matching."""

class ScoringError(PredictionError):
    """Error in opportunity scoring."""

class SpecGenerationError(PredictionError):
    """Error generating app spec."""
```

---

## Configuration

The prediction engine reads configuration from `config/`:

```python
from prediction.utils.config import get_config

config = get_config()
print(config.sources.google_trends.enabled)
print(config.scoring.demand_weight)
```

---

## See Also

- [Architecture Overview](../architecture.md)
- [IPC Channels](electron-ipc.md)
- [TypeScript Services](services.md)
