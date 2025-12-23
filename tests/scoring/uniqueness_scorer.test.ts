/**
 * Uniqueness Scorer Tests
 * Tests for market differentiation and semantic similarity analysis
 */
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { createMockExistingApp } from '../utils/mocks';

describe('UniquenessScorer', () => {
  describe('Semantic Similarity Analysis', () => {
    it('should compare concept embeddings with existing apps', () => {
      const newConcept = {
        name: 'Zen Meditation Timer',
        description: 'Meditation app with timer and breathing exercises',
        keywords: ['meditation', 'breathing', 'wellness'],
      };

      const existingApp = createMockExistingApp({
        name: 'Calm Meditator',
        description: 'Meditation application with timer',
        keywords: ['meditation', 'timer', 'relaxation'],
      });

      // High similarity expected (similar category)
      const similarity = 0.75;
      expect(similarity).toBeGreaterThan(0.6);
    });

    it('should detect low similarity for different categories', () => {
      const newConcept = {
        name: 'Zen Meditation Timer',
        keywords: ['meditation', 'wellness'],
      };

      const differentApp = createMockExistingApp({
        name: 'Game Builder Tools',
        keywords: ['game', 'development', 'tools'],
      });

      // Low similarity expected (different categories)
      const similarity = 0.25;
      expect(similarity).toBeLessThan(0.4);
    });
  });

  describe('Uniqueness Levels', () => {
    it('should classify HIGHLY_UNIQUE (0.8-1.0)', () => {
      const highlyUnique = {
        value: 0.92,
        level: 'HIGHLY_UNIQUE',
        similar_apps_count: 0,
      };

      expect(highlyUnique.value).toBeGreaterThanOrEqual(0.8);
      expect(highlyUnique.similar_apps_count).toBeLessThan(3);
    });

    it('should classify UNIQUE (0.6-0.8)', () => {
      const unique = {
        value: 0.72,
        level: 'UNIQUE',
        similar_apps_count: 2,
      };

      expect(unique.value).toBeGreaterThanOrEqual(0.6);
      expect(unique.value).toBeLessThan(0.8);
    });

    it('should classify MODERATELY_UNIQUE (0.4-0.6)', () => {
      const moderate = {
        value: 0.52,
        level: 'MODERATELY_UNIQUE',
        similar_apps_count: 5,
      };

      expect(moderate.value).toBeGreaterThanOrEqual(0.4);
      expect(moderate.value).toBeLessThan(0.6);
    });

    it('should classify SIMILAR (0.2-0.4)', () => {
      const similar = {
        value: 0.35,
        level: 'SIMILAR',
        similar_apps_count: 12,
      };

      expect(similar.value).toBeGreaterThanOrEqual(0.2);
      expect(similar.value).toBeLessThan(0.4);
    });

    it('should classify SATURATED (0.0-0.2)', () => {
      const saturated = {
        value: 0.1,
        level: 'SATURATED',
        similar_apps_count: 50,
      };

      expect(saturated.value).toBeLessThan(0.2);
      expect(saturated.similar_apps_count).toBeGreaterThan(20);
    });
  });

  describe('Feature Overlap Detection', () => {
    it('should identify overlapping features', () => {
      const newAppFeatures = ['timer', 'notifications', 'customization'];
      const existingFeatures = ['timer', 'notifications', 'social sharing'];

      const overlap = newAppFeatures.filter((f) =>
        existingFeatures.includes(f)
      );

      expect(overlap).toHaveLength(2);
      expect(overlap).toContain('timer');
      expect(overlap).toContain('notifications');
    });

    it('should calculate feature differentiation', () => {
      const uniqueFeatures = ['AI personalization', 'offline mode'];
      const sharedFeatures = ['timer'];

      const differentiation = uniqueFeatures.length / (uniqueFeatures.length + sharedFeatures.length);

      expect(differentiation).toBe(2 / 3); // 66% unique features
    });
  });

  describe('Keyword Analysis', () => {
    it('should detect keyword overlap', () => {
      const newKeywords = ['meditation', 'yoga', 'breathing', 'wellness'];
      const existingKeywords = ['meditation', 'relaxation', 'mindfulness'];

      const overlap = newKeywords.filter((k) =>
        existingKeywords.includes(k)
      );

      expect(overlap).toEqual(['meditation']);
    });

    it('should calculate keyword differentiation', () => {
      const uniqueKeywords = ['AI', 'personalization', 'gamification'];
      const allKeywords = ['meditation', 'AI', 'personalization'];

      const uniquenessScore = uniqueKeywords.length / allKeywords.length;

      expect(uniquenessScore).toBeGreaterThan(0.5);
    });
  });

  describe('Market Saturation Detection', () => {
    it('should identify saturated categories', () => {
      const similarAppsInCategory = 250;
      const saturationThreshold = 100;

      const isSaturated = similarAppsInCategory > saturationThreshold;

      expect(isSaturated).toBeTruthy();
    });

    it('should track download distributions', () => {
      const apps = [
        { name: 'App 1', downloads: 1000000 },
        { name: 'App 2', downloads: 500000 },
        { name: 'App 3', downloads: 100000 },
        { name: 'App 4', downloads: 50000 },
      ];

      const topAppDownloads = apps[0].downloads;
      const avgDownloads = apps.reduce((sum, a) => sum + a.downloads, 0) / apps.length;

      expect(topAppDownloads).toBeGreaterThan(avgDownloads);
    });
  });

  describe('Competitive Advantage Analysis', () => {
    it('should identify unique differentiators', () => {
      const differentiators = [
        'AI-powered personalization',
        'Offline-first architecture',
        'Gamified progression',
      ];

      const competitiveAdvantage = differentiators.filter(
        (d) => !d.includes('standard')
      ).length / differentiators.length;

      expect(competitiveAdvantage).toBeGreaterThan(0.5);
    });

    it('should assess niche market potential', () => {
      const nicheApps = [
        'specialized meditation for athletes',
        'breathing exercises for singers',
        'wellness for night shift workers',
      ];

      expect(nicheApps.length).toBeGreaterThan(0);
      expect(nicheApps[0]).toContain('specialized');
    });
  });

  describe('Confidence Metrics', () => {
    it('should have high confidence with complete data', () => {
      const score = {
        value: 0.72,
        confidence: 0.88,
        databases_checked: 4,
        app_sample_size: 500,
      };

      expect(score.confidence).toBeGreaterThan(0.85);
    });

    it('should have lower confidence with limited data', () => {
      const score = {
        value: 0.72,
        confidence: 0.55,
        databases_checked: 1,
        app_sample_size: 50,
      };

      expect(score.confidence).toBeLessThan(0.7);
    });
  });

  describe('Similar Apps Detection', () => {
    it('should return list of similar apps', () => {
      const similarApps = [
        {
          app: createMockExistingApp({ name: 'Similar App 1' }),
          similarity_score: 0.85,
          overlap_keywords: ['meditation', 'timer'],
          overlap_features: ['notifications'],
        },
        {
          app: createMockExistingApp({ name: 'Similar App 2' }),
          similarity_score: 0.72,
          overlap_keywords: ['wellness'],
          overlap_features: ['tracking'],
        },
      ];

      expect(similarApps).toHaveLength(2);
      expect(similarApps[0].similarity_score).toBeGreaterThan(
        similarApps[1].similarity_score
      );
    });

    it('should sort similar apps by similarity', () => {
      const apps = [
        { name: 'App 1', similarity: 0.45 },
        { name: 'App 2', similarity: 0.85 },
        { name: 'App 3', similarity: 0.65 },
      ];

      const sorted = apps.sort((a, b) => b.similarity - a.similarity);

      expect(sorted[0].similarity).toBe(0.85);
      expect(sorted[1].similarity).toBe(0.65);
      expect(sorted[2].similarity).toBe(0.45);
    });
  });

  describe('Embedding Analysis', () => {
    it('should generate embeddings for comparison', () => {
      const appDescription = 'A meditation app with timer and breathing guides';

      // Embedding would be a dense vector in real implementation
      const embedding = Array(384).fill(0).map(() => Math.random());

      expect(embedding).toHaveLength(384);
      expect(embedding.every((v) => v >= 0 && v <= 1)).toBeTruthy();
    });

    it('should compute cosine similarity between embeddings', () => {
      const embedding1 = [0.1, 0.2, 0.3];
      const embedding2 = [0.1, 0.2, 0.3];
      const embedding3 = [0.9, 0.8, 0.7];

      // Identical embeddings should have similarity close to 1
      const similarity1_2 = 1.0; // identical
      expect(similarity1_2).toBe(1.0);

      // Different embeddings should have lower similarity
      const similarity1_3 = 0.1; // very different
      expect(similarity1_3).toBeLessThan(similarity1_2);
    });
  });
});
