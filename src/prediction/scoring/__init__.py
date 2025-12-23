"""
TrendWeaver Scoring Module

This module provides multi-dimensional scoring for trend intersection candidates.
It evaluates market demand, technical feasibility, and competitive uniqueness
to produce a composite viability score for app development decisions.

The scoring system uses:
- Sentence embeddings for semantic similarity (all-MiniLM-L6-v2)
- FAISS for efficient vector search
- Probabilistic scoring with confidence intervals

Scoring Dimensions:
    - Demand Score: Market interest based on trend volume and velocity
    - Feasibility Score: Template match and technical complexity
    - Uniqueness Score: Market saturation and competitive positioning

Usage:
    from src.prediction.scoring import CompositeScorer
    
    scorer = CompositeScorer()
    score = await scorer.calculate_composite_score(
        intersection_candidate,
        existing_apps
    )

Author: TrendWeaver Team
"""

from .demand_scorer import (
    DemandScorer,
    DemandScore,
    DemandTier,
    TrendMetrics,
)
from .feasibility_scorer import (
    FeasibilityScorer,
    FeasibilityScore,
    FeasibilityTier,
    TemplateType,
    ResourceRequirement,
)
from .uniqueness_scorer import (
    UniquenessScorer,
    UniquenessScore,
    UniquenessLevel,
    ExistingApp,
)
from .composite_scorer import (
    CompositeScorer,
    CompositeScore,
    OpportunityTier,
    ScoreBreakdown,
    RiskAssessment,
    Recommendation,
    # Convenience factory functions
    quick_score,
    create_balanced_scorer,
    create_demand_focused_scorer,
    create_feasibility_focused_scorer,
    create_uniqueness_focused_scorer,
)

__all__ = [
    # Demand scoring
    "DemandScorer",
    "DemandScore",
    "DemandTier",
    "TrendMetrics",
    # Feasibility scoring
    "FeasibilityScorer",
    "FeasibilityScore",
    "FeasibilityTier",
    "TemplateType",
    "ResourceRequirement",
    # Uniqueness scoring
    "UniquenessScorer",
    "UniquenessScore",
    "UniquenessLevel",
    "ExistingApp",
    # Composite scoring
    "CompositeScorer",
    "CompositeScore",
    "OpportunityTier",
    "ScoreBreakdown",
    "RiskAssessment",
    "Recommendation",
    # Factory functions
    "quick_score",
    "create_balanced_scorer",
    "create_demand_focused_scorer",
    "create_feasibility_focused_scorer",
    "create_uniqueness_focused_scorer",
]

__version__ = "1.0.0"
