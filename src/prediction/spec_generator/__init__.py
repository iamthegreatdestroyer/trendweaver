"""
TrendWeaver Spec Generator Module

This module provides AI-powered application specification generation using
Claude API for transforming trend intersection data into buildable Android
app specifications.

Components:
    - AppSpec: Dataclass representing a complete Android app specification
    - SpecGenerator: Claude-powered spec generation service
    - PromptTemplates: Structured prompts for different app categories
"""

from .claude_client import AppSpec, SpecGenerator, SpecGenerationError
from .prompt_templates import PromptTemplates, AppCategory

__all__ = [
    'AppSpec',
    'SpecGenerator', 
    'SpecGenerationError',
    'PromptTemplates',
    'AppCategory',
]
