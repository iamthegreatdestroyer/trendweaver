"""
TrendWeaver Composite Scorer Module

This module combines demand, feasibility, and uniqueness scores into a unified
composite score for trend intersection opportunities. It serves as the central
orchestrator for the scoring pipeline.

Architecture:
    CompositeScorer -> DemandScorer    (market interest)
                    -> FeasibilityScorer (technical viability)
                    -> UniquenessScorer  (market differentiation)

The composite score uses configurable weights to balance the importance of each
component based on user preferences or strategy (e.g., prioritize uniqueness
for differentiation vs. demand for proven markets).

Copyright (c) 2024 TrendWeaver Project
Licensed under MIT License
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Dict, List, Optional, Any, Tuple
import logging

from .demand_scorer import DemandScorer, DemandScore, TrendMetrics, DemandTier
from .feasibility_scorer import (
    FeasibilityScorer, 
    FeasibilityScore, 
    FeasibilityTier,
    TemplateType
)
from .uniqueness_scorer import (
    UniquenessScorer, 
    UniquenessScore, 
    UniquenessLevel,
    ExistingApp
)


logger = logging.getLogger(__name__)


class OpportunityTier(Enum):
    """
    Classification tiers for overall opportunity quality.
    
    Tier thresholds are based on composite score ranges that account for
    the balance of demand, feasibility, and uniqueness factors.
    """
    EXCEPTIONAL = auto()    # 0.85+ - Rare, high-value opportunities
    EXCELLENT = auto()      # 0.75+ - Strong candidates for development
    PROMISING = auto()      # 0.60+ - Good opportunities worth considering
    MODERATE = auto()       # 0.45+ - Average opportunities with trade-offs
    MARGINAL = auto()       # 0.30+ - Below average, proceed with caution
    POOR = auto()           # <0.30 - Not recommended for development
    
    @classmethod
    def from_score(cls, score: float) -> "OpportunityTier":
        """Determine tier from composite score value."""
        if score >= 0.85:
            return cls.EXCEPTIONAL
        elif score >= 0.75:
            return cls.EXCELLENT
        elif score >= 0.60:
            return cls.PROMISING
        elif score >= 0.45:
            return cls.MODERATE
        elif score >= 0.30:
            return cls.MARGINAL
        else:
            return cls.POOR


@dataclass
class ScoreBreakdown:
    """
    Detailed breakdown of how each component contributed to the final score.
    
    This provides transparency into the scoring decision and allows users
    to understand which factors drove the overall assessment.
    """
    demand_contribution: float          # Weighted demand component
    feasibility_contribution: float     # Weighted feasibility component
    uniqueness_contribution: float      # Weighted uniqueness component
    demand_weight_used: float           # Actual weight applied to demand
    feasibility_weight_used: float      # Actual weight applied to feasibility
    uniqueness_weight_used: float       # Actual weight applied to uniqueness
    
    @property
    def total(self) -> float:
        """Sum of all weighted contributions."""
        return (
            self.demand_contribution + 
            self.feasibility_contribution + 
            self.uniqueness_contribution
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "demand_contribution": self.demand_contribution,
            "feasibility_contribution": self.feasibility_contribution,
            "uniqueness_contribution": self.uniqueness_contribution,
            "demand_weight_used": self.demand_weight_used,
            "feasibility_weight_used": self.feasibility_weight_used,
            "uniqueness_weight_used": self.uniqueness_weight_used,
            "total": self.total
        }


@dataclass
class RiskAssessment:
    """
    Risk factors identified during scoring that could impact development success.
    """
    overall_risk_level: str             # "low", "medium", "high", "critical"
    risk_factors: List[str]             # List of identified risks
    mitigations: List[str]              # Suggested risk mitigations
    confidence_impact: float            # How risks affect confidence (0-1 penalty)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "overall_risk_level": self.overall_risk_level,
            "risk_factors": self.risk_factors,
            "mitigations": self.mitigations,
            "confidence_impact": self.confidence_impact
        }


@dataclass
class Recommendation:
    """
    Actionable recommendation based on composite scoring analysis.
    """
    action: str                         # "proceed", "consider", "delay", "avoid"
    reasoning: str                      # Explanation for the recommendation
    priority: int                       # 1-10, higher = more urgent/important
    suggested_next_steps: List[str]     # Concrete actions to take
    estimated_roi: Optional[str]        # Qualitative ROI estimate
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "action": self.action,
            "reasoning": self.reasoning,
            "priority": self.priority,
            "suggested_next_steps": self.suggested_next_steps,
            "estimated_roi": self.estimated_roi
        }


@dataclass
class CompositeScore:
    """
    Unified score combining demand, feasibility, and uniqueness assessments.
    
    This is the primary output of the CompositeScorer and contains all
    information needed to evaluate a trend intersection opportunity.
    
    Attributes:
        composite: The weighted composite score (0.0-1.0)
        confidence: Overall confidence in the assessment (0.0-1.0)
        tier: Classification of the opportunity quality
        demand: Full demand score details
        feasibility: Full feasibility score details
        uniqueness: Full uniqueness score details
        breakdown: How each component contributed to the final score
        risk_assessment: Identified risks and mitigations
        recommendation: Actionable next steps
        category_id: The category/niche this opportunity belongs to
        trends_analyzed: Number of trends that were scored
        timestamp: When this score was calculated
        metadata: Additional context-specific data
    """
    composite: float
    confidence: float
    tier: OpportunityTier
    demand: DemandScore
    feasibility: FeasibilityScore
    uniqueness: UniquenessScore
    breakdown: ScoreBreakdown
    risk_assessment: RiskAssessment
    recommendation: Recommendation
    category_id: Optional[str] = None
    trends_analyzed: int = 0
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_viable(self) -> bool:
        """Check if this opportunity meets minimum viability thresholds."""
        return (
            self.composite >= 0.45 and
            self.confidence >= 0.5 and
            self.tier in (
                OpportunityTier.EXCEPTIONAL,
                OpportunityTier.EXCELLENT,
                OpportunityTier.PROMISING,
                OpportunityTier.MODERATE
            )
        )
    
    @property
    def is_high_priority(self) -> bool:
        """Check if this is a high-priority opportunity worth immediate action."""
        return (
            self.composite >= 0.70 and
            self.confidence >= 0.65 and
            self.tier in (OpportunityTier.EXCEPTIONAL, OpportunityTier.EXCELLENT)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization and storage."""
        return {
            "composite": self.composite,
            "confidence": self.confidence,
            "tier": self.tier.name,
            "demand": self.demand.to_dict(),
            "feasibility": self.feasibility.to_dict(),
            "uniqueness": self.uniqueness.to_dict(),
            "breakdown": self.breakdown.to_dict(),
            "risk_assessment": self.risk_assessment.to_dict(),
            "recommendation": self.recommendation.to_dict(),
            "category_id": self.category_id,
            "trends_analyzed": self.trends_analyzed,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
            "is_viable": self.is_viable,
            "is_high_priority": self.is_high_priority
        }
    
    def __str__(self) -> str:
        """Human-readable string representation."""
        return (
            f"CompositeScore("
            f"score={self.composite:.3f}, "
            f"confidence={self.confidence:.3f}, "
            f"tier={self.tier.name}, "
            f"viable={self.is_viable})"
        )


class CompositeScorer:
    """
    Orchestrates scoring across demand, feasibility, and uniqueness dimensions.
    
    This is the main entry point for the scoring pipeline. It instantiates and
    manages the individual scorers, combines their outputs using configurable
    weights, and produces a unified CompositeScore with recommendations.
    
    Weight Configuration:
        The default weights (demand=0.35, feasibility=0.35, uniqueness=0.30)
        represent a balanced approach. These can be adjusted based on strategy:
        
        - Conservative: Increase feasibility weight (lower risk)
        - Growth-focused: Increase demand weight (larger markets)
        - Differentiation: Increase uniqueness weight (less competition)
    
    Example:
        >>> scorer = CompositeScorer()
        >>> metrics = [TrendMetrics(trend_id="t1", keyword="fitness tracker", ...)]
        >>> score = scorer.score(trends=metrics, category_id="health")
        >>> print(f"Opportunity: {score.tier.name} ({score.composite:.2f})")
    """
    
    # Default weights for combining scores (must sum to 1.0)
    DEFAULT_WEIGHTS = {
        "demand": 0.35,
        "feasibility": 0.35,
        "uniqueness": 0.30
    }
    
    # Minimum thresholds for individual components
    MIN_DEMAND_THRESHOLD = 0.20
    MIN_FEASIBILITY_THRESHOLD = 0.30
    MIN_UNIQUENESS_THRESHOLD = 0.15
    
    # Confidence calculation parameters
    MIN_CONFIDENCE_THRESHOLD = 0.40
    CONFIDENCE_PENALTY_PER_RISK = 0.05
    
    def __init__(
        self,
        existing_apps: Optional[List[ExistingApp]] = None,
        weights: Optional[Dict[str, float]] = None,
        demand_scorer: Optional[DemandScorer] = None,
        feasibility_scorer: Optional[FeasibilityScorer] = None,
        uniqueness_scorer: Optional[UniquenessScorer] = None,
        use_gpu: bool = False
    ):
        """
        Initialize the composite scorer with optional custom configuration.
        
        Args:
            existing_apps: List of existing apps for uniqueness comparison.
                           If None, uniqueness scoring will be limited.
            weights: Custom weights for combining scores. Keys must be
                     "demand", "feasibility", "uniqueness" and sum to 1.0.
            demand_scorer: Pre-configured demand scorer instance.
            feasibility_scorer: Pre-configured feasibility scorer instance.
            uniqueness_scorer: Pre-configured uniqueness scorer instance.
            use_gpu: Whether to use GPU acceleration for embeddings.
        """
        # Validate and set weights
        self.weights = self._validate_weights(weights or self.DEFAULT_WEIGHTS)
        
        # Initialize individual scorers
        self.demand_scorer = demand_scorer or DemandScorer()
        self.feasibility_scorer = feasibility_scorer or FeasibilityScorer()
        self.uniqueness_scorer = uniqueness_scorer or UniquenessScorer(
            existing_apps=existing_apps or [],
            use_gpu=use_gpu
        )
        
        # Track scoring state
        self._initialized = False
        self._initialization_error: Optional[str] = None
        
        logger.info(
            f"CompositeScorer initialized with weights: "
            f"demand={self.weights['demand']}, "
            f"feasibility={self.weights['feasibility']}, "
            f"uniqueness={self.weights['uniqueness']}"
        )
    
    def _validate_weights(self, weights: Dict[str, float]) -> Dict[str, float]:
        """Validate that weights are properly configured."""
        required_keys = {"demand", "feasibility", "uniqueness"}
        
        if not required_keys.issubset(weights.keys()):
            missing = required_keys - set(weights.keys())
            raise ValueError(f"Missing weight keys: {missing}")
        
        total = sum(weights[k] for k in required_keys)
        if not (0.99 <= total <= 1.01):  # Allow small floating point variance
            raise ValueError(f"Weights must sum to 1.0, got {total}")
        
        for key in required_keys:
            if not (0.0 <= weights[key] <= 1.0):
                raise ValueError(f"Weight '{key}' must be between 0 and 1")
        
        return {k: weights[k] for k in required_keys}
    
    def initialize(self) -> bool:
        """
        Initialize all sub-scorers. Call this before first use.
        
        Returns:
            True if initialization succeeded, False otherwise.
        """
        if self._initialized:
            return True
        
        try:
            # Initialize uniqueness scorer (has ML model loading)
            if hasattr(self.uniqueness_scorer, 'initialize'):
                self.uniqueness_scorer.initialize()
            
            self._initialized = True
            logger.info("CompositeScorer fully initialized")
            return True
            
        except Exception as e:
            self._initialization_error = str(e)
            logger.error(f"Failed to initialize CompositeScorer: {e}")
            return False
    
    def score(
        self,
        trends: List[TrendMetrics],
        category_id: Optional[str] = None,
        app_concept: Optional[str] = None,
        target_template: Optional[TemplateType] = None,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> CompositeScore:
        """
        Calculate comprehensive composite score for a trend intersection.
        
        This is the main scoring entry point that orchestrates all individual
        scorers and combines their results into a unified assessment.
        
        Args:
            trends: List of TrendMetrics representing the trends to score.
            category_id: Optional category identifier for grouping.
            app_concept: Optional description of the app concept for
                        more accurate feasibility/uniqueness scoring.
            target_template: Optional preferred template type.
            additional_context: Any additional context for scoring.
        
        Returns:
            CompositeScore with full analysis and recommendations.
        
        Raises:
            ValueError: If trends list is empty.
        """
        if not trends:
            raise ValueError("At least one TrendMetrics is required for scoring")
        
        # Ensure initialization
        if not self._initialized:
            self.initialize()
        
        context = additional_context or {}
        
        # Calculate individual scores
        demand_score = self._calculate_demand(trends)
        feasibility_score = self._calculate_feasibility(
            trends, app_concept, target_template
        )
        uniqueness_score = self._calculate_uniqueness(trends, app_concept)
        
        # Calculate weighted composite
        breakdown = self._calculate_breakdown(
            demand_score, feasibility_score, uniqueness_score
        )
        composite_value = breakdown.total
        
        # Determine tier
        tier = OpportunityTier.from_score(composite_value)
        
        # Assess risks
        risk_assessment = self._assess_risks(
            demand_score, feasibility_score, uniqueness_score, trends
        )
        
        # Calculate overall confidence
        confidence = self._calculate_confidence(
            demand_score, feasibility_score, uniqueness_score, risk_assessment
        )
        
        # Generate recommendation
        recommendation = self._generate_recommendation(
            composite_value, confidence, tier,
            demand_score, feasibility_score, uniqueness_score,
            risk_assessment
        )
        
        # Build composite score
        composite_score = CompositeScore(
            composite=composite_value,
            confidence=confidence,
            tier=tier,
            demand=demand_score,
            feasibility=feasibility_score,
            uniqueness=uniqueness_score,
            breakdown=breakdown,
            risk_assessment=risk_assessment,
            recommendation=recommendation,
            category_id=category_id,
            trends_analyzed=len(trends),
            metadata={
                "app_concept": app_concept,
                "target_template": target_template.name if target_template else None,
                **context
            }
        )
        
        logger.info(
            f"Scored category '{category_id}': "
            f"composite={composite_value:.3f}, "
            f"tier={tier.name}, "
            f"confidence={confidence:.3f}"
        )
        
        return composite_score
    
    def _calculate_demand(self, trends: List[TrendMetrics]) -> DemandScore:
        """Calculate demand score from trend metrics."""
        try:
            return self.demand_scorer.calculate(trends)
        except Exception as e:
            logger.error(f"Demand scoring failed: {e}")
            # Return minimal score on error
            return DemandScore(
                value=0.0,
                confidence=0.0,
                tier=DemandTier.MINIMAL,
                volume_component=0.0,
                velocity_component=0.0,
                spread_component=0.0,
                consistency_component=0.0,
                sample_size=0,
                metadata={"error": str(e)}
            )
    
    def _calculate_feasibility(
        self,
        trends: List[TrendMetrics],
        app_concept: Optional[str],
        target_template: Optional[TemplateType]
    ) -> FeasibilityScore:
        """Calculate feasibility score for the app concept."""
        try:
            # Extract keywords from trends for concept analysis
            keywords = [t.keyword for t in trends if t.keyword]
            concept = app_concept or " ".join(keywords[:5])
            
            return self.feasibility_scorer.calculate(
                concept=concept,
                keywords=keywords,
                preferred_template=target_template
            )
        except Exception as e:
            logger.error(f"Feasibility scoring failed: {e}")
            return FeasibilityScore(
                value=0.0,
                confidence=0.0,
                tier=FeasibilityTier.COMPLEX,
                template_match_score=0.0,
                complexity_score=1.0,  # High complexity = low feasibility
                time_estimate_hours=0,
                recommended_template=None,
                risk_factors=["Scoring error"],
                required_resources=[],
                metadata={"error": str(e)}
            )
    
    def _calculate_uniqueness(
        self,
        trends: List[TrendMetrics],
        app_concept: Optional[str]
    ) -> UniquenessScore:
        """Calculate uniqueness score by comparing to existing apps."""
        try:
            keywords = [t.keyword for t in trends if t.keyword]
            concept = app_concept or " ".join(keywords[:5])
            
            return self.uniqueness_scorer.calculate(
                concept=concept,
                keywords=keywords,
                features=[]  # Features determined from trends
            )
        except Exception as e:
            logger.error(f"Uniqueness scoring failed: {e}")
            return UniquenessScore(
                value=0.5,  # Neutral on error
                confidence=0.0,
                level=UniquenessLevel.MODERATELY_UNIQUE,
                semantic_uniqueness=0.5,
                keyword_uniqueness=0.5,
                feature_uniqueness=0.5,
                category_saturation=0.5,
                similar_apps=[],
                total_apps_compared=0,
                closest_competitor=None,
                differentiators=[],
                market_gaps=[],
                metadata={"error": str(e)}
            )
    
    def _calculate_breakdown(
        self,
        demand: DemandScore,
        feasibility: FeasibilityScore,
        uniqueness: UniquenessScore
    ) -> ScoreBreakdown:
        """Calculate how each component contributes to the final score."""
        demand_contrib = demand.value * self.weights["demand"]
        feasibility_contrib = feasibility.value * self.weights["feasibility"]
        uniqueness_contrib = uniqueness.value * self.weights["uniqueness"]
        
        return ScoreBreakdown(
            demand_contribution=demand_contrib,
            feasibility_contribution=feasibility_contrib,
            uniqueness_contribution=uniqueness_contrib,
            demand_weight_used=self.weights["demand"],
            feasibility_weight_used=self.weights["feasibility"],
            uniqueness_weight_used=self.weights["uniqueness"]
        )
    
    def _assess_risks(
        self,
        demand: DemandScore,
        feasibility: FeasibilityScore,
        uniqueness: UniquenessScore,
        trends: List[TrendMetrics]
    ) -> RiskAssessment:
        """Identify and assess risks based on scoring results."""
        risk_factors = []
        mitigations = []
        
        # Demand risks
        if demand.value < self.MIN_DEMAND_THRESHOLD:
            risk_factors.append("Low market demand - limited user interest")
            mitigations.append("Validate with user surveys before development")
        
        if demand.tier == DemandTier.MINIMAL:
            risk_factors.append("Minimal trend traction - may be fleeting")
            mitigations.append("Monitor trend for 2-4 weeks before committing")
        
        # Feasibility risks
        if feasibility.value < self.MIN_FEASIBILITY_THRESHOLD:
            risk_factors.append("Technical complexity is high")
            mitigations.append("Consider simpler MVP or different template")
        
        if feasibility.risk_factors:
            risk_factors.extend(feasibility.risk_factors[:3])
        
        if feasibility.tier in (FeasibilityTier.CHALLENGING, FeasibilityTier.COMPLEX):
            risk_factors.append("Extended development timeline expected")
            mitigations.append("Break into phases with clear milestones")
        
        # Uniqueness risks
        if uniqueness.value < self.MIN_UNIQUENESS_THRESHOLD:
            risk_factors.append("Highly saturated market - heavy competition")
            mitigations.append("Identify specific differentiators before launch")
        
        if uniqueness.level == UniquenessLevel.SATURATED:
            risk_factors.append("Many similar apps exist")
            mitigations.append("Focus on underserved niche or unique feature")
        
        # Trend-specific risks
        if len(trends) < 2:
            risk_factors.append("Limited trend intersection - narrow appeal")
            mitigations.append("Explore related trends to broaden concept")
        
        # Calculate overall risk level
        risk_count = len(risk_factors)
        if risk_count >= 5:
            overall_risk = "critical"
        elif risk_count >= 3:
            overall_risk = "high"
        elif risk_count >= 1:
            overall_risk = "medium"
        else:
            overall_risk = "low"
        
        # Calculate confidence impact
        confidence_impact = min(risk_count * self.CONFIDENCE_PENALTY_PER_RISK, 0.30)
        
        return RiskAssessment(
            overall_risk_level=overall_risk,
            risk_factors=risk_factors,
            mitigations=mitigations,
            confidence_impact=confidence_impact
        )
    
    def _calculate_confidence(
        self,
        demand: DemandScore,
        feasibility: FeasibilityScore,
        uniqueness: UniquenessScore,
        risk_assessment: RiskAssessment
    ) -> float:
        """Calculate overall confidence in the composite score."""
        # Weighted average of individual confidences
        base_confidence = (
            demand.confidence * self.weights["demand"] +
            feasibility.confidence * self.weights["feasibility"] +
            uniqueness.confidence * self.weights["uniqueness"]
        )
        
        # Apply risk penalty
        adjusted_confidence = base_confidence * (1 - risk_assessment.confidence_impact)
        
        # Ensure minimum threshold
        return max(adjusted_confidence, self.MIN_CONFIDENCE_THRESHOLD * 0.5)
    
    def _generate_recommendation(
        self,
        composite: float,
        confidence: float,
        tier: OpportunityTier,
        demand: DemandScore,
        feasibility: FeasibilityScore,
        uniqueness: UniquenessScore,
        risk_assessment: RiskAssessment
    ) -> Recommendation:
        """Generate actionable recommendation based on analysis."""
        
        # Determine action
        if tier == OpportunityTier.EXCEPTIONAL:
            action = "proceed"
            reasoning = (
                "Exceptional opportunity with strong demand, high feasibility, "
                "and market differentiation. Prioritize for immediate development."
            )
            priority = 10
            estimated_roi = "High"
            
        elif tier == OpportunityTier.EXCELLENT:
            action = "proceed"
            reasoning = (
                "Excellent opportunity balancing market demand with technical "
                "feasibility. Strong candidate for development."
            )
            priority = 8
            estimated_roi = "High"
            
        elif tier == OpportunityTier.PROMISING:
            action = "consider"
            reasoning = (
                "Promising opportunity with good potential. Consider after "
                "addressing identified risk factors."
            )
            priority = 6
            estimated_roi = "Moderate to High"
            
        elif tier == OpportunityTier.MODERATE:
            action = "consider"
            reasoning = (
                "Moderate opportunity with some concerns. May be viable with "
                "adjustments or as a lower-priority project."
            )
            priority = 4
            estimated_roi = "Moderate"
            
        elif tier == OpportunityTier.MARGINAL:
            action = "delay"
            reasoning = (
                "Marginal opportunity with significant concerns. Consider "
                "revisiting if market conditions change."
            )
            priority = 2
            estimated_roi = "Low to Moderate"
            
        else:  # POOR
            action = "avoid"
            reasoning = (
                "Poor opportunity with high risk and low reward. Not recommended "
                "for development at this time."
            )
            priority = 1
            estimated_roi = "Low"
        
        # Adjust for confidence
        if confidence < 0.5:
            action = "consider" if action == "proceed" else action
            reasoning += " Note: Confidence is low, recommend additional validation."
            priority = max(1, priority - 2)
        
        # Generate next steps
        next_steps = self._generate_next_steps(
            action, tier, demand, feasibility, uniqueness, risk_assessment
        )
        
        return Recommendation(
            action=action,
            reasoning=reasoning,
            priority=priority,
            suggested_next_steps=next_steps,
            estimated_roi=estimated_roi
        )
    
    def _generate_next_steps(
        self,
        action: str,
        tier: OpportunityTier,
        demand: DemandScore,
        feasibility: FeasibilityScore,
        uniqueness: UniquenessScore,
        risk_assessment: RiskAssessment
    ) -> List[str]:
        """Generate specific next steps based on the analysis."""
        steps = []
        
        if action == "proceed":
            steps.append("Generate detailed app specification using Claude")
            
            if feasibility.recommended_template:
                steps.append(
                    f"Select {feasibility.recommended_template.name} template "
                    f"(estimated {feasibility.time_estimate_hours}h development)"
                )
            
            if uniqueness.differentiators:
                steps.append(
                    f"Emphasize differentiators: {', '.join(uniqueness.differentiators[:3])}"
                )
            
            steps.append("Build and deploy MVP within 48-72 hours")
            steps.append("Set up analytics to track early adoption metrics")
            
        elif action == "consider":
            steps.append("Conduct additional market validation")
            
            if demand.value < 0.5:
                steps.append("Research similar successful apps for demand validation")
            
            if uniqueness.similar_apps:
                steps.append("Analyze top competitor features and reviews")
            
            steps.append("Create low-fidelity prototype for user feedback")
            steps.append("Re-evaluate in 1-2 weeks with updated trend data")
            
        elif action == "delay":
            steps.append("Archive opportunity for future consideration")
            steps.append("Set up trend monitoring alerts for related keywords")
            
            if risk_assessment.mitigations:
                steps.append(f"Address risks: {risk_assessment.mitigations[0]}")
            
        else:  # avoid
            steps.append("Document learnings for similar future opportunities")
            steps.append("Focus resources on higher-priority opportunities")
        
        return steps[:5]  # Limit to 5 steps
    
    def batch_score(
        self,
        trend_groups: Dict[str, List[TrendMetrics]],
        **kwargs
    ) -> Dict[str, CompositeScore]:
        """
        Score multiple trend groups efficiently.
        
        Args:
            trend_groups: Dictionary mapping category_id to list of trends.
            **kwargs: Additional arguments passed to score().
        
        Returns:
            Dictionary mapping category_id to CompositeScore.
        """
        results = {}
        
        for category_id, trends in trend_groups.items():
            try:
                results[category_id] = self.score(
                    trends=trends,
                    category_id=category_id,
                    **kwargs
                )
            except Exception as e:
                logger.error(f"Failed to score category '{category_id}': {e}")
                continue
        
        return results
    
    def rank_opportunities(
        self,
        scores: List[CompositeScore],
        min_confidence: float = 0.5,
        viable_only: bool = True
    ) -> List[Tuple[int, CompositeScore]]:
        """
        Rank opportunities by composite score and return sorted list.
        
        Args:
            scores: List of CompositeScores to rank.
            min_confidence: Minimum confidence threshold.
            viable_only: If True, only include viable opportunities.
        
        Returns:
            List of (rank, CompositeScore) tuples, sorted by composite score.
        """
        # Filter based on criteria
        filtered = [
            s for s in scores
            if s.confidence >= min_confidence and
               (not viable_only or s.is_viable)
        ]
        
        # Sort by composite score descending, then by confidence
        sorted_scores = sorted(
            filtered,
            key=lambda s: (s.composite, s.confidence),
            reverse=True
        )
        
        # Add ranks
        return [(i + 1, s) for i, s in enumerate(sorted_scores)]
    
    def update_weights(self, weights: Dict[str, float]) -> None:
        """Update scoring weights dynamically."""
        self.weights = self._validate_weights(weights)
        logger.info(f"Weights updated: {self.weights}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current scorer statistics and configuration."""
        return {
            "weights": self.weights.copy(),
            "initialized": self._initialized,
            "initialization_error": self._initialization_error,
            "thresholds": {
                "min_demand": self.MIN_DEMAND_THRESHOLD,
                "min_feasibility": self.MIN_FEASIBILITY_THRESHOLD,
                "min_uniqueness": self.MIN_UNIQUENESS_THRESHOLD,
                "min_confidence": self.MIN_CONFIDENCE_THRESHOLD
            }
        }


# Convenience functions for quick scoring
def quick_score(
    trends: List[TrendMetrics],
    existing_apps: Optional[List[ExistingApp]] = None
) -> CompositeScore:
    """
    Convenience function for quick one-off scoring.
    
    Args:
        trends: List of trend metrics to score.
        existing_apps: Optional list of existing apps for comparison.
    
    Returns:
        CompositeScore for the trends.
    """
    scorer = CompositeScorer(existing_apps=existing_apps)
    return scorer.score(trends)


def create_balanced_scorer() -> CompositeScorer:
    """Create a scorer with balanced default weights."""
    return CompositeScorer()


def create_demand_focused_scorer() -> CompositeScorer:
    """Create a scorer that prioritizes market demand."""
    return CompositeScorer(weights={
        "demand": 0.50,
        "feasibility": 0.30,
        "uniqueness": 0.20
    })


def create_uniqueness_focused_scorer() -> CompositeScorer:
    """Create a scorer that prioritizes market differentiation."""
    return CompositeScorer(weights={
        "demand": 0.25,
        "feasibility": 0.30,
        "uniqueness": 0.45
    })


def create_feasibility_focused_scorer() -> CompositeScorer:
    """Create a scorer that prioritizes low-risk development."""
    return CompositeScorer(weights={
        "demand": 0.25,
        "feasibility": 0.50,
        "uniqueness": 0.25
    })
