"""
TrendWeaver Intersection Detection Engine
Detects where multiple micro-trends converge into app opportunities

@architecture Prediction Engine Layer
@scoring Composite: Demand (0.4) + Feasibility (0.35) + Uniqueness (0.25)
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Tuple
from datetime import datetime
import hashlib
import logging
import numpy as np

from .bloom_matcher import BloomTrendMatcher

logger = logging.getLogger(__name__)


@dataclass
class TrendData:
    """
    Trend data captured from external sources.
    
    Attributes:
        keyword: Primary trend keyword
        source: Origin platform (google, reddit, news, mastodon)
        volume: Search/engagement volume
        velocity: Rate of change over time (positive = growing)
        embedding: 384-dim semantic embedding
        captured_at: Timestamp when trend was captured
    """
    keyword: str
    source: str
    volume: int
    velocity: float
    embedding: Optional[np.ndarray] = None
    captured_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if self.embedding is not None:
            self.embedding = np.asarray(self.embedding, dtype=np.float32)


@dataclass
class ScoreBreakdown:
    """Detailed scoring breakdown for an intersection."""
    demand: float       # 0-1, weight: 0.4
    feasibility: float  # 0-1, weight: 0.35
    uniqueness: float   # 0-1, weight: 0.25
    composite: float    # Weighted sum
    
    # Component details
    volume_score: float = 0.0
    velocity_score: float = 0.0
    source_diversity: float = 0.0
    template_match: float = 0.0
    competition_score: float = 0.0


@dataclass
class IntersectionCandidate:
    """
    A detected trend intersection representing an app opportunity.
    
    Intersection requirements per spec:
    - Minimum 2 trends
    - Maximum 5 trends  
    - Average cosine similarity >= 0.75
    - Composite score >= 0.6 for approval
    """
    id: str
    trends: List[TrendData]
    category_id: str
    category_name: str
    
    # Scoring
    scores: ScoreBreakdown
    
    # Semantic analysis
    combined_keywords: List[str] = field(default_factory=list)
    centroid_embedding: Optional[np.ndarray] = None
    avg_similarity: float = 0.0
    
    # Suggested template based on category
    suggested_template: Optional[str] = None
    
    # Timestamps
    detected_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if self.centroid_embedding is not None:
            self.centroid_embedding = np.asarray(self.centroid_embedding, dtype=np.float32)


class IntersectionDetector:
    """
    Detects where multiple micro-trends converge into app opportunities.
    
    Pipeline:
    1. Group trends by Bloom filter category matches
    2. Find clusters where multiple trends intersect
    3. Score each intersection by demand/feasibility/uniqueness
    4. Return top-K candidates sorted by composite score
    
    Scoring weights (per spec):
    - Demand Score: 40% (volume, velocity, source diversity)
    - Feasibility Score: 35% (template availability, complexity)
    - Uniqueness Score: 25% (competition analysis, market gap)
    """
    
    # Scoring weights
    WEIGHT_DEMAND = 0.40
    WEIGHT_FEASIBILITY = 0.35
    WEIGHT_UNIQUENESS = 0.25
    
    # Thresholds
    MIN_TRENDS_FOR_INTERSECTION = 2
    MAX_TRENDS_FOR_INTERSECTION = 5
    SIMILARITY_THRESHOLD = 0.75
    MIN_COMPOSITE_SCORE = 0.6
    
    # Template mapping
    CATEGORY_TEMPLATE_MAP = {
        'personalization': 'wallpaper-static',
        'live_wallpaper': 'wallpaper-live',
        'tools': 'utility-single',
        'productivity': 'utility-single',
        'wear_os': 'watchface-wearos',
        'watch_face': 'watchface-wearos',
        'music': 'soundboard',
        'sound': 'soundboard',
    }
    
    def __init__(
        self,
        bloom_matcher: BloomTrendMatcher,
        min_trends: int = 2,
        similarity_threshold: float = 0.75
    ):
        """
        Initialize intersection detector.
        
        Args:
            bloom_matcher: Configured BloomTrendMatcher instance
            min_trends: Minimum trends for valid intersection
            similarity_threshold: Minimum cosine similarity
        """
        self.bloom_matcher = bloom_matcher
        self.min_trends = min_trends
        self.threshold = similarity_threshold
        
        logger.info(f"IntersectionDetector initialized (min_trends={min_trends}, threshold={similarity_threshold})")
    
    def detect_intersections(
        self,
        trends: List[TrendData],
        max_results: int = 10
    ) -> List[IntersectionCandidate]:
        """
        Main detection pipeline.
        
        Args:
            trends: List of TrendData from various sources
            max_results: Maximum number of intersections to return
        
        Returns:
            List of IntersectionCandidate sorted by composite score descending
        """
        if len(trends) < self.min_trends:
            logger.warning(f"Insufficient trends: {len(trends)} < {self.min_trends}")
            return []
        
        logger.info(f"Detecting intersections from {len(trends)} trends")
        
        # Step 1: Bloom filter matching
        trend_tuples = [(t.keyword, t.volume) for t in trends]
        matches = self.bloom_matcher.find_intersections(
            trend_tuples,
            threshold=self.threshold
        )
        
        if not matches:
            logger.info("No Bloom filter matches found")
            return []
        
        logger.debug(f"Bloom filter returned {len(matches)} matches")
        
        # Step 2: Group by category
        category_trends: Dict[str, List[TrendData]] = {}
        trend_map = {t.keyword: t for t in trends}
        
        for keyword, cat_id, score in matches:
            if cat_id not in category_trends:
                category_trends[cat_id] = []
            if keyword in trend_map:
                trend_data = trend_map[keyword]
                if trend_data not in category_trends[cat_id]:
                    category_trends[cat_id].append(trend_data)
        
        # Step 3: Filter to valid intersections and score
        intersections: List[IntersectionCandidate] = []
        
        for cat_id, cat_trends in category_trends.items():
            # Check minimum trend count
            if len(cat_trends) < self.min_trends:
                continue
            
            # Limit to max trends
            if len(cat_trends) > self.MAX_TRENDS_FOR_INTERSECTION:
                # Take top by volume
                cat_trends = sorted(cat_trends, key=lambda t: t.volume, reverse=True)
                cat_trends = cat_trends[:self.MAX_TRENDS_FOR_INTERSECTION]
            
            # Score this intersection
            scores = self._compute_scores(cat_trends, cat_id)
            
            # Check minimum composite score
            if scores.composite < self.MIN_COMPOSITE_SCORE:
                continue
            
            # Build candidate
            candidate = IntersectionCandidate(
                id=self._generate_id(cat_trends),
                trends=cat_trends,
                category_id=cat_id,
                category_name=self._get_category_name(cat_id),
                scores=scores,
                combined_keywords=[t.keyword for t in cat_trends],
                centroid_embedding=self._compute_centroid(cat_trends),
                avg_similarity=self._compute_avg_similarity(cat_trends),
                suggested_template=self._suggest_template(cat_id),
                detected_at=datetime.now()
            )
            
            intersections.append(candidate)
        
        # Step 4: Sort by composite score and return top-K
        intersections.sort(key=lambda x: x.scores.composite, reverse=True)
        result = intersections[:max_results]
        
        logger.info(f"Detected {len(result)} valid intersections")
        return result
    
    def _compute_scores(
        self,
        trends: List[TrendData],
        category_id: str
    ) -> ScoreBreakdown:
        """
        Compute demand, feasibility, and uniqueness scores.
        
        Scoring components:
        - Demand: volume + velocity + source diversity
        - Feasibility: template availability + estimated complexity
        - Uniqueness: inverse competition metric
        """
        # ============ Demand Score (0.4) ============
        # Volume score: normalized log volume
        volumes = [t.volume for t in trends]
        avg_volume = np.mean(volumes)
        volume_score = min(1.0, np.log1p(avg_volume) / 10)  # Normalize to 0-1
        
        # Velocity score: positive velocity is good
        velocities = [t.velocity for t in trends]
        avg_velocity = np.mean(velocities)
        velocity_score = min(1.0, max(0.0, (avg_velocity + 1) / 2))  # Normalize -1 to 1 -> 0 to 1
        
        # Source diversity: more sources = higher score
        sources = set(t.source for t in trends)
        source_diversity = min(1.0, len(sources) / 4)  # Max 4 sources
        
        demand = (volume_score * 0.4 + velocity_score * 0.4 + source_diversity * 0.2)
        
        # ============ Feasibility Score (0.35) ============
        # Template match: do we have a template for this category?
        template = self._suggest_template(category_id)
        template_match = 1.0 if template else 0.5
        
        # Complexity: fewer trends = simpler app = higher score
        complexity_score = 1.0 - (len(trends) - 2) / 3  # 2 trends = 1.0, 5 trends = 0.0
        
        feasibility = (template_match * 0.6 + complexity_score * 0.4)
        
        # ============ Uniqueness Score (0.25) ============
        # Competition score: inverse of market saturation
        # TODO: Integrate with actual Play Store competition data
        competition_score = 0.7  # Placeholder - assume moderate uniqueness
        
        uniqueness = competition_score
        
        # ============ Composite Score ============
        composite = (
            demand * self.WEIGHT_DEMAND +
            feasibility * self.WEIGHT_FEASIBILITY +
            uniqueness * self.WEIGHT_UNIQUENESS
        )
        
        return ScoreBreakdown(
            demand=demand,
            feasibility=feasibility,
            uniqueness=uniqueness,
            composite=composite,
            volume_score=volume_score,
            velocity_score=velocity_score,
            source_diversity=source_diversity,
            template_match=template_match,
            competition_score=competition_score
        )
    
    def _generate_id(self, trends: List[TrendData]) -> str:
        """Generate unique ID from trend keywords."""
        keywords = sorted([t.keyword.lower() for t in trends])
        content = '|'.join(keywords)
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def _get_category_name(self, category_id: str) -> str:
        """Get category name from Bloom matcher."""
        sig = self.bloom_matcher.get_category(category_id)
        return sig.name if sig else category_id
    
    def _suggest_template(self, category_id: str) -> Optional[str]:
        """Suggest app template based on category."""
        cat_lower = category_id.lower()
        
        for key, template in self.CATEGORY_TEMPLATE_MAP.items():
            if key in cat_lower:
                return template
        
        # Default template
        return 'utility-single'
    
    def _compute_centroid(self, trends: List[TrendData]) -> Optional[np.ndarray]:
        """Compute centroid embedding from trend embeddings."""
        embeddings = [t.embedding for t in trends if t.embedding is not None]
        
        if not embeddings:
            return None
        
        centroid = np.mean(embeddings, axis=0)
        centroid = centroid / (np.linalg.norm(centroid) + 1e-8)
        return centroid.astype(np.float32)
    
    def _compute_avg_similarity(self, trends: List[TrendData]) -> float:
        """Compute average pairwise cosine similarity."""
        embeddings = [t.embedding for t in trends if t.embedding is not None]
        
        if len(embeddings) < 2:
            return 0.0
        
        # Normalize
        embeddings = np.array(embeddings)
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-8
        normalized = embeddings / norms
        
        # Compute pairwise similarities
        similarity_matrix = np.dot(normalized, normalized.T)
        
        # Get upper triangle (excluding diagonal)
        n = len(embeddings)
        upper_indices = np.triu_indices(n, k=1)
        similarities = similarity_matrix[upper_indices]
        
        return float(np.mean(similarities)) if len(similarities) > 0 else 0.0


if __name__ == '__main__':
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Initialize matcher
    matcher = BloomTrendMatcher()
    matcher.register_category('personalization', 'Personalization', 
                              ['wallpaper', 'theme', 'icon', 'background', 'aesthetic'])
    matcher.register_category('tools', 'Tools & Productivity',
                              ['timer', 'calculator', 'converter', 'utility', 'tool'])
    
    # Create test trends
    trends = [
        TrendData('dark aesthetic', 'google', 5000, 0.3),
        TrendData('minimal wallpaper', 'reddit', 3000, 0.5),
        TrendData('productivity timer', 'google', 2000, 0.2),
    ]
    
    # Detect intersections
    detector = IntersectionDetector(matcher)
    results = detector.detect_intersections(trends)
    
    for r in results:
        print(f"\n{r.category_name}:")
        print(f"  Trends: {r.combined_keywords}")
        print(f"  Composite Score: {r.scores.composite:.3f}")
        print(f"  Template: {r.suggested_template}")
