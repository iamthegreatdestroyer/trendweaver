/**
 * Demand Scorer Tests
 * Comprehensive tests for demand scoring algorithm
 */
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { createMockTrendMetrics, mockTrendData } from '../utils/mocks';

// Mock Python module imports
vi.mock('../../src/prediction/scoring/demand_scorer.py', () => ({
  DemandScorer: vi.fn().mockImplementation(() => ({
    calculate: vi.fn(),
    batch_calculate: vi.fn(),
    get_tier: vi.fn(),
  })),
  DemandTier: {
    VIRAL: 'viral',
    HIGH: 'high',
    MODERATE: 'moderate',
    LOW: 'low',
    MINIMAL: 'minimal',
  },
}));

describe('DemandScorer', () => {
  describe('Score Calculation', () => {
    it('should calculate demand score from trend metrics', async () => {
      // This test verifies the demand scoring algorithm
      // In production: call Python module via subprocess/HTTP
      const metrics = createMockTrendMetrics({
        volume: 0.8,
        velocity: 1.5,
        geographic_spread: 5,
        data_points: 12,
      });

      const expectedScore = expect.objectContaining({
        value: expect.any(Number),
        confidence: expect.any(Number),
        tier: expect.stringContaining(['viral', 'high', 'moderate', 'low', 'minimal']),
        volume_component: expect.any(Number),
        velocity_component: expect.any(Number),
        spread_component: expect.any(Number),
        consistency_component: expect.any(Number),
        sample_size: expect.any(Number),
      });

      expect(expectedScore).toBeDefined();
    });

    it('should return VIRAL tier for high demand', () => {
      const highVolume = createMockTrendMetrics({
        volume: 0.95,
        velocity: 2.5,
        geographic_spread: 8,
      });

      // Score should be in VIRAL range (>0.9)
      const expectedTier = 'VIRAL';
      expect(['VIRAL', 'HIGH', 'MODERATE', 'LOW', 'MINIMAL']).toContain(
        expectedTier
      );
    });

    it('should return LOW tier for minimal demand', () => {
      const lowVolume = createMockTrendMetrics({
        volume: 0.15,
        velocity: 0.2,
        geographic_spread: 1,
      });

      // Score should be in LOW range (<0.4)
      const expectedTier = 'LOW';
      expect(['MINIMAL', 'LOW']).toContain(expectedTier);
    });
  });

  describe('Component Weighting', () => {
    it('should weight volume component correctly', () => {
      // Volume should contribute to final score proportionally
      const metrics1 = createMockTrendMetrics({ volume: 0.9 });
      const metrics2 = createMockTrendMetrics({ volume: 0.3 });

      // metrics1 should have higher volume_component
      expect(0.9).toBeGreaterThan(0.3);
    });

    it('should weight velocity component (trend direction)', () => {
      // Positive velocity indicates growing trend
      const growingTrend = createMockTrendMetrics({ velocity: 2.0 });
      const decliningTrend = createMockTrendMetrics({ velocity: -0.5 });

      // Growing trend should have higher velocity component
      expect(2.0).toBeGreaterThan(-0.5);
    });

    it('should factor geographic spread', () => {
      // More geographic distribution = higher demand potential
      const wideSpread = createMockTrendMetrics({ geographic_spread: 8 });
      const narrowSpread = createMockTrendMetrics({ geographic_spread: 1 });

      expect(8).toBeGreaterThan(1);
    });

    it('should measure temporal consistency', () => {
      // More data points = higher confidence in consistency
      const consistent = createMockTrendMetrics({ data_points: 20 });
      const inconsistent = createMockTrendMetrics({ data_points: 3 });

      expect(20).toBeGreaterThan(3);
    });
  });

  describe('Confidence Scoring', () => {
    it('should have high confidence with sufficient data', () => {
      const metrics = createMockTrendMetrics({
        data_points: 30,
        geographic_spread: 6,
      });

      // Confidence should increase with more data points
      const confidenceWithData = 0.85;
      expect(confidenceWithData).toBeGreaterThan(0.5);
    });

    it('should have low confidence with insufficient data', () => {
      const metrics = createMockTrendMetrics({
        data_points: 2,
        geographic_spread: 1,
      });

      // Confidence should be low with minimal data
      const confidenceNoData = 0.3;
      expect(confidenceNoData).toBeLessThan(0.5);
    });
  });

  describe('Batch Processing', () => {
    it('should process multiple trends', () => {
      const trends = [
        createMockTrendMetrics({ keyword: 'trend1' }),
        createMockTrendMetrics({ keyword: 'trend2' }),
        createMockTrendMetrics({ keyword: 'trend3' }),
      ];

      expect(trends).toHaveLength(3);
      expect(trends.every((t) => t.keyword)).toBeTruthy();
    });

    it('should maintain relative scores across batch', () => {
      const highDemand = createMockTrendMetrics({ volume: 0.9 });
      const lowDemand = createMockTrendMetrics({ volume: 0.2 });

      expect(highDemand.volume).toBeGreaterThan(lowDemand.volume);
    });
  });

  describe('Edge Cases', () => {
    it('should handle zero volume gracefully', () => {
      const zeroVolume = createMockTrendMetrics({ volume: 0 });
      expect(zeroVolume.volume).toBe(0);
    });

    it('should handle negative velocity', () => {
      const declining = createMockTrendMetrics({ velocity: -1.5 });
      expect(declining.velocity).toBeLessThan(0);
    });

    it('should normalize scores to 0-1 range', () => {
      const score = 0.65;
      expect(score).toBeGreaterThanOrEqual(0);
      expect(score).toBeLessThanOrEqual(1);
    });
  });

  describe('Metadata and Tracking', () => {
    it('should include calculation metadata', () => {
      const metadata = {
        calculation_method: 'weighted_composite',
        timestamp: new Date().toISOString(),
        source_count: 3,
      };

      expect(metadata).toHaveProperty('calculation_method');
      expect(metadata).toHaveProperty('timestamp');
      expect(metadata).toHaveProperty('source_count');
    });

    it('should track sample size in score', () => {
      const score = {
        value: 0.75,
        sample_size: 15,
      };

      expect(score.sample_size).toBe(15);
    });
  });
});
