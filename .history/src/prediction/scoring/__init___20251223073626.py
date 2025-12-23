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

from .demand_scorer import DemandScorer, DemandScore
from .feasibility_scorer import FeasibilityScorer, FeasibilityScore
from .uniqueness_scorer import UniquenessScorer, UniquenessScore
from .composite_scorer import CompositeScorer, CompositeScore

__all__ = [
    "DemandScorer",
    "DemandScore",
    "FeasibilityScorer", 
    "FeasibilityScore",
    "UniquenessScorer",
    "UniquenessScore",
    "CompositeScorer",
    "CompositeScore",
]

__version__ = "1.0.0"
