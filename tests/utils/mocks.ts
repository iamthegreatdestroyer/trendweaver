/**
 * Test Mock Utilities
 * Provides factories and mock implementations for testing
 */
import { vi } from 'vitest';

export const mockElectronIPC = {
  invoke: vi.fn(),
  send: vi.fn(),
  on: vi.fn(),
  off: vi.fn(),
  once: vi.fn(),
};

export const mockTrendData = {
  basic: {
    keyword: 'AI chatbot',
    volume: 85,
    velocity: 1.23,
    geographic_spread: 5,
    data_points: 12,
    source: 'google_trends',
  },
  high_demand: {
    keyword: 'machine learning app',
    volume: 150,
    velocity: 2.5,
    geographic_spread: 8,
    data_points: 20,
    source: 'reddit',
  },
  low_demand: {
    keyword: 'obscure tech',
    volume: 10,
    velocity: 0.1,
    geographic_spread: 1,
    data_points: 3,
    source: 'news_api',
  },
};

export const mockAppSpec = {
  basic: {
    id: 'test-app-001',
    name: 'Test App',
    package_name: 'com.test.app',
    description: 'A test application',
    version: '1.0.0',
    keywords: ['test'],
    category: 'utility',
    features: [],
    permissions: [],
    ui_spec: {
      theme: 'Material3',
      primary_color: '#6200EE',
    },
    monetization: 'free',
    generated_at: new Date().toISOString(),
  },
};

export const mockAPIResponses = {
  newsAPI: {
    status: 'ok',
    totalResults: 100,
    articles: [
      {
        source: { id: 'techcrunch', name: 'TechCrunch' },
        author: 'Test Author',
        title: 'New AI Trend',
        description: 'An article about AI',
        url: 'https://example.com',
        urlToImage: 'https://example.com/image.jpg',
        publishedAt: new Date().toISOString(),
        content: 'Content here',
      },
    ],
  },
  redditAPI: {
    data: {
      children: [
        {
          data: {
            title: 'Trending discussion',
            score: 1000,
            num_comments: 50,
            url: 'https://reddit.com/r/test',
            created_utc: Math.floor(Date.now() / 1000),
          },
        },
      ],
    },
  },
  googleTrends: {
    now: [
      {
        title: 'Top trending search',
        description: 'This is trending now',
        image: 'https://example.com/trend.jpg',
        articles: [],
        ht: '/trend/s/12345',
      },
    ],
  },
  claudeAPI: {
    id: 'msg_123',
    type: 'message',
    role: 'assistant',
    content: [
      {
        type: 'text',
        text: '{"name": "Generated App", "description": "AI generated app spec"}',
      },
    ],
    model: 'claude-3-haiku-20240307',
    stop_reason: 'end_turn',
    usage: { input_tokens: 100, output_tokens: 50 },
  },
};

export function createMockExistingApp(overrides = {}) {
  return {
    id: 'app_001',
    name: 'Existing App',
    description: 'An existing app in the market',
    category: 'productivity',
    keywords: ['productivity', 'tools'],
    features: ['notes', 'reminders'],
    download_count: 100000,
    rating: 4.5,
    embedding: null,
    ...overrides,
  };
}

export function createMockTrendMetrics(overrides = {}) {
  return {
    trend_id: 'trend_001',
    keyword: 'test trend',
    volume: 0.75,
    velocity: 1.5,
    geographic_spread: 4,
    data_points: 10,
    source: 'test_source',
    ...overrides,
  };
}

export function createMockCompositeScoreResult(overrides = {}) {
  return {
    value: 0.72,
    confidence: 0.85,
    tier: 'PROMISING',
    breakdown: {
      demand: {
        value: 0.8,
        confidence: 0.9,
        tier: 'HIGH',
        components: {
          volume: 0.85,
          velocity: 0.75,
          spread: 0.8,
          consistency: 0.78,
        },
      },
      feasibility: {
        value: 0.7,
        confidence: 0.88,
        tier: 'MODERATE',
        template_match: 0.75,
        complexity: 0.65,
        time_estimate: 48,
      },
      uniqueness: {
        value: 0.65,
        confidence: 0.82,
        level: 'UNIQUE',
        similar_count: 3,
      },
    },
    recommendation: {
      action: 'PROCEED',
      confidence: 0.75,
      rationale: 'Good opportunity',
    },
    ...overrides,
  };
}
