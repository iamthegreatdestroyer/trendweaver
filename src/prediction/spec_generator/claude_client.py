"""
Claude API Client for App Specification Generation

This module provides the SpecGenerator class that interfaces with Anthropic's
Claude API (claude-3-haiku-20240307) to generate Android app specifications
from trend intersection data.

Architecture:
    TrendIntersection → SpecGenerator → AppSpec → Build Pipeline

The generator uses structured prompts with category-specific context to
produce complete app specifications including:
    - App metadata (name, package, version)
    - Feature definitions with implementation details
    - UI/UX specifications with layouts and navigation
    - Monetization strategy (ads, IAP, subscription)
    - Required permissions with justifications
    - Asset requirements (icons, graphics, sounds)

Example:
    >>> generator = SpecGenerator(api_key="sk-ant-...")
    >>> intersection = TrendIntersection(
    ...     keywords=["zen garden", "meditation"],
    ...     category="relaxation",
    ...     confidence=0.87
    ... )
    >>> spec = await generator.generate(intersection)
    >>> print(spec.name)  # "Zen Garden Meditation"
"""

import asyncio
import json
import logging
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
import hashlib

try:
    import anthropic
    from anthropic import AsyncAnthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False
    anthropic = None
    AsyncAnthropic = None

logger = logging.getLogger(__name__)


class SpecGenerationError(Exception):
    """Exception raised when spec generation fails."""
    
    def __init__(self, message: str, cause: Optional[Exception] = None):
        super().__init__(message)
        self.cause = cause


class MonetizationType(Enum):
    """Monetization strategies for generated apps."""
    FREE = "free"
    ADS_BANNER = "ads_banner"
    ADS_INTERSTITIAL = "ads_interstitial"
    ADS_REWARDED = "ads_rewarded"
    IN_APP_PURCHASE = "in_app_purchase"
    SUBSCRIPTION = "subscription"
    PAID = "paid"
    FREEMIUM = "freemium"


@dataclass
class UISpec:
    """User interface specification for the app."""
    theme: str = "Material3"
    primary_color: str = "#6200EE"
    secondary_color: str = "#03DAC6"
    dark_mode_support: bool = True
    screens: List[Dict[str, Any]] = field(default_factory=list)
    navigation_type: str = "bottom_nav"  # bottom_nav, drawer, tabs
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UISpec':
        return cls(**data)


@dataclass  
class FeatureSpec:
    """Specification for a single app feature."""
    name: str
    description: str
    priority: int  # 1-5, 1 being highest
    implementation_notes: str = ""
    dependencies: List[str] = field(default_factory=list)
    estimated_complexity: str = "medium"  # low, medium, high
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FeatureSpec':
        return cls(**data)


@dataclass
class AssetRequirements:
    """Asset requirements for the app."""
    app_icon_needed: bool = True
    feature_graphics: List[str] = field(default_factory=list)
    sound_effects: List[str] = field(default_factory=list)
    animations: List[str] = field(default_factory=list)
    wallpapers: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AssetRequirements':
        return cls(**data)


@dataclass
class AppSpec:
    """
    Complete Android application specification.
    
    This dataclass represents all the information needed to generate
    an Android application from a trend intersection.
    
    Attributes:
        name: Display name for the app
        package_name: Android package identifier (e.g., com.trendweaver.zenmeditation)
        version_name: Semantic version string
        version_code: Android version code (integer)
        category: Play Store category
        description: Short description for store listing
        full_description: Long description for store listing
        keywords: SEO keywords from trend data
        features: List of feature specifications
        ui_spec: UI/UX specifications
        monetization: Monetization strategy configuration
        permissions: Required Android permissions with justifications
        assets: Asset requirements
        template_type: Base template to use (wallpaper, utility, soundboard, etc.)
        generated_at: Timestamp of generation
        source_intersection_id: Reference to source trend intersection
    """
    name: str
    package_name: str
    version_name: str = "1.0.0"
    version_code: int = 1
    category: str = "Entertainment"
    description: str = ""
    full_description: str = ""
    keywords: List[str] = field(default_factory=list)
    features: List[FeatureSpec] = field(default_factory=list)
    ui_spec: UISpec = field(default_factory=UISpec)
    monetization: Dict[str, Any] = field(default_factory=lambda: {
        "type": MonetizationType.ADS_BANNER.value,
        "ad_unit_ids": {},
        "iap_products": []
    })
    permissions: Dict[str, str] = field(default_factory=dict)
    assets: AssetRequirements = field(default_factory=AssetRequirements)
    template_type: str = "utility"
    generated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    source_intersection_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert spec to dictionary for serialization."""
        data = asdict(self)
        # Convert nested dataclasses
        data['features'] = [f if isinstance(f, dict) else asdict(f) for f in self.features]
        data['ui_spec'] = self.ui_spec.to_dict() if hasattr(self.ui_spec, 'to_dict') else self.ui_spec
        data['assets'] = self.assets.to_dict() if hasattr(self.assets, 'to_dict') else self.assets
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AppSpec':
        """Create AppSpec from dictionary."""
        # Handle nested objects
        if 'features' in data and data['features']:
            data['features'] = [
                FeatureSpec.from_dict(f) if isinstance(f, dict) else f 
                for f in data['features']
            ]
        if 'ui_spec' in data and isinstance(data['ui_spec'], dict):
            data['ui_spec'] = UISpec.from_dict(data['ui_spec'])
        if 'assets' in data and isinstance(data['assets'], dict):
            data['assets'] = AssetRequirements.from_dict(data['assets'])
        return cls(**data)
    
    def generate_id(self) -> str:
        """Generate unique ID based on spec content."""
        content = f"{self.name}:{self.package_name}:{self.generated_at}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def to_json(self, indent: int = 2) -> str:
        """Serialize spec to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'AppSpec':
        """Deserialize spec from JSON string."""
        return cls.from_dict(json.loads(json_str))


class SpecGenerator:
    """
    AI-powered application specification generator using Claude API.
    
    This class interfaces with Anthropic's Claude API to transform trend
    intersection data into complete, buildable Android app specifications.
    
    The generator uses structured prompts with category-specific context
    and maintains consistency across generated specs.
    
    Attributes:
        model: Claude model identifier (default: claude-3-haiku-20240307)
        max_tokens: Maximum response tokens
        temperature: Creativity parameter (0-1)
    
    Example:
        >>> generator = SpecGenerator(api_key="sk-ant-...")
        >>> spec = await generator.generate(intersection)
    """
    
    MODEL = "claude-3-haiku-20240307"
    MAX_TOKENS = 4096
    TEMPERATURE = 0.7
    
    def __init__(
        self,
        api_key: str,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ):
        """
        Initialize the spec generator.
        
        Args:
            api_key: Anthropic API key
            model: Optional model override
            max_tokens: Optional max tokens override
            temperature: Optional temperature override
        """
        if not HAS_ANTHROPIC:
            raise ImportError(
                "anthropic package is required for spec generation. "
                "Install with: pip install anthropic"
            )
        
        self.api_key = api_key
        self.model = model or self.MODEL
        self.max_tokens = max_tokens or self.MAX_TOKENS
        self.temperature = temperature or self.TEMPERATURE
        self._client: Optional[AsyncAnthropic] = None
        
        logger.info(f"SpecGenerator initialized with model: {self.model}")
    
    @property
    def client(self) -> AsyncAnthropic:
        """Lazy-initialize the Anthropic client."""
        if self._client is None:
            self._client = AsyncAnthropic(api_key=self.api_key)
        return self._client
    
    async def generate(
        self,
        intersection: Dict[str, Any],
        template_type: str = "utility",
        additional_context: Optional[str] = None
    ) -> AppSpec:
        """
        Generate an app specification from a trend intersection.
        
        Args:
            intersection: Trend intersection data containing:
                - keywords: List of trend keywords
                - category: Matched category
                - confidence: Match confidence score
                - metadata: Additional trend metadata
            template_type: Base template type (utility, wallpaper, soundboard, etc.)
            additional_context: Optional additional context for generation
        
        Returns:
            AppSpec: Complete app specification
        
        Raises:
            SpecGenerationError: If generation fails
        """
        try:
            prompt = self._build_prompt(intersection, template_type, additional_context)
            
            logger.debug(f"Generating spec for intersection: {intersection.get('keywords', [])}")
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                system=self._get_system_prompt()
            )
            
            # Extract JSON from response
            content = response.content[0].text
            spec_data = self._parse_response(content)
            
            # Add metadata
            spec_data['template_type'] = template_type
            spec_data['source_intersection_id'] = intersection.get('id')
            
            spec = AppSpec.from_dict(spec_data)
            
            logger.info(f"Generated spec: {spec.name} ({spec.package_name})")
            return spec
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude response as JSON: {e}")
            raise SpecGenerationError(f"Invalid JSON in response: {e}", cause=e)
        except Exception as e:
            logger.error(f"Spec generation failed: {e}")
            raise SpecGenerationError(f"Generation failed: {e}", cause=e)
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for Claude."""
        return """You are an expert Android app designer and product manager. 
Your task is to generate complete, production-ready app specifications based on 
trending topics and user interests.

You must respond with ONLY valid JSON matching the AppSpec schema. No markdown, 
no explanations, just the JSON object.

Guidelines:
1. Create engaging, user-friendly app concepts
2. Ensure package names follow Android conventions (lowercase, dots)
3. Prioritize features that are achievable with template-based generation
4. Consider monetization that respects users while generating revenue
5. Keep descriptions SEO-optimized and compelling
6. Request only necessary permissions with clear justifications"""
    
    def _build_prompt(
        self,
        intersection: Dict[str, Any],
        template_type: str,
        additional_context: Optional[str]
    ) -> str:
        """Build the generation prompt."""
        keywords = intersection.get('keywords', [])
        category = intersection.get('category', 'Entertainment')
        confidence = intersection.get('confidence', 0.5)
        metadata = intersection.get('metadata', {})
        
        prompt = f"""Generate an Android app specification based on these trending topics:

TRENDING KEYWORDS: {', '.join(keywords)}
CATEGORY: {category}
CONFIDENCE SCORE: {confidence:.2f}
TEMPLATE TYPE: {template_type}

Additional trend metadata:
{json.dumps(metadata, indent=2)}

Generate a complete AppSpec JSON with:
1. name: Catchy app name incorporating trends
2. package_name: Valid Android package (com.trendweaver.appname format)
3. description: Short Play Store description (80 chars max)
4. full_description: Detailed description (4000 chars max)
5. keywords: SEO keywords array
6. features: Array of FeatureSpec objects with name, description, priority (1-5)
7. ui_spec: UISpec with theme, colors, screens array, navigation_type
8. monetization: Type and configuration
9. permissions: Required permissions with justification strings
10. assets: Required graphics, sounds, etc.

{f'Additional context: {additional_context}' if additional_context else ''}

Respond with ONLY the JSON object:"""
        
        return prompt
    
    def _parse_response(self, content: str) -> Dict[str, Any]:
        """Parse the Claude response and extract JSON."""
        # Try direct JSON parse first
        content = content.strip()
        
        # Remove markdown code blocks if present
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        
        content = content.strip()
        
        return json.loads(content)
    
    async def generate_batch(
        self,
        intersections: List[Dict[str, Any]],
        template_type: str = "utility",
        concurrency: int = 3
    ) -> List[AppSpec]:
        """
        Generate specs for multiple intersections concurrently.
        
        Args:
            intersections: List of trend intersections
            template_type: Base template type
            concurrency: Maximum concurrent generations
        
        Returns:
            List of generated AppSpecs (failed generations are skipped)
        """
        semaphore = asyncio.Semaphore(concurrency)
        
        async def generate_with_semaphore(intersection: Dict[str, Any]) -> Optional[AppSpec]:
            async with semaphore:
                try:
                    return await self.generate(intersection, template_type)
                except SpecGenerationError as e:
                    logger.warning(f"Skipping failed generation: {e}")
                    return None
        
        tasks = [generate_with_semaphore(i) for i in intersections]
        results = await asyncio.gather(*tasks)
        
        return [spec for spec in results if spec is not None]
    
    async def close(self):
        """Close the API client."""
        if self._client is not None:
            await self._client.close()
            self._client = None


# Convenience function for one-off generation
async def generate_spec(
    api_key: str,
    intersection: Dict[str, Any],
    template_type: str = "utility"
) -> AppSpec:
    """
    Convenience function for one-off spec generation.
    
    Args:
        api_key: Anthropic API key
        intersection: Trend intersection data
        template_type: Base template type
    
    Returns:
        Generated AppSpec
    """
    generator = SpecGenerator(api_key)
    try:
        return await generator.generate(intersection, template_type)
    finally:
        await generator.close()
