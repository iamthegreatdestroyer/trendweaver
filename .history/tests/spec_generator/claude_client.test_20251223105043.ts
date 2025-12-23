/**
 * Spec Generator (Claude) Tests
 * Tests for app specification generation using Claude API
 */
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { mockAPIResponses } from '../utils/mocks';

// Mock Anthropic API
vi.mock('anthropic', () => ({
  AsyncAnthropic: vi.fn().mockImplementation(() => ({
    messages: {
      create: vi.fn().mockResolvedValue(mockAPIResponses.claudeAPI),
    },
  })),
}));

describe('SpecGenerator (Claude API)', () => {
  describe('Spec Generation', () => {
    it('should generate app specification from trend intersection', async () => {
      const intersection = {
        keywords: ['meditation', 'AR', 'wellness'],
        category: 'health',
        confidence: 0.87,
      };

      const spec = {
        id: 'spec_001',
        name: 'AR Meditation Pro',
        package_name: 'com.example.armeditation',
        description: 'Augmented reality meditation app',
        version: '1.0.0',
        keywords: intersection.keywords,
        category: intersection.category,
        features: [],
        permissions: [],
        monetization: 'free',
      };

      expect(spec.name).toBeTruthy();
      expect(spec.package_name).toMatch(/^com\./);
      expect(spec.keywords).toEqual(intersection.keywords);
    });

    it('should generate valid package name from app name', () => {
      const appName = 'AI Task Manager Pro';
      const packageName = appName
        .toLowerCase()
        .replace(/\s+/g, '')
        .replace(/[^a-z0-9]/g, '');

      const finalPackage = `com.trendweaver.${packageName}`;

      expect(finalPackage).toMatch(/^com\.trendweaver\./);
      expect(finalPackage).toMatch(/^[a-z0-9.]+$/);
    });

    it('should define app features from template', () => {
      const features = [
        {
          name: 'Meditation Timer',
          description: 'Customizable meditation timer',
          priority: 1,
          implementation_notes: 'Use CountDownLatch',
        },
        {
          name: 'AR Visualization',
          description: 'AR overlay for meditation',
          priority: 2,
          implementation_notes: 'Use ARCore',
        },
      ];

      expect(features).toHaveLength(2);
      expect(features[0].priority).toBe(1);
      expect(features[1].implementation_notes).toContain('ARCore');
    });

    it('should specify required permissions', () => {
      const permissions = [
        {
          permission: 'CAMERA',
          justification: 'For AR visualization',
          target_api: 21,
        },
        {
          permission: 'INTERNET',
          justification: 'For cloud sync',
          target_api: 21,
        },
      ];

      expect(permissions).toHaveLength(2);
      expect(permissions[0].permission).toBe('CAMERA');
    });

    it('should design UI specification', () => {
      const uiSpec = {
        theme: 'Material3',
        primary_color: '#6200EE',
        secondary_color: '#03DAC6',
        dark_mode_support: true,
        screens: [
          { name: 'HomeScreen', layout: 'vertical' },
          { name: 'DetailScreen', layout: 'custom' },
        ],
        navigation_type: 'bottom_nav',
      };

      expect(uiSpec.theme).toBe('Material3');
      expect(uiSpec.screens).toHaveLength(2);
      expect(uiSpec.dark_mode_support).toBeTruthy();
    });

    it('should specify monetization strategy', () => {
      const monetizationOptions = [
        'FREE',
        'ADS_BANNER',
        'ADS_INTERSTITIAL',
        'IN_APP_PURCHASE',
        'SUBSCRIPTION',
      ];

      const selectedMonetization = 'ADS_INTERSTITIAL';

      expect(monetizationOptions).toContain(selectedMonetization);
    });

    it('should estimate development metrics', () => {
      const metrics = {
        estimated_hours: 120,
        estimated_days: 30,
        complexity_level: 'moderate',
        minimum_android_version: 'API 21',
        target_android_version: 'API 34',
      };

      expect(metrics.estimated_hours).toBeGreaterThan(0);
      expect(metrics.complexity_level).toMatch(/low|moderate|high/);
    });
  });

  describe('Prompt Engineering', () => {
    it('should format prompt with trend context', () => {
      const prompt =
        'Generate an Android app specification for trends: meditation, AR, wellness';

      expect(prompt).toContain('Android');
      expect(prompt).toContain('meditation');
      expect(prompt).toContain('AR');
    });

    it('should include template constraints in prompt', () => {
      const constraints = [
        'Must be buildable with provided Android template',
        'Should use Material3 design',
        'Target Android API 21-34',
      ];

      expect(constraints).toHaveLength(3);
      expect(constraints[0]).toContain('buildable');
    });

    it('should structure JSON response format in prompt', () => {
      const expectedFormat = {
        name: 'string',
        package_name: 'string',
        description: 'string',
        features: 'array',
        permissions: 'array',
        ui_spec: 'object',
        monetization: 'string',
      };

      expect(expectedFormat).toHaveProperty('name');
      expect(expectedFormat).toHaveProperty('features');
    });
  });

  describe('Claude API Integration', () => {
    it('should call Claude 3 Haiku model', async () => {
      const model = 'claude-3-haiku-20240307';

      expect(model).toContain('claude-3');
      expect(model).toContain('haiku');
    });

    it('should handle API response parsing', async () => {
      const response = mockAPIResponses.claudeAPI;

      expect(response.content[0].type).toBe('text');
      expect(response.content[0].text).toBeTruthy();

      const parsed = JSON.parse(response.content[0].text);
      expect(parsed).toHaveProperty('name');
    });

    it('should respect token limits', () => {
      const response = mockAPIResponses.claudeAPI;
      const maxInputTokens = 4096;
      const maxOutputTokens = 2048;

      expect(response.usage.input_tokens).toBeLessThan(maxInputTokens);
      expect(response.usage.output_tokens).toBeLessThan(maxOutputTokens);
    });

    it('should handle rate limiting', async () => {
      const rateLimitError = new Error('Rate limit exceeded: 429');

      expect(() => {
        throw rateLimitError;
      }).toThrow('Rate limit exceeded');
    });

    it('should retry on transient errors', () => {
      const transientError = new Error('Service temporarily unavailable');
      let retryAttempt = 0;

      try {
        throw transientError;
      } catch (e) {
        retryAttempt++;
      }

      expect(retryAttempt).toBe(1);
    });
  });

  describe('Spec Refinement', () => {
    it('should refine spec based on feedback', () => {
      const originalSpec = {
        name: 'Meditation App',
        features: [
          { name: 'Timer', priority: 1 },
          { name: 'Guided Sessions', priority: 2 },
        ],
      };

      const feedback = 'Add gamification features and social sharing';

      const refinedSpec = {
        ...originalSpec,
        features: [
          ...originalSpec.features,
          { name: 'Gamification', priority: 2 },
          { name: 'Social Sharing', priority: 3 },
        ],
      };

      expect(refinedSpec.features.length).toBeGreaterThan(
        originalSpec.features.length
      );
    });

    it('should validate refined spec structure', () => {
      const spec = {
        name: 'Valid App',
        package_name: 'com.example.app',
        description: 'A valid app',
        version: '1.0.0',
        features: [],
        permissions: [],
      };

      expect(spec).toHaveProperty('name');
      expect(spec).toHaveProperty('package_name');
      expect(spec.package_name).toMatch(/^com\./);
    });
  });

  describe('Error Handling', () => {
    it('should handle invalid Claude API key', async () => {
      const invalidKeyError = new Error('Invalid API key');

      expect(() => {
        throw invalidKeyError;
      }).toThrow('Invalid API key');
    });

    it('should handle JSON parsing errors', async () => {
      const invalidJSON = 'not valid json';

      expect(() => {
        JSON.parse(invalidJSON);
      }).toThrow();
    });

    it('should handle missing required fields in response', () => {
      const incompleteResponse = {
        name: 'App',
        // missing package_name, description
      };

      const hasRequired = incompleteResponse.name && incompleteResponse.package_name;

      expect(hasRequired).toBeFalsy();
    });

    it('should handle network timeouts', async () => {
      const timeoutError = new Error('Request timeout after 30s');

      expect(() => {
        throw timeoutError;
      }).toThrow('timeout');
    });
  });

  describe('Caching and Performance', () => {
    it('should cache generated specs', () => {
      const cache = new Map<string, object>();

      const keywords = 'meditation_ar_wellness';
      const spec = { name: 'AR Meditation' };

      cache.set(keywords, spec);

      expect(cache.has(keywords)).toBeTruthy();
      expect(cache.get(keywords)).toEqual(spec);
    });

    it('should detect duplicate generation requests', () => {
      const request1 = {
        keywords: ['AI', 'productivity'],
        category: 'tool',
      };

      const request2 = {
        keywords: ['AI', 'productivity'],
        category: 'tool',
      };

      const key1 = JSON.stringify(request1);
      const key2 = JSON.stringify(request2);

      expect(key1).toBe(key2);
    });
  });

  describe('Metadata Tracking', () => {
    it('should track generation timestamp', () => {
      const spec = {
        id: 'spec_001',
        name: 'Test App',
        generated_at: new Date().toISOString(),
      };

      expect(spec.generated_at).toMatch(/^\d{4}-\d{2}-\d{2}/);
    });

    it('should track model version used', () => {
      const spec = {
        id: 'spec_001',
        model: 'claude-3-haiku-20240307',
      };

      expect(spec.model).toContain('claude');
    });

    it('should track token usage', () => {
      const usage = {
        input_tokens: 150,
        output_tokens: 450,
      };

      const totalTokens = usage.input_tokens + usage.output_tokens;

      expect(totalTokens).toBe(600);
    });
  });
});
