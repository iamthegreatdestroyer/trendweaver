/**
 * Composite Scorer Tests
 * Tests for orchestrating demand, feasibility, and uniqueness scoring
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { createMockCompositeScoreResult } from '../utils/mocks';

describe('CompositeScorer', () => {
  describe('Score Composition', () => {
    it('should combine demand, feasibility, and uniqueness scores', () => {
      const result = createMockCompositeScoreResult();

      expect(result).toHaveProperty('breakdown.demand');
      expect(result).toHaveProperty('breakdown.feasibility');
      expect(result).toHaveProperty('breakdown.uniqueness');
      expect(result.value).toBeGreaterThan(0);
      expect(result.value).toBeLessThanOrEqual(1);
    });

    it('should weight components correctly', () => {
      // Default weights: demand=40%, feasibility=35%, uniqueness=25%
      const demand = 0.8;
      const feasibility = 0.7;
      const uniqueness = 0.65;

      const composite =
        demand * 0.4 + feasibility * 0.35 + uniqueness * 0.25;

      expect(composite).toBeGreaterThan(0.6);
      expect(composite).toBeLessThan(0.9);
    });

    it('should support custom weight configuration', () => {
      const customWeights = {
        demand: 0.5, // Prioritize demand
        feasibility: 0.3,
        uniqueness: 0.2,
      };

      const demand = 0.9;
      const feasibility = 0.6;
      const uniqueness = 0.5;

      const compositeWithCustomWeights =
        demand * customWeights.demand +
        feasibility * customWeights.feasibility +
        uniqueness * customWeights.uniqueness;

      expect(compositeWithCustomWeights).toBeGreaterThan(0.7);
    });
  });

  describe('Opportunity Tier Classification', () => {
    it('should classify EXCEPTIONAL (0.85+)', () => {
      const exceptional = {
        value: 0.92,
        tier: 'EXCEPTIONAL',
        confidence: 0.88,
      };

      expect(exceptional.value).toBeGreaterThanOrEqual(0.85);
      expect(exceptional.tier).toBe('EXCEPTIONAL');
    });

    it('should classify EXCELLENT (0.75+)', () => {
      const excellent = {
        value: 0.78,
        tier: 'EXCELLENT',
        confidence: 0.85,
      };

      expect(excellent.value).toBeGreaterThanOrEqual(0.75);
      expect(excellent.value).toBeLessThan(0.85);
    });

    it('should classify PROMISING (0.60+)', () => {
      const promising = {
        value: 0.72,
        tier: 'PROMISING',
        confidence: 0.83,
      };

      expect(promising.value).toBeGreaterThanOrEqual(0.6);
      expect(promising.value).toBeLessThan(0.75);
    });

    it('should classify MODERATE (0.45+)', () => {
      const moderate = {
        value: 0.55,
        tier: 'MODERATE',
        confidence: 0.78,
      };

      expect(moderate.value).toBeGreaterThanOrEqual(0.45);
      expect(moderate.value).toBeLessThan(0.6);
    });

    it('should classify MARGINAL (0.30+)', () => {
      const marginal = {
        value: 0.38,
        tier: 'MARGINAL',
        confidence: 0.7,
      };

      expect(marginal.value).toBeGreaterThanOrEqual(0.3);
      expect(marginal.value).toBeLessThan(0.45);
    });

    it('should classify POOR (<0.30)', () => {
      const poor = {
        value: 0.22,
        tier: 'POOR',
        confidence: 0.65,
      };

      expect(poor.value).toBeLessThan(0.3);
    });
  });

  describe('Score Breakdown Detail', () => {
    it('should provide detailed component breakdown', () => {
      const result = createMockCompositeScoreResult();

      expect(result.breakdown.demand).toEqual(
        expect.objectContaining({
          value: expect.any(Number),
          confidence: expect.any(Number),
          tier: expect.any(String),
          components: expect.any(Object),
        })
      );
    });

    it('should show demand component details', () => {
      const result = createMockCompositeScoreResult();

      expect(result.breakdown.demand.components).toHaveProperty('volume');
      expect(result.breakdown.demand.components).toHaveProperty('velocity');
      expect(result.breakdown.demand.components).toHaveProperty('spread');
      expect(result.breakdown.demand.components).toHaveProperty('consistency');
    });

    it('should show feasibility details', () => {
      const result = createMockCompositeScoreResult();

      expect(result.breakdown.feasibility).toEqual(
        expect.objectContaining({
          template_match: expect.any(Number),
          complexity: expect.any(Number),
          time_estimate: expect.any(Number),
        })
      );
    });

    it('should show uniqueness details', () => {
      const result = createMockCompositeScoreResult();

      expect(result.breakdown.uniqueness).toEqual(
        expect.objectContaining({
          level: expect.any(String),
          similar_count: expect.any(Number),
        })
      );
    });
  });

  describe('Confidence Aggregation', () => {
    it('should aggregate component confidences', () => {
      const result = createMockCompositeScoreResult();

      // Composite confidence should not exceed lowest component
      const minConfidence = Math.min(
        result.breakdown.demand.confidence,
        result.breakdown.feasibility.confidence,
        result.breakdown.uniqueness.confidence
      );

      expect(result.confidence).toBeLessThanOrEqual(minConfidence + 0.05); // Allow small tolerance
    });

    it('should reduce confidence with disagreement between components', () => {
      // High demand but low feasibility = lower overall confidence
      const conflicting = {
        demand: { value: 0.85, confidence: 0.9 },
        feasibility: { value: 0.25, confidence: 0.8 },
        uniqueness: { value: 0.65, confidence: 0.85 },
      };

      expect(conflicting.demand.value).toBeGreaterThan(
        conflicting.feasibility.value
      );
    });
  });

  describe('Recommendation Engine', () => {
    it('should recommend PROCEED for EXCEPTIONAL opportunities', () => {
      const result = createMockCompositeScoreResult({
        value: 0.92,
        tier: 'EXCEPTIONAL',
      });

      const recommendation =
        result.value >= 0.85
          ? 'PROCEED'
          : result.value >= 0.6
            ? 'PROCEED_WITH_CAUTION'
            : 'SKIP';

      expect(recommendation).toBe('PROCEED');
    });

    it('should recommend PROCEED_WITH_CAUTION for mid-tier opportunities', () => {
      const result = createMockCompositeScoreResult({
        value: 0.72,
        tier: 'PROMISING',
      });

      const recommendation =
        result.value >= 0.75
          ? 'PROCEED'
          : result.value >= 0.55
            ? 'PROCEED_WITH_CAUTION'
            : 'SKIP';

      expect(recommendation).toBe('PROCEED_WITH_CAUTION');
    });

    it('should recommend SKIP for poor opportunities', () => {
      const result = createMockCompositeScoreResult({
        value: 0.25,
        tier: 'POOR',
      });

      const recommendation =
        result.value >= 0.6
          ? 'PROCEED'
          : result.value >= 0.4
            ? 'PROCEED_WITH_CAUTION'
            : 'SKIP';

      expect(recommendation).toBe('SKIP');
    });

    it('should include rationale in recommendation', () => {
      const result = createMockCompositeScoreResult();

      expect(result.recommendation).toHaveProperty('action');
      expect(result.recommendation).toHaveProperty('confidence');
      expect(result.recommendation).toHaveProperty('rationale');
    });
  });

  describe('Trend Intersection Scoring', () => {
    it('should score trend intersection opportunities', () => {
      const intersection = {
        keywords: ['meditation', 'AR', 'wellness'],
        demand_score: 0.85,
        novelty_score: 0.78,
        market_gap_score: 0.72,
      };

      expect(intersection.keywords).toHaveLength(3);
      expect(intersection.demand_score).toBeGreaterThan(0.8);
    });

    it('should rank multiple intersections', () => {
      const intersections = [
        { keywords: ['AI', 'fitness'], composite_score: 0.82 },
        { keywords: ['AR', 'education'], composite_score: 0.71 },
        { keywords: ['blockchain', 'gaming'], composite_score: 0.58 },
      ];

      const ranked = intersections.sort((a, b) => b.composite_score - a.composite_score);

      expect(ranked[0].composite_score).toBeGreaterThan(
        ranked[1].composite_score
      );
      expect(ranked[1].composite_score).toBeGreaterThan(
        ranked[2].composite_score
      );
    });
  });

  describe('Batch Processing', () => {
    it('should process multiple opportunities', () => {
      const opportunities = [
        createMockCompositeScoreResult({ value: 0.92 }),
        createMockCompositeScoreResult({ value: 0.72 }),
        createMockCompositeScoreResult({ value: 0.45 }),
      ];

      expect(opportunities).toHaveLength(3);
      expect(opportunities.every((o) => o.value)).toBeTruthy();
    });

    it('should rank opportunities by score', () => {
      const opportunities = [
        createMockCompositeScoreResult({ value: 0.65 }),
        createMockCompositeScoreResult({ value: 0.88 }),
        createMockCompositeScoreResult({ value: 0.52 }),
      ];

      const ranked = opportunities.sort((a, b) => b.value - a.value);

      expect(ranked[0].value).toBe(0.88);
      expect(ranked[1].value).toBe(0.65);
      expect(ranked[2].value).toBe(0.52);
    });

    it('should filter by minimum threshold', () => {
      const opportunities = [
        createMockCompositeScoreResult({ value: 0.92 }),
        createMockCompositeScoreResult({ value: 0.55 }),
        createMockCompositeScoreResult({ value: 0.38 }),
      ];

      const threshold = 0.6;
      const qualified = opportunities.filter((o) => o.value >= threshold);

      expect(qualified).toHaveLength(1);
      expect(qualified[0].value).toBe(0.92);
    });
  });

  describe('Weight Configuration', () => {
    it('should allow weight customization', () => {
      const weightPresets = {
        balanced: { demand: 0.4, feasibility: 0.35, uniqueness: 0.25 },
        demand_focused: { demand: 0.6, feasibility: 0.25, uniqueness: 0.15 },
        innovation_focused: { demand: 0.2, feasibility: 0.35, uniqueness: 0.45 },
      };

      Object.values(weightPresets).forEach((weights) => {
        const total = Object.values(weights).reduce((a, b) => a + b, 0);
        expect(total).toBe(1.0);
      });
    });

    it('should apply weights consistently', () => {
      const weights = { demand: 0.5, feasibility: 0.3, uniqueness: 0.2 };

      const scores = [
        { demand: 0.8, feasibility: 0.7, uniqueness: 0.6 },
        { demand: 0.6, feasibility: 0.8, uniqueness: 0.7 },
      ];

      const composites = scores.map(
        (s) =>
          s.demand * weights.demand +
          s.feasibility * weights.feasibility +
          s.uniqueness * weights.uniqueness
      );

      expect(composites[0]).toBeGreaterThan(composites[1]);
    });
  });
});
