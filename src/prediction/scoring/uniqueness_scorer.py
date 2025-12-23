"""
TrendWeaver - Uniqueness Scorer Module
Uses sentence-transformers for semantic embeddings and FAISS for vector similarity.
Compares new app concepts against existing apps in the market to determine uniqueness.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Any, Tuple
import logging
import numpy as np
from datetime import datetime

try:
    from sentence_transformers import SentenceTransformer
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False

try:
    import faiss
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False


logger = logging.getLogger(__name__)


class UniquenessLevel(Enum):
    """Classification levels for uniqueness scores."""
    HIGHLY_UNIQUE = "highly_unique"          # 0.8-1.0: Novel concept, minimal competition
    UNIQUE = "unique"                         # 0.6-0.8: Distinct approach, some similar apps
    MODERATELY_UNIQUE = "moderately_unique"   # 0.4-0.6: Common category, differentiated features
    SIMILAR = "similar"                       # 0.2-0.4: Many similar apps exist
    SATURATED = "saturated"                   # 0.0-0.2: Market is saturated with identical apps


@dataclass
class ExistingApp:
    """Represents an existing app in the market for comparison."""
    id: str
    name: str
    description: str
    category: str
    keywords: List[str] = field(default_factory=list)
    features: List[str] = field(default_factory=list)
    download_count: Optional[int] = None
    rating: Optional[float] = None
    embedding: Optional[np.ndarray] = None
    
    def to_text(self) -> str:
        """Convert app info to text for embedding."""
        parts = [
            self.name,
            self.description,
            f"Category: {self.category}",
            f"Keywords: {', '.join(self.keywords)}" if self.keywords else "",
            f"Features: {', '.join(self.features)}" if self.features else ""
        ]
        return " ".join(filter(None, parts))


@dataclass
class SimilarApp:
    """Represents a similar app found during uniqueness analysis."""
    app: ExistingApp
    similarity_score: float
    overlap_keywords: List[str] = field(default_factory=list)
    overlap_features: List[str] = field(default_factory=list)


@dataclass
class UniquenessScore:
    """Result of uniqueness scoring for an app concept."""
    value: float                              # 0.0-1.0, higher = more unique
    confidence: float                         # 0.0-1.0, confidence in the score
    level: UniquenessLevel                    # Classification level
    
    # Analysis details
    semantic_uniqueness: float                # Based on embedding distance
    keyword_uniqueness: float                 # Based on keyword overlap
    feature_uniqueness: float                 # Based on feature differentiation
    category_saturation: float                # 0.0-1.0, how saturated the category is
    
    # Comparison results
    similar_apps: List[SimilarApp] = field(default_factory=list)
    total_apps_compared: int = 0
    closest_competitor: Optional[SimilarApp] = None
    
    # Recommendations
    differentiators: List[str] = field(default_factory=list)
    market_gaps: List[str] = field(default_factory=list)


class UniquenessScorer:
    """
    Calculates uniqueness scores for app concepts using semantic similarity.
    
    Uses sentence-transformers for generating embeddings and FAISS for
    efficient vector similarity search against a corpus of existing apps.
    
    Scoring Components:
        - Semantic Uniqueness (40%): How different the concept is semantically
        - Keyword Uniqueness (30%): Overlap with existing app keywords
        - Feature Uniqueness (20%): Differentiation in features
        - Category Saturation (10%): Market density in the category
    """
    
    # Model configuration
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    EMBEDDING_DIM = 384  # Dimension for all-MiniLM-L6-v2
    
    # Scoring weights
    WEIGHT_SEMANTIC = 0.40
    WEIGHT_KEYWORDS = 0.30
    WEIGHT_FEATURES = 0.20
    WEIGHT_SATURATION = 0.10
    
    # Thresholds
    SIMILARITY_THRESHOLD = 0.7  # Apps above this are considered "similar"
    TOP_K_SIMILAR = 10          # Number of similar apps to return
    
    def __init__(
        self,
        existing_apps: Optional[List[ExistingApp]] = None,
        model_name: str = EMBEDDING_MODEL,
        use_gpu: bool = False
    ):
        """
        Initialize the uniqueness scorer.
        
        Args:
            existing_apps: List of existing apps for comparison
            model_name: Sentence transformer model to use
            use_gpu: Whether to use GPU for embeddings
        """
        self.model_name = model_name
        self.use_gpu = use_gpu
        self.model: Optional[SentenceTransformer] = None
        self.index: Optional[Any] = None
        self.existing_apps: List[ExistingApp] = existing_apps or []
        self.app_index_map: Dict[int, ExistingApp] = {}
        self._initialized = False
        
        # Category saturation cache
        self._category_counts: Dict[str, int] = {}
        
    def initialize(self) -> bool:
        """
        Initialize the embedding model and FAISS index.
        
        Returns:
            True if initialization successful, False otherwise
        """
        if self._initialized:
            return True
            
        if not HAS_SENTENCE_TRANSFORMERS:
            logger.error("sentence-transformers not available")
            return False
            
        if not HAS_FAISS:
            logger.error("faiss not available")
            return False
            
        try:
            # Load the embedding model
            device = "cuda" if self.use_gpu else "cpu"
            self.model = SentenceTransformer(self.model_name, device=device)
            logger.info(f"Loaded embedding model: {self.model_name}")
            
            # Initialize FAISS index
            self.index = faiss.IndexFlatIP(self.EMBEDDING_DIM)  # Inner product for cosine sim
            
            # Add existing apps to index if provided
            if self.existing_apps:
                self._build_index(self.existing_apps)
                
            self._initialized = True
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize UniquenessScorer: {e}")
            return False
    
    def _build_index(self, apps: List[ExistingApp]) -> None:
        """Build the FAISS index from existing apps."""
        if not self.model or not self.index:
            return
            
        texts = [app.to_text() for app in apps]
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        
        # Store embeddings in apps and add to index
        for i, (app, embedding) in enumerate(zip(apps, embeddings)):
            app.embedding = embedding
            self.app_index_map[len(self.app_index_map)] = app
            
            # Track category saturation
            category = app.category.lower()
            self._category_counts[category] = self._category_counts.get(category, 0) + 1
            
        self.index.add(np.array(embeddings).astype('float32'))
        logger.info(f"Added {len(apps)} apps to index")
    
    def add_apps(self, apps: List[ExistingApp]) -> None:
        """
        Add new apps to the comparison corpus.
        
        Args:
            apps: List of existing apps to add
        """
        if not self._initialized:
            if not self.initialize():
                logger.error("Cannot add apps - scorer not initialized")
                return
                
        self._build_index(apps)
        self.existing_apps.extend(apps)
    
    def calculate(
        self,
        name: str,
        description: str,
        category: str,
        keywords: List[str] = None,
        features: List[str] = None
    ) -> UniquenessScore:
        """
        Calculate the uniqueness score for an app concept.
        
        Args:
            name: App name/title
            description: App description
            category: App category
            keywords: List of keywords describing the app
            features: List of app features
            
        Returns:
            UniquenessScore with detailed analysis
        """
        keywords = keywords or []
        features = features or []
        
        # Ensure initialization
        if not self._initialized:
            if not self.initialize():
                # Return fallback score without semantic analysis
                return self._calculate_fallback(
                    name, description, category, keywords, features
                )
        
        # Create text representation for embedding
        concept_text = self._create_concept_text(
            name, description, category, keywords, features
        )
        
        # Generate embedding for the concept
        concept_embedding = self.model.encode(
            [concept_text],
            normalize_embeddings=True,
            show_progress_bar=False
        )[0]
        
        # Find similar apps
        similar_apps = self._find_similar_apps(
            concept_embedding, keywords, features
        )
        
        # Calculate component scores
        semantic_score = self._calculate_semantic_uniqueness(
            concept_embedding, similar_apps
        )
        keyword_score = self._calculate_keyword_uniqueness(
            keywords, similar_apps
        )
        feature_score = self._calculate_feature_uniqueness(
            features, similar_apps
        )
        saturation_score = self._calculate_category_saturation(category)
        
        # Calculate weighted composite score
        raw_score = (
            self.WEIGHT_SEMANTIC * semantic_score +
            self.WEIGHT_KEYWORDS * keyword_score +
            self.WEIGHT_FEATURES * feature_score +
            self.WEIGHT_SATURATION * saturation_score
        )
        
        # Apply sigmoid for smoother distribution
        final_score = self._sigmoid_normalize(raw_score, midpoint=0.5, steepness=4)
        
        # Calculate confidence
        confidence = self._calculate_confidence(similar_apps)
        
        # Classify level
        level = self._classify_level(final_score)
        
        # Generate recommendations
        differentiators = self._identify_differentiators(
            features, similar_apps
        )
        market_gaps = self._identify_market_gaps(
            keywords, features, category, similar_apps
        )
        
        return UniquenessScore(
            value=final_score,
            confidence=confidence,
            level=level,
            semantic_uniqueness=semantic_score,
            keyword_uniqueness=keyword_score,
            feature_uniqueness=feature_score,
            category_saturation=saturation_score,
            similar_apps=similar_apps[:self.TOP_K_SIMILAR],
            total_apps_compared=len(self.existing_apps),
            closest_competitor=similar_apps[0] if similar_apps else None,
            differentiators=differentiators,
            market_gaps=market_gaps
        )
    
    def _create_concept_text(
        self,
        name: str,
        description: str,
        category: str,
        keywords: List[str],
        features: List[str]
    ) -> str:
        """Create text representation for embedding."""
        parts = [
            name,
            description,
            f"Category: {category}",
            f"Keywords: {', '.join(keywords)}" if keywords else "",
            f"Features: {', '.join(features)}" if features else ""
        ]
        return " ".join(filter(None, parts))
    
    def _find_similar_apps(
        self,
        concept_embedding: np.ndarray,
        keywords: List[str],
        features: List[str]
    ) -> List[SimilarApp]:
        """Find similar apps using FAISS search."""
        if not self.index or self.index.ntotal == 0:
            return []
            
        # Search for similar apps
        k = min(self.TOP_K_SIMILAR * 2, self.index.ntotal)
        query = np.array([concept_embedding]).astype('float32')
        similarities, indices = self.index.search(query, k)
        
        similar_apps = []
        for sim, idx in zip(similarities[0], indices[0]):
            if idx < 0 or idx not in self.app_index_map:
                continue
                
            app = self.app_index_map[idx]
            
            # Calculate keyword overlap
            app_keywords_lower = {k.lower() for k in app.keywords}
            concept_keywords_lower = {k.lower() for k in keywords}
            overlap_keywords = list(app_keywords_lower & concept_keywords_lower)
            
            # Calculate feature overlap
            app_features_lower = {f.lower() for f in app.features}
            concept_features_lower = {f.lower() for f in features}
            overlap_features = list(app_features_lower & concept_features_lower)
            
            similar_apps.append(SimilarApp(
                app=app,
                similarity_score=float(sim),
                overlap_keywords=overlap_keywords,
                overlap_features=overlap_features
            ))
        
        # Sort by similarity (descending)
        similar_apps.sort(key=lambda x: x.similarity_score, reverse=True)
        return similar_apps
    
    def _calculate_semantic_uniqueness(
        self,
        concept_embedding: np.ndarray,
        similar_apps: List[SimilarApp]
    ) -> float:
        """Calculate semantic uniqueness based on embedding distance."""
        if not similar_apps:
            return 1.0  # No similar apps = fully unique
            
        # Use average distance to top-K similar apps
        top_k = similar_apps[:5]
        avg_similarity = np.mean([app.similarity_score for app in top_k])
        
        # Convert similarity to uniqueness (higher similarity = lower uniqueness)
        uniqueness = 1.0 - avg_similarity
        return max(0.0, min(1.0, uniqueness))
    
    def _calculate_keyword_uniqueness(
        self,
        keywords: List[str],
        similar_apps: List[SimilarApp]
    ) -> float:
        """Calculate uniqueness based on keyword overlap."""
        if not keywords or not similar_apps:
            return 1.0
            
        # Calculate average keyword overlap across similar apps
        total_overlap = 0
        for app in similar_apps[:self.TOP_K_SIMILAR]:
            overlap_ratio = len(app.overlap_keywords) / len(keywords)
            total_overlap += overlap_ratio
            
        avg_overlap = total_overlap / min(len(similar_apps), self.TOP_K_SIMILAR)
        
        # Convert overlap to uniqueness
        uniqueness = 1.0 - avg_overlap
        return max(0.0, min(1.0, uniqueness))
    
    def _calculate_feature_uniqueness(
        self,
        features: List[str],
        similar_apps: List[SimilarApp]
    ) -> float:
        """Calculate uniqueness based on feature differentiation."""
        if not features or not similar_apps:
            return 1.0
            
        # Calculate average feature overlap
        total_overlap = 0
        for app in similar_apps[:self.TOP_K_SIMILAR]:
            if features:
                overlap_ratio = len(app.overlap_features) / len(features)
                total_overlap += overlap_ratio
                
        avg_overlap = total_overlap / min(len(similar_apps), self.TOP_K_SIMILAR)
        
        # Convert overlap to uniqueness
        uniqueness = 1.0 - avg_overlap
        return max(0.0, min(1.0, uniqueness))
    
    def _calculate_category_saturation(self, category: str) -> float:
        """Calculate how saturated the category is."""
        category_lower = category.lower()
        count = self._category_counts.get(category_lower, 0)
        
        if count == 0:
            return 1.0  # No apps in category = not saturated
            
        # Use logarithmic scale for saturation
        # More apps = more saturated = lower uniqueness score
        total_apps = len(self.existing_apps)
        if total_apps == 0:
            return 1.0
            
        # Category density
        density = count / total_apps
        
        # Normalize: categories with >20% of apps are considered saturated
        saturation = density / 0.2
        uniqueness = 1.0 - min(1.0, saturation)
        
        return max(0.0, min(1.0, uniqueness))
    
    def _sigmoid_normalize(
        self,
        value: float,
        midpoint: float = 0.5,
        steepness: float = 4
    ) -> float:
        """Apply sigmoid normalization to a value."""
        try:
            x = steepness * (value - midpoint)
            return 1.0 / (1.0 + np.exp(-x))
        except (OverflowError, FloatingPointError):
            return 1.0 if value > midpoint else 0.0
    
    def _calculate_confidence(self, similar_apps: List[SimilarApp]) -> float:
        """Calculate confidence in the uniqueness score."""
        if not self.existing_apps:
            return 0.3  # Low confidence with no comparison data
            
        # More apps compared = higher confidence
        app_confidence = min(1.0, len(self.existing_apps) / 100)
        
        # More similar apps found = higher confidence
        similar_confidence = min(1.0, len(similar_apps) / 10)
        
        return 0.5 * app_confidence + 0.5 * similar_confidence
    
    def _classify_level(self, score: float) -> UniquenessLevel:
        """Classify the uniqueness score into a level."""
        if score >= 0.8:
            return UniquenessLevel.HIGHLY_UNIQUE
        elif score >= 0.6:
            return UniquenessLevel.UNIQUE
        elif score >= 0.4:
            return UniquenessLevel.MODERATELY_UNIQUE
        elif score >= 0.2:
            return UniquenessLevel.SIMILAR
        else:
            return UniquenessLevel.SATURATED
    
    def _identify_differentiators(
        self,
        features: List[str],
        similar_apps: List[SimilarApp]
    ) -> List[str]:
        """Identify features that differentiate from competitors."""
        if not features or not similar_apps:
            return features
            
        # Collect all features from similar apps
        competitor_features = set()
        for app in similar_apps[:self.TOP_K_SIMILAR]:
            competitor_features.update(f.lower() for f in app.app.features)
            
        # Find unique features
        differentiators = []
        for feature in features:
            if feature.lower() not in competitor_features:
                differentiators.append(feature)
                
        return differentiators
    
    def _identify_market_gaps(
        self,
        keywords: List[str],
        features: List[str],
        category: str,
        similar_apps: List[SimilarApp]
    ) -> List[str]:
        """Identify potential market gaps."""
        gaps = []
        
        # Analyze what similar apps lack
        common_features = set()
        for app in similar_apps[:5]:
            common_features.update(f.lower() for f in app.app.features)
            
        # Suggest gaps based on features not commonly present
        if features:
            for feature in features:
                if feature.lower() not in common_features:
                    gaps.append(f"Unique feature opportunity: {feature}")
                    
        # Category-specific gap suggestions
        if len(similar_apps) < 5:
            gaps.append(f"Low competition in {category} category")
            
        return gaps[:5]  # Limit to top 5 gaps
    
    def _calculate_fallback(
        self,
        name: str,
        description: str,
        category: str,
        keywords: List[str],
        features: List[str]
    ) -> UniquenessScore:
        """Calculate a fallback score when ML components unavailable."""
        # Simple heuristic-based scoring
        base_score = 0.5
        
        # Bonus for specific features
        if len(features) > 5:
            base_score += 0.1
        if len(keywords) > 10:
            base_score += 0.05
            
        # Description length indicates detail
        if len(description) > 200:
            base_score += 0.1
            
        final_score = min(0.9, max(0.1, base_score))
        
        return UniquenessScore(
            value=final_score,
            confidence=0.3,  # Low confidence for heuristic
            level=self._classify_level(final_score),
            semantic_uniqueness=final_score,
            keyword_uniqueness=final_score,
            feature_uniqueness=final_score,
            category_saturation=0.5,
            similar_apps=[],
            total_apps_compared=0,
            closest_competitor=None,
            differentiators=features[:3],
            market_gaps=[]
        )
    
    def batch_calculate(
        self,
        concepts: List[Dict[str, Any]]
    ) -> List[UniquenessScore]:
        """
        Calculate uniqueness scores for multiple concepts in batch.
        
        Args:
            concepts: List of dicts with keys:
                - name: str
                - description: str
                - category: str
                - keywords: List[str] (optional)
                - features: List[str] (optional)
                
        Returns:
            List of UniquenessScore results
        """
        results = []
        for concept in concepts:
            score = self.calculate(
                name=concept.get("name", ""),
                description=concept.get("description", ""),
                category=concept.get("category", ""),
                keywords=concept.get("keywords", []),
                features=concept.get("features", [])
            )
            results.append(score)
        return results
    
    def get_index_stats(self) -> Dict[str, Any]:
        """Get statistics about the current index."""
        return {
            "total_apps": len(self.existing_apps),
            "index_size": self.index.ntotal if self.index else 0,
            "categories": len(self._category_counts),
            "category_distribution": dict(self._category_counts),
            "model_loaded": self.model is not None,
            "initialized": self._initialized
        }
