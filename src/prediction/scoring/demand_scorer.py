"""
Demand Scorer - Evaluates market interest for trend intersections.

This module calculates a demand score based on trend volume, velocity,
geographic distribution, and temporal patterns. Higher scores indicate
stronger market interest and app development potential.

Scoring Factors:
    - Volume: Raw search/engagement volume
    - Velocity: Rate of change (trending up/down)
    - Geographic Spread: Number of regions showing interest
    - Temporal Consistency: Sustained vs flash-in-pan interest

Usage:
    from src.prediction.scoring.demand_scorer import DemandScorer
    
    scorer = DemandScorer()
    score = scorer.calculate(trend_data_list)
    print(f"Demand: {score.value:.2f} (confidence: {score.confidence:.2f})")
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
from enum import Enum


class DemandTier(Enum):
    """Demand classification tiers."""
    VIRAL = "viral"           # > 90th percentile
    HIGH = "high"             # 70-90th percentile  
    MODERATE = "moderate"     # 40-70th percentile
    LOW = "low"               # 10-40th percentile
    MINIMAL = "minimal"       # < 10th percentile


@dataclass
class TrendMetrics:
    """Normalized metrics for a single trend."""
    trend_id: str
    keyword: str
    volume: float               # Normalized 0-1
    velocity: float             # Rate of change, can be negative
    geographic_spread: int      # Number of regions
    data_points: int            # Number of temporal observations
    source: str                 # Origin platform
    
    @property
    def recency_weight(self) -> float:
        """Weight factor based on data recency."""
        # More recent trends get higher weight
        return 1.0  # Placeholder - would calculate from timestamps


@dataclass
class DemandScore:
    """
    Comprehensive demand score with confidence metrics.
    
    Attributes:
        value: Primary demand score (0.0 - 1.0)
        confidence: Statistical confidence in the score (0.0 - 1.0)
        tier: Classification tier for quick filtering
        volume_component: Contribution from raw volume
        velocity_component: Contribution from trend velocity
        spread_component: Contribution from geographic distribution
        consistency_component: Contribution from temporal consistency
        sample_size: Number of data points used in calculation
        metadata: Additional scoring context
    """
    value: float
    confidence: float
    tier: DemandTier
    volume_component: float
    velocity_component: float
    spread_component: float
    consistency_component: float
    sample_size: int
    metadata: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate score ranges."""
        self.value = max(0.0, min(1.0, self.value))
        self.confidence = max(0.0, min(1.0, self.confidence))
    
    def to_dict(self) -> Dict:
        """Serialize score to dictionary."""
        return {
            "value": self.value,
            "confidence": self.confidence,
            "tier": self.tier.value,
            "components": {
                "volume": self.volume_component,
                "velocity": self.velocity_component,
                "spread": self.spread_component,
                "consistency": self.consistency_component,
            },
            "sample_size": self.sample_size,
            "metadata": self.metadata,
        }


class DemandScorer:
    """
    Calculates market demand score for trend intersections.
    
    The demand score is a weighted combination of:
    - Volume (40%): Raw engagement/search volume
    - Velocity (30%): Growth rate and momentum
    - Geographic Spread (15%): Regional distribution
    - Temporal Consistency (15%): Sustained interest patterns
    
    Attributes:
        volume_weight: Weight for volume component
        velocity_weight: Weight for velocity component
        spread_weight: Weight for geographic spread
        consistency_weight: Weight for temporal consistency
        min_confidence_samples: Minimum samples for high confidence
        
    Example:
        >>> scorer = DemandScorer()
        >>> metrics = [
        ...     TrendMetrics("t1", "ai tools", 0.8, 0.5, 12, 30, "google"),
        ...     TrendMetrics("t2", "productivity", 0.6, 0.3, 8, 30, "reddit"),
        ... ]
        >>> score = scorer.calculate(metrics)
        >>> print(f"Demand: {score.tier.value}")
        Demand: high
    """
    
    # Component weights (must sum to 1.0)
    DEFAULT_WEIGHTS = {
        "volume": 0.40,
        "velocity": 0.30,
        "spread": 0.15,
        "consistency": 0.15,
    }
    
    # Minimum samples for confidence thresholds
    MIN_HIGH_CONFIDENCE = 20
    MIN_MEDIUM_CONFIDENCE = 10
    MIN_LOW_CONFIDENCE = 5
    
    # Tier thresholds
    TIER_THRESHOLDS = {
        DemandTier.VIRAL: 0.90,
        DemandTier.HIGH: 0.70,
        DemandTier.MODERATE: 0.40,
        DemandTier.LOW: 0.10,
    }
    
    def __init__(
        self,
        weights: Optional[Dict[str, float]] = None,
        min_confidence_samples: int = 5,
    ):
        """
        Initialize the demand scorer.
        
        Args:
            weights: Custom component weights (must sum to 1.0)
            min_confidence_samples: Minimum samples for any confidence score
        """
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self.min_confidence_samples = min_confidence_samples
        
        # Validate weights
        weight_sum = sum(self.weights.values())
        if not np.isclose(weight_sum, 1.0):
            raise ValueError(f"Weights must sum to 1.0, got {weight_sum}")
    
    def calculate(
        self,
        trends: List[TrendMetrics],
        boost_factors: Optional[Dict[str, float]] = None,
    ) -> DemandScore:
        """
        Calculate composite demand score from trend metrics.
        
        Args:
            trends: List of trend metrics to evaluate
            boost_factors: Optional multipliers for specific components
            
        Returns:
            DemandScore with value, confidence, and component breakdown
        """
        if not trends:
            return self._empty_score()
        
        # Calculate component scores
        volume_score = self._calculate_volume_component(trends)
        velocity_score = self._calculate_velocity_component(trends)
        spread_score = self._calculate_spread_component(trends)
        consistency_score = self._calculate_consistency_component(trends)
        
        # Apply boost factors if provided
        if boost_factors:
            volume_score *= boost_factors.get("volume", 1.0)
            velocity_score *= boost_factors.get("velocity", 1.0)
            spread_score *= boost_factors.get("spread", 1.0)
            consistency_score *= boost_factors.get("consistency", 1.0)
        
        # Clamp components to valid range
        volume_score = max(0.0, min(1.0, volume_score))
        velocity_score = max(0.0, min(1.0, velocity_score))
        spread_score = max(0.0, min(1.0, spread_score))
        consistency_score = max(0.0, min(1.0, consistency_score))
        
        # Calculate weighted composite
        composite = (
            volume_score * self.weights["volume"] +
            velocity_score * self.weights["velocity"] +
            spread_score * self.weights["spread"] +
            consistency_score * self.weights["consistency"]
        )
        
        # Calculate confidence based on sample size and variance
        confidence = self._calculate_confidence(trends)
        
        # Determine tier
        tier = self._classify_tier(composite)
        
        # Calculate total sample size
        sample_size = sum(t.data_points for t in trends)
        
        return DemandScore(
            value=composite,
            confidence=confidence,
            tier=tier,
            volume_component=volume_score,
            velocity_component=velocity_score,
            spread_component=spread_score,
            consistency_component=consistency_score,
            sample_size=sample_size,
            metadata={
                "trend_count": len(trends),
                "sources": list(set(t.source for t in trends)),
            },
        )
    
    def _calculate_volume_component(self, trends: List[TrendMetrics]) -> float:
        """
        Calculate volume component score.
        
        Uses weighted average of trend volumes with recency weighting.
        """
        if not trends:
            return 0.0
        
        # Weight by recency and data quality
        weights = [t.recency_weight * t.data_points for t in trends]
        total_weight = sum(weights)
        
        if total_weight == 0:
            return np.mean([t.volume for t in trends])
        
        weighted_volume = sum(
            t.volume * w for t, w in zip(trends, weights)
        ) / total_weight
        
        return weighted_volume
    
    def _calculate_velocity_component(self, trends: List[TrendMetrics]) -> float:
        """
        Calculate velocity component score.
        
        Positive velocity indicates growth, normalized to 0-1 range.
        Uses sigmoid transformation to handle extreme values.
        """
        if not trends:
            return 0.0
        
        velocities = [t.velocity for t in trends]
        avg_velocity = np.mean(velocities)
        
        # Sigmoid transformation: maps (-∞, +∞) to (0, 1)
        # Neutral (0 velocity) maps to 0.5
        # Scale factor controls sensitivity
        scale = 2.0
        normalized = 1 / (1 + np.exp(-avg_velocity * scale))
        
        return normalized
    
    def _calculate_spread_component(self, trends: List[TrendMetrics]) -> float:
        """
        Calculate geographic spread component.
        
        More regions showing interest = higher score.
        Normalized against expected maximum spread.
        """
        if not trends:
            return 0.0
        
        # Max expected regions (approximate global coverage)
        MAX_REGIONS = 50
        
        # Use max spread across all trends
        max_spread = max(t.geographic_spread for t in trends)
        
        # Logarithmic scaling for diminishing returns
        # log(1 + spread) / log(1 + MAX_REGIONS)
        normalized = np.log1p(max_spread) / np.log1p(MAX_REGIONS)
        
        return min(1.0, normalized)
    
    def _calculate_consistency_component(
        self, 
        trends: List[TrendMetrics],
    ) -> float:
        """
        Calculate temporal consistency component.
        
        Rewards sustained interest over flash-in-pan spikes.
        Based on volume variance and data point coverage.
        """
        if not trends:
            return 0.0
        
        # More data points = more consistent tracking
        total_points = sum(t.data_points for t in trends)
        
        # Expected points for "good" coverage (e.g., 30 days of data)
        EXPECTED_POINTS = 30
        
        coverage_score = min(1.0, total_points / (EXPECTED_POINTS * len(trends)))
        
        # Low variance in volumes = consistent interest
        volumes = [t.volume for t in trends]
        if len(volumes) > 1:
            variance = np.var(volumes)
            # Lower variance = higher consistency
            variance_score = 1 / (1 + variance * 4)  # Scale factor for sensitivity
        else:
            variance_score = 0.5  # Neutral for single trend
        
        # Combine coverage and variance
        return (coverage_score * 0.6 + variance_score * 0.4)
    
    def _calculate_confidence(self, trends: List[TrendMetrics]) -> float:
        """
        Calculate confidence score based on data quality.
        
        Factors:
        - Sample size
        - Source diversity
        - Data point coverage
        """
        total_points = sum(t.data_points for t in trends)
        unique_sources = len(set(t.source for t in trends))
        
        # Sample size confidence
        if total_points >= self.MIN_HIGH_CONFIDENCE * len(trends):
            sample_confidence = 1.0
        elif total_points >= self.MIN_MEDIUM_CONFIDENCE * len(trends):
            sample_confidence = 0.7
        elif total_points >= self.MIN_LOW_CONFIDENCE * len(trends):
            sample_confidence = 0.4
        else:
            sample_confidence = 0.2
        
        # Source diversity confidence (max 4 unique sources expected)
        source_confidence = min(1.0, unique_sources / 4)
        
        # Combined confidence
        return sample_confidence * 0.7 + source_confidence * 0.3
    
    def _classify_tier(self, score: float) -> DemandTier:
        """Classify score into demand tier."""
        for tier, threshold in self.TIER_THRESHOLDS.items():
            if score >= threshold:
                return tier
        return DemandTier.MINIMAL
    
    def _empty_score(self) -> DemandScore:
        """Return empty score for no data case."""
        return DemandScore(
            value=0.0,
            confidence=0.0,
            tier=DemandTier.MINIMAL,
            volume_component=0.0,
            velocity_component=0.0,
            spread_component=0.0,
            consistency_component=0.0,
            sample_size=0,
            metadata={"error": "no_trends_provided"},
        )
    
    def batch_calculate(
        self,
        trend_groups: Dict[str, List[TrendMetrics]],
    ) -> Dict[str, DemandScore]:
        """
        Calculate demand scores for multiple intersection candidates.
        
        Args:
            trend_groups: Dictionary mapping candidate ID to trend list
            
        Returns:
            Dictionary mapping candidate ID to DemandScore
        """
        return {
            candidate_id: self.calculate(trends)
            for candidate_id, trends in trend_groups.items()
        }
