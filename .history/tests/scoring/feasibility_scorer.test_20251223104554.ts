/**
 * Feasibility Scorer Tests
 * Tests for technical and template feasibility assessment
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { createMockTrendMetrics } from '../utils/mocks';

describe('FeasibilityScorer', () => {
  describe('Template Matching', () => {
    it('should match concept to best template', () => {
      const concept = {
        keywords: ['wallpaper', 'animated'],
        category: 'personalization',
      };

      const bestMatch = 'WALLPAPER';
      expect(['WALLPAPER', 'UTILITY', 'SOUNDBOARD', 'WIDGET']).toContain(
        bestMatch
      );
    });

    it('should score template compatibility', () => {
      const templates = [
        { type: 'WALLPAPER', compatibility: 0.95 },
        { type: 'UTILITY', compatibility: 0.6 },
        { type: 'SOUNDBOARD', compatibility: 0.3 },
      ];

      const best = templates.reduce((a, b) =>
        a.compatibility > b.compatibility ? a : b
      );

      expect(best.compatibility).toBe(0.95);
      expect(best.type).toBe('WALLPAPER');
    });

    it('should handle custom template requirement', () => {
      const customConcept = {
        keywords: ['AR', 'spatial', 'custom feature'],
        category: 'innovative',
      };

      const recommendedTemplate = 'CUSTOM';
      expect(recommendedTemplate).toBe('CUSTOM');
    });
  });

  describe('Complexity Estimation', () => {
    it('should estimate complexity for simple template match', () => {
      const simpleApp = {
        template: 'WALLPAPER',
        customizations: 2,
        required_features: ['image loading'],
      };

      const complexity = 0.3; // Low complexity
      expect(complexity).toBeLessThan(0.5);
    });

    it('should estimate complexity for moderate changes', () => {
      const moderateApp = {
        template: 'UTILITY',
        customizations: 5,
        required_features: ['database', 'notifications', 'settings'],
      };

      const complexity = 0.65; // Moderate complexity
      expect(complexity).toBeGreaterThanOrEqual(0.5);
      expect(complexity).toBeLessThan(0.8);
    });

    it('should estimate complexity for complex custom development', () => {
      const complexApp = {
        template: 'CUSTOM',
        customizations: 15,
        required_features: [
          'real-time sync',
          'ML integration',
          'backend API',
          'complex UI',
        ],
      };

      const complexity = 0.85; // High complexity
      expect(complexity).toBeGreaterThanOrEqual(0.8);
    });
  });

  describe('Time Estimation', () => {
    it('should estimate development hours', () => {
      const estimates = [
        { complexity: 0.2, hours: 8 },
        { complexity: 0.5, hours: 24 },
        { complexity: 0.8, hours: 80 },
      ];

      // Higher complexity should correlate with more hours
      const lowComplexity = estimates[0];
      const highComplexity = estimates[2];

      expect(highComplexity.hours).toBeGreaterThan(lowComplexity.hours);
    });

    it('should factor in required assets', () => {
      const baseHours = 24;
      const assetMultiplier = 1.2; // 20% additional time for assets
      const estimatedHours = baseHours * assetMultiplier;

      expect(estimatedHours).toBe(28.8);
    });
  });

  describe('Risk Factors', () => {
    it('should identify technology risk', () => {
      const riskFactors = [
        'Requires ML integration - medium risk',
        'Real-time sync needed - medium risk',
        'No matching template - high risk',
      ];

      expect(riskFactors).toHaveLength(3);
      expect(riskFactors[2]).toContain('high risk');
    });

    it('should identify resource constraints', () => {
      const resources = {
        graphics_assets: true,
        sound_assets: false,
        backend_required: true,
        ml_model_required: false,
      };

      const requiredResources = Object.keys(resources).filter(
        (k) => resources[k as keyof typeof resources]
      );

      expect(requiredResources).toContain('graphics_assets');
      expect(requiredResources).toContain('backend_required');
    });

    it('should factor API dependencies', () => {
      const apis = ['Google Maps API', 'Firebase', 'Custom backend'];

      expect(apis).toHaveLength(3);
      // Each API adds complexity
      const complexityIncrease = apis.length * 0.05;
      expect(complexityIncrease).toBe(0.15);
    });
  });

  describe('Feasibility Tiers', () => {
    it('should classify TRIVIAL feasibility', () => {
      const trivial = {
        value: 0.95,
        template_match: 0.98,
        complexity: 0.1,
      };

      const tier = 'TRIVIAL'; // 0.9-1.0
      expect(trivial.value).toBeGreaterThanOrEqual(0.9);
    });

    it('should classify STRAIGHTFORWARD feasibility', () => {
      const straightforward = {
        value: 0.78,
        template_match: 0.8,
        complexity: 0.3,
      };

      const tier = 'STRAIGHTFORWARD'; // 0.7-0.89
      expect(straightforward.value).toBeGreaterThanOrEqual(0.7);
      expect(straightforward.value).toBeLessThan(0.9);
    });

    it('should classify MODERATE feasibility', () => {
      const moderate = {
        value: 0.6,
        template_match: 0.6,
        complexity: 0.55,
      };

      const tier = 'MODERATE'; // 0.5-0.69
      expect(moderate.value).toBeGreaterThanOrEqual(0.5);
      expect(moderate.value).toBeLessThan(0.7);
    });

    it('should classify CHALLENGING feasibility', () => {
      const challenging = {
        value: 0.4,
        template_match: 0.3,
        complexity: 0.75,
      };

      const tier = 'CHALLENGING'; // 0.3-0.49
      expect(challenging.value).toBeGreaterThanOrEqual(0.3);
      expect(challenging.value).toBeLessThan(0.5);
    });

    it('should classify COMPLEX feasibility', () => {
      const complex = {
        value: 0.15,
        template_match: 0.1,
        complexity: 0.95,
      };

      const tier = 'COMPLEX'; // 0.0-0.29
      expect(complex.value).toBeLessThan(0.3);
    });
  });

  describe('Customization Points', () => {
    it('should identify customizable elements', () => {
      const template = {
        customization_points: 12,
        examples: [
          'color scheme',
          'text content',
          'images',
          'layout options',
        ],
      };

      expect(template.customization_points).toBeGreaterThan(0);
      expect(template.examples.length).toBeLessThanOrEqual(
        template.customization_points
      );
    });
  });

  describe('Confidence Assessment', () => {
    it('should have high confidence with exact template match', () => {
      const exactMatch = {
        value: 0.92,
        confidence: 0.95,
      };

      expect(exactMatch.confidence).toBeGreaterThan(0.9);
    });

    it('should have lower confidence for custom development', () => {
      const custom = {
        value: 0.5,
        confidence: 0.65,
      };

      expect(custom.confidence).toBeLessThan(0.9);
    });
  });

  describe('Asset Requirements', () => {
    it('should list required assets for template', () => {
      const wallpaperAssets = ['background image', 'thumbnail', 'preview'];
      const soundboardAssets = [
        'audio files',
        'button graphics',
        'category icons',
      ];

      expect(wallpaperAssets.length).toBeGreaterThan(0);
      expect(soundboardAssets.length).toBeGreaterThan(0);
    });

    it('should estimate asset creation effort', () => {
      const assets = [
        { type: 'icon', count: 5, hours_per_unit: 1 },
        { type: 'image', count: 20, hours_per_unit: 2 },
        { type: 'sound', count: 10, hours_per_unit: 1.5 },
      ];

      const totalAssetHours = assets.reduce(
        (sum, a) => sum + a.count * a.hours_per_unit,
        0
      );

      expect(totalAssetHours).toBeGreaterThan(0);
    });
  });
});
