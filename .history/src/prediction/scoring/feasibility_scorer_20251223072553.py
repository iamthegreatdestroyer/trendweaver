"""
Feasibility Scorer Module

Evaluates the technical and template feasibility of app concepts
derived from trend intersections.

This module assesses:
- Template availability and match quality
- Technical complexity estimation
- Development time estimation
- Resource requirements
- Risk factors

The scoring uses a multi-dimensional approach combining template matching
with complexity analysis to determine implementation viability.
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional, Any, Set
import math
from datetime import datetime


class FeasibilityTier(Enum):
    """Classification tiers for feasibility assessment."""
    TRIVIAL = auto()      # 0.9-1.0: Direct template match, minimal customization
    STRAIGHTFORWARD = auto()  # 0.7-0.89: Good template match, moderate customization
    MODERATE = auto()     # 0.5-0.69: Partial match, significant customization
    CHALLENGING = auto()  # 0.3-0.49: Limited match, extensive development
    COMPLEX = auto()      # 0.0-0.29: No match, requires custom development


class TemplateType(Enum):
    """Available Android app template types."""
    WALLPAPER = "wallpaper"
    UTILITY = "utility"
    SOUNDBOARD = "soundboard"
    WIDGET = "widget"
    GAME_SIMPLE = "game_simple"
    REFERENCE = "reference"
    LIFESTYLE = "lifestyle"
    CUSTOM = "custom"


@dataclass
class TemplateInfo:
    """Information about a specific template."""
    template_type: TemplateType
    name: str
    description: str
    base_complexity: float  # 0.0-1.0, where 1.0 is most complex
    development_hours_estimate: int
    required_assets: List[str]
    supported_features: Set[str]
    customization_points: int  # Number of customizable elements
    

@dataclass
class FeasibilityScore:
    """
    Result of feasibility analysis for an app concept.
    
    Attributes:
        value: Overall feasibility score (0.0-1.0)
        confidence: Confidence in the assessment (0.0-1.0)
        tier: Classification tier based on value
        template_match_score: How well the concept matches available templates
        complexity_score: Technical complexity score (lower is easier)
        time_estimate_hours: Estimated development time in hours
        recommended_template: Best matching template type
        risk_factors: List of identified risk factors
        required_resources: Resources needed for implementation
        metadata: Additional analysis data
    """
    value: float
    confidence: float
    tier: FeasibilityTier
    template_match_score: float
    complexity_score: float
    time_estimate_hours: int
    recommended_template: Optional[TemplateType]
    risk_factors: List[str] = field(default_factory=list)
    required_resources: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class FeasibilityScorer:
    """
    Evaluates technical feasibility of app concepts.
    
    The scorer analyzes intersection data against available templates
    to determine implementation viability. It considers template match
    quality, technical complexity, and resource requirements.
    
    Scoring Components:
    - Template Match (40%): How well the concept fits existing templates
    - Complexity (30%): Technical implementation difficulty
    - Resource Availability (20%): Asset and API requirements
    - Time to Market (10%): Development time considerations
    """
    
    # Scoring weights
    WEIGHT_TEMPLATE_MATCH = 0.40
    WEIGHT_COMPLEXITY = 0.30
    WEIGHT_RESOURCES = 0.20
    WEIGHT_TIME = 0.10
    
    # Template definitions
    DEFAULT_TEMPLATES: Dict[TemplateType, TemplateInfo] = {
        TemplateType.WALLPAPER: TemplateInfo(
            template_type=TemplateType.WALLPAPER,
            name="Dynamic Wallpaper",
            description="Live wallpaper with customizable themes",
            base_complexity=0.3,
            development_hours_estimate=8,
            required_assets=["images", "animations"],
            supported_features={"live_preview", "themes", "scheduling", "battery_optimization"},
            customization_points=12
        ),
        TemplateType.UTILITY: TemplateInfo(
            template_type=TemplateType.UTILITY,
            name="Utility Tool",
            description="Productivity and utility application",
            base_complexity=0.4,
            development_hours_estimate=12,
            required_assets=["icons", "ui_components"],
            supported_features={"widgets", "notifications", "shortcuts", "data_storage"},
            customization_points=20
        ),
        TemplateType.SOUNDBOARD: TemplateInfo(
            template_type=TemplateType.SOUNDBOARD,
            name="Soundboard",
            description="Audio playback with customizable sounds",
            base_complexity=0.25,
            development_hours_estimate=6,
            required_assets=["audio_files", "icons"],
            supported_features={"categories", "favorites", "sharing", "ringtone_set"},
            customization_points=8
        ),
        TemplateType.WIDGET: TemplateInfo(
            template_type=TemplateType.WIDGET,
            name="Home Screen Widget",
            description="Configurable home screen widget",
            base_complexity=0.35,
            development_hours_estimate=10,
            required_assets=["widget_layouts", "icons"],
            supported_features={"resizable", "themes", "tap_actions", "refresh"},
            customization_points=15
        ),
        TemplateType.GAME_SIMPLE: TemplateInfo(
            template_type=TemplateType.GAME_SIMPLE,
            name="Simple Game",
            description="Casual game with basic mechanics",
            base_complexity=0.6,
            development_hours_estimate=20,
            required_assets=["sprites", "audio", "levels"],
            supported_features={"scoring", "achievements", "leaderboards", "ads"},
            customization_points=25
        ),
        TemplateType.REFERENCE: TemplateInfo(
            template_type=TemplateType.REFERENCE,
            name="Reference Guide",
            description="Information and reference application",
            base_complexity=0.2,
            development_hours_estimate=5,
            required_assets=["content", "icons"],
            supported_features={"search", "favorites", "offline", "sharing"},
            customization_points=10
        ),
        TemplateType.LIFESTYLE: TemplateInfo(
            template_type=TemplateType.LIFESTYLE,
            name="Lifestyle App",
            description="Daily life enhancement application",
            base_complexity=0.45,
            development_hours_estimate=15,
            required_assets=["ui_assets", "icons", "notifications"],
            supported_features={"reminders", "tracking", "sharing", "themes"},
            customization_points=18
        ),
    }
    
    # Keyword to template type mappings
    TEMPLATE_KEYWORDS: Dict[str, List[TemplateType]] = {
        # Wallpaper keywords
        "wallpaper": [TemplateType.WALLPAPER],
        "background": [TemplateType.WALLPAPER],
        "theme": [TemplateType.WALLPAPER, TemplateType.LIFESTYLE],
        "aesthetic": [TemplateType.WALLPAPER],
        "live wallpaper": [TemplateType.WALLPAPER],
        
        # Soundboard keywords
        "sound": [TemplateType.SOUNDBOARD],
        "audio": [TemplateType.SOUNDBOARD],
        "music": [TemplateType.SOUNDBOARD],
        "ringtone": [TemplateType.SOUNDBOARD],
        "meme": [TemplateType.SOUNDBOARD],
        
        # Utility keywords
        "tool": [TemplateType.UTILITY],
        "calculator": [TemplateType.UTILITY],
        "converter": [TemplateType.UTILITY],
        "tracker": [TemplateType.UTILITY, TemplateType.LIFESTYLE],
        "timer": [TemplateType.UTILITY],
        
        # Widget keywords
        "widget": [TemplateType.WIDGET],
        "home screen": [TemplateType.WIDGET],
        "quick access": [TemplateType.WIDGET],
        
        # Game keywords
        "game": [TemplateType.GAME_SIMPLE],
        "puzzle": [TemplateType.GAME_SIMPLE],
        "casual": [TemplateType.GAME_SIMPLE],
        "trivia": [TemplateType.GAME_SIMPLE],
        
        # Reference keywords
        "guide": [TemplateType.REFERENCE],
        "reference": [TemplateType.REFERENCE],
        "facts": [TemplateType.REFERENCE],
        "encyclopedia": [TemplateType.REFERENCE],
        
        # Lifestyle keywords
        "habit": [TemplateType.LIFESTYLE],
        "wellness": [TemplateType.LIFESTYLE],
        "productivity": [TemplateType.LIFESTYLE],
        "daily": [TemplateType.LIFESTYLE],
    }
    
    # Complexity modifiers based on features
    COMPLEXITY_MODIFIERS: Dict[str, float] = {
        "ai_integration": 0.15,
        "real_time_data": 0.12,
        "user_accounts": 0.10,
        "cloud_sync": 0.12,
        "in_app_purchase": 0.08,
        "social_features": 0.10,
        "camera_access": 0.08,
        "location_services": 0.06,
        "push_notifications": 0.05,
        "offline_mode": 0.04,
    }
    
    def __init__(
        self,
        templates: Optional[Dict[TemplateType, TemplateInfo]] = None,
        complexity_modifiers: Optional[Dict[str, float]] = None
    ):
        """
        Initialize the feasibility scorer.
        
        Args:
            templates: Custom template definitions (optional)
            complexity_modifiers: Custom complexity modifiers (optional)
        """
        self.templates = templates or self.DEFAULT_TEMPLATES.copy()
        self.complexity_modifiers = complexity_modifiers or self.COMPLEXITY_MODIFIERS.copy()
    
    def calculate(
        self,
        intersection_keywords: List[str],
        app_concept: str,
        requested_features: Optional[List[str]] = None,
        existing_assets: Optional[List[str]] = None
    ) -> FeasibilityScore:
        """
        Calculate feasibility score for an app concept.
        
        Args:
            intersection_keywords: Keywords from trend intersection
            app_concept: Brief description of the app concept
            requested_features: Specific features requested
            existing_assets: Assets already available
            
        Returns:
            FeasibilityScore with detailed analysis
        """
        requested_features = requested_features or []
        existing_assets = existing_assets or []
        
        # Find best matching template
        template_match = self._match_template(intersection_keywords, app_concept)
        best_template = template_match["template"]
        template_score = template_match["score"]
        
        # Calculate complexity
        complexity_result = self._calculate_complexity(
            best_template,
            requested_features,
            intersection_keywords
        )
        complexity_score = complexity_result["score"]
        
        # Evaluate resource availability
        resource_result = self._evaluate_resources(
            best_template,
            existing_assets,
            requested_features
        )
        resource_score = resource_result["score"]
        
        # Calculate time to market factor
        time_result = self._calculate_time_factor(
            best_template,
            complexity_score,
            resource_score
        )
        time_score = time_result["score"]
        time_estimate = time_result["hours"]
        
        # Compute weighted overall score
        overall_value = (
            template_score * self.WEIGHT_TEMPLATE_MATCH +
            (1.0 - complexity_score) * self.WEIGHT_COMPLEXITY +  # Invert: lower complexity = higher score
            resource_score * self.WEIGHT_RESOURCES +
            time_score * self.WEIGHT_TIME
        )
        overall_value = max(0.0, min(1.0, overall_value))
        
        # Calculate confidence
        confidence = self._calculate_confidence(
            template_match,
            complexity_result,
            intersection_keywords
        )
        
        # Classify tier
        tier = self._classify_tier(overall_value)
        
        # Identify risk factors
        risk_factors = self._identify_risks(
            template_match,
            complexity_result,
            resource_result,
            intersection_keywords
        )
        
        return FeasibilityScore(
            value=round(overall_value, 4),
            confidence=round(confidence, 4),
            tier=tier,
            template_match_score=round(template_score, 4),
            complexity_score=round(complexity_score, 4),
            time_estimate_hours=time_estimate,
            recommended_template=best_template,
            risk_factors=risk_factors,
            required_resources=resource_result.get("missing_resources", []),
            metadata={
                "keywords_analyzed": len(intersection_keywords),
                "features_requested": len(requested_features),
                "template_keywords_matched": template_match.get("keywords_matched", []),
                "complexity_modifiers_applied": complexity_result.get("modifiers_applied", []),
                "scored_at": datetime.utcnow().isoformat()
            }
        )
    
    def _match_template(
        self,
        keywords: List[str],
        concept: str
    ) -> Dict[str, Any]:
        """Match keywords and concept to the best template."""
        template_scores: Dict[TemplateType, float] = {}
        keywords_matched: Dict[TemplateType, List[str]] = {}
        
        # Normalize keywords
        normalized_keywords = [kw.lower().strip() for kw in keywords]
        normalized_concept = concept.lower()
        
        # Score each template based on keyword matches
        for kw in normalized_keywords:
            for pattern, template_types in self.TEMPLATE_KEYWORDS.items():
                if pattern in kw or kw in pattern:
                    for ttype in template_types:
                        template_scores[ttype] = template_scores.get(ttype, 0) + 1.0
                        if ttype not in keywords_matched:
                            keywords_matched[ttype] = []
                        keywords_matched[ttype].append(kw)
        
        # Also check concept against keywords
        for pattern, template_types in self.TEMPLATE_KEYWORDS.items():
            if pattern in normalized_concept:
                for ttype in template_types:
                    template_scores[ttype] = template_scores.get(ttype, 0) + 0.5
        
        # Find best match
        if not template_scores:
            # Default to UTILITY if no matches
            return {
                "template": TemplateType.UTILITY,
                "score": 0.3,
                "keywords_matched": [],
                "match_type": "default"
            }
        
        # Get template with highest score
        best_template = max(template_scores, key=template_scores.get)
        raw_score = template_scores[best_template]
        
        # Normalize score (cap at 1.0)
        max_possible = len(keywords) + 0.5  # All keywords + concept match
        normalized_score = min(1.0, raw_score / max_possible) if max_possible > 0 else 0.3
        
        # Boost score if multiple keyword matches
        if len(keywords_matched.get(best_template, [])) > 2:
            normalized_score = min(1.0, normalized_score * 1.2)
        
        return {
            "template": best_template,
            "score": normalized_score,
            "keywords_matched": keywords_matched.get(best_template, []),
            "match_type": "keyword_match"
        }
    
    def _calculate_complexity(
        self,
        template: Optional[TemplateType],
        features: List[str],
        keywords: List[str]
    ) -> Dict[str, Any]:
        """Calculate technical complexity score."""
        # Start with base complexity from template
        if template and template in self.templates:
            base_complexity = self.templates[template].base_complexity
        else:
            base_complexity = 0.5  # Default moderate complexity
        
        # Apply feature modifiers
        modifiers_applied = []
        total_modifier = 0.0
        
        normalized_features = [f.lower().strip() for f in features]
        normalized_keywords = [k.lower().strip() for k in keywords]
        all_terms = normalized_features + normalized_keywords
        
        for modifier_key, modifier_value in self.complexity_modifiers.items():
            for term in all_terms:
                if modifier_key.replace("_", " ") in term or modifier_key.replace("_", "") in term:
                    total_modifier += modifier_value
                    modifiers_applied.append(modifier_key)
                    break
        
        # Calculate final complexity
        final_complexity = min(1.0, base_complexity + total_modifier)
        
        return {
            "score": final_complexity,
            "base_complexity": base_complexity,
            "modifier_total": total_modifier,
            "modifiers_applied": modifiers_applied
        }
    
    def _evaluate_resources(
        self,
        template: Optional[TemplateType],
        existing_assets: List[str],
        features: List[str]
    ) -> Dict[str, Any]:
        """Evaluate resource availability and requirements."""
        if not template or template not in self.templates:
            return {
                "score": 0.5,
                "missing_resources": ["template_assets"],
                "coverage_ratio": 0.0
            }
        
        template_info = self.templates[template]
        required = set(template_info.required_assets)
        existing = set(a.lower() for a in existing_assets)
        
        # Calculate coverage
        covered = required.intersection(existing)
        coverage_ratio = len(covered) / len(required) if required else 1.0
        
        # Missing resources
        missing = list(required - covered)
        
        # Score based on coverage
        score = 0.3 + (0.7 * coverage_ratio)  # Minimum 0.3, max 1.0
        
        return {
            "score": score,
            "missing_resources": missing,
            "coverage_ratio": coverage_ratio
        }
    
    def _calculate_time_factor(
        self,
        template: Optional[TemplateType],
        complexity_score: float,
        resource_score: float
    ) -> Dict[str, Any]:
        """Calculate time-to-market factor and estimate."""
        # Base hours from template
        if template and template in self.templates:
            base_hours = self.templates[template].development_hours_estimate
        else:
            base_hours = 20  # Default estimate
        
        # Adjust based on complexity and resources
        complexity_multiplier = 1.0 + (complexity_score * 0.5)  # Up to 1.5x
        resource_multiplier = 1.0 + ((1.0 - resource_score) * 0.3)  # Up to 1.3x
        
        estimated_hours = int(base_hours * complexity_multiplier * resource_multiplier)
        
        # Score inversely proportional to time (faster = better)
        # 8 hours = 1.0, 40 hours = 0.5, 80 hours = 0.25
        time_score = min(1.0, 8.0 / estimated_hours) if estimated_hours > 0 else 0.5
        
        return {
            "score": time_score,
            "hours": estimated_hours,
            "base_hours": base_hours,
            "complexity_multiplier": complexity_multiplier,
            "resource_multiplier": resource_multiplier
        }
    
    def _calculate_confidence(
        self,
        template_match: Dict[str, Any],
        complexity_result: Dict[str, Any],
        keywords: List[str]
    ) -> float:
        """Calculate confidence in the feasibility assessment."""
        confidence_factors = []
        
        # Template match confidence
        if template_match.get("match_type") == "keyword_match":
            match_count = len(template_match.get("keywords_matched", []))
            confidence_factors.append(min(1.0, match_count / 3))
        else:
            confidence_factors.append(0.4)
        
        # Keyword count confidence (more keywords = more context)
        keyword_confidence = min(1.0, len(keywords) / 5)
        confidence_factors.append(keyword_confidence)
        
        # Complexity analysis confidence
        modifiers_count = len(complexity_result.get("modifiers_applied", []))
        if modifiers_count > 0:
            confidence_factors.append(0.8)
        else:
            confidence_factors.append(0.5)
        
        return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.5
    
    def _classify_tier(self, value: float) -> FeasibilityTier:
        """Classify feasibility into tiers."""
        if value >= 0.9:
            return FeasibilityTier.TRIVIAL
        elif value >= 0.7:
            return FeasibilityTier.STRAIGHTFORWARD
        elif value >= 0.5:
            return FeasibilityTier.MODERATE
        elif value >= 0.3:
            return FeasibilityTier.CHALLENGING
        else:
            return FeasibilityTier.COMPLEX
    
    def _identify_risks(
        self,
        template_match: Dict[str, Any],
        complexity_result: Dict[str, Any],
        resource_result: Dict[str, Any],
        keywords: List[str]
    ) -> List[str]:
        """Identify potential risk factors."""
        risks = []
        
        # Template match risks
        if template_match["score"] < 0.5:
            risks.append("Low template match - may require significant customization")
        if template_match.get("match_type") == "default":
            risks.append("No strong template match found - concept may be too novel")
        
        # Complexity risks
        if complexity_result["score"] > 0.7:
            risks.append("High technical complexity - extended development time expected")
        if len(complexity_result.get("modifiers_applied", [])) > 3:
            risks.append("Multiple complex features - increased integration risk")
        
        # Resource risks
        missing = resource_result.get("missing_resources", [])
        if len(missing) > 2:
            risks.append(f"Multiple missing resources: {', '.join(missing)}")
        elif missing:
            risks.append(f"Missing resources: {', '.join(missing)}")
        
        # Keyword-specific risks
        risk_keywords = {"ai", "ml", "real-time", "streaming", "3d", "ar", "vr"}
        for kw in keywords:
            if any(rk in kw.lower() for rk in risk_keywords):
                risks.append(f"Advanced technology keyword detected: {kw}")
                break
        
        return risks
    
    def batch_calculate(
        self,
        intersection_data: List[Dict[str, Any]]
    ) -> List[FeasibilityScore]:
        """
        Calculate feasibility scores for multiple intersections.
        
        Args:
            intersection_data: List of dicts with keys:
                - keywords: List[str]
                - concept: str
                - features: Optional[List[str]]
                - assets: Optional[List[str]]
                
        Returns:
            List of FeasibilityScore objects
        """
        results = []
        
        for data in intersection_data:
            score = self.calculate(
                intersection_keywords=data.get("keywords", []),
                app_concept=data.get("concept", ""),
                requested_features=data.get("features"),
                existing_assets=data.get("assets")
            )
            results.append(score)
        
        return results
