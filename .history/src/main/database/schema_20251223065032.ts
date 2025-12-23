/**
 * TrendWeaver Database Schema
 * Drizzle ORM schema definition for SQLite
 * 
 * @schema Core entities: trends, intersections, categories, apps, distributions
 * @storage Local SQLite via better-sqlite3
 */

import { sqliteTable, text, integer, real, blob } from 'drizzle-orm/sqlite-core';
import { sql } from 'drizzle-orm';

/**
 * Trend Sources Enum (mapped to integers for SQLite)
 * 0: Google Trends
 * 1: Reddit
 * 2: NewsAPI
 * 3: Mastodon
 */
export const TREND_SOURCES = {
  GOOGLE_TRENDS: 0,
  REDDIT: 1,
  NEWS_API: 2,
  MASTODON: 3,
} as const;

/**
 * App Template Types
 */
export const APP_TEMPLATES = {
  WALLPAPER_STATIC: 'wallpaper-static',
  WALLPAPER_LIVE: 'wallpaper-live',
  UTILITY_SINGLE: 'utility-single',
  WATCHFACE_WEAROS: 'watchface-wearos',
  SOUNDBOARD: 'soundboard',
} as const;

/**
 * Distribution Channels
 */
export const DISTRIBUTION_CHANNELS = {
  GOOGLE_PLAY: 'google-play',
  AMAZON: 'amazon',
  SAMSUNG: 'samsung',
  APTOIDE: 'aptoide',
  F_DROID: 'f-droid',
} as const;

/**
 * Categories Table
 * Stores app categories with their Bloom filter signatures
 * 
 * Per spec: ~100 categories, each with 500 keywords
 * Bloom filter: ~600KB total, 1% false positive rate
 */
export const categories = sqliteTable('categories', {
  id: text('id').primaryKey(), // UUID
  name: text('name').notNull(),
  description: text('description'),
  parentId: text('parent_id').references(() => categories.id),
  
  // Bloom filter signature (serialized bytes)
  bloomSignature: blob('bloom_signature', { mode: 'buffer' }),
  
  // Keywords associated with this category
  keywords: text('keywords', { mode: 'json' }).$type<string[]>(),
  
  // Metadata
  appCount: integer('app_count').default(0),
  avgRevenue: real('avg_revenue').default(0),
  
  // Timestamps
  createdAt: integer('created_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
});

/**
 * Trends Table
 * Stores captured trends from all sources
 * 
 * Per spec: Google Trends (50/day), Reddit (100/day), NewsAPI (200/day), Mastodon (∞)
 */
export const trends = sqliteTable('trends', {
  id: text('id').primaryKey(), // UUID
  
  // Source information
  source: integer('source').notNull(), // TREND_SOURCES enum
  externalId: text('external_id'), // ID from source platform
  
  // Trend content
  keyword: text('keyword').notNull(),
  title: text('title'),
  description: text('description'),
  
  // Metrics
  volume: integer('volume'), // Search volume / engagement
  velocity: real('velocity'), // Rate of change
  momentum: real('momentum'), // Acceleration
  
  // ML embeddings (384-dim all-MiniLM-L6-v2)
  embedding: blob('embedding', { mode: 'buffer' }),
  
  // Category matching (from Bloom filter)
  matchedCategories: text('matched_categories', { mode: 'json' }).$type<string[]>(),
  matchConfidence: real('match_confidence'),
  
  // Lifecycle
  firstSeen: integer('first_seen', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  lastSeen: integer('last_seen', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  peakVolume: integer('peak_volume'),
  peakDate: integer('peak_date', { mode: 'timestamp' }),
  
  // Status
  isActive: integer('is_active', { mode: 'boolean' }).default(true),
  isProcessed: integer('is_processed', { mode: 'boolean' }).default(false),
  
  // Timestamps
  createdAt: integer('created_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
});

/**
 * Intersections Table
 * Stores detected multi-trend intersections
 * 
 * Per spec: Intersection requires 2-5 trends with cosine_similarity >= 0.75
 */
export const intersections = sqliteTable('intersections', {
  id: text('id').primaryKey(), // UUID
  
  // Related trends (stored as JSON array of trend IDs)
  trendIds: text('trend_ids', { mode: 'json' }).$type<string[]>().notNull(),
  trendCount: integer('trend_count').notNull(),
  
  // Intersection analysis
  combinedKeywords: text('combined_keywords', { mode: 'json' }).$type<string[]>(),
  centroidEmbedding: blob('centroid_embedding', { mode: 'buffer' }), // 384-dim
  
  // Scoring (per spec weights)
  demandScore: real('demand_score').notNull(), // weight: 0.4
  feasibilityScore: real('feasibility_score').notNull(), // weight: 0.35
  uniquenessScore: real('uniqueness_score').notNull(), // weight: 0.25
  compositeScore: real('composite_score').notNull(), // weighted sum
  
  // Similarity metrics
  avgCosineSimilarity: real('avg_cosine_similarity'),
  minCosineSimilarity: real('min_cosine_similarity'),
  
  // Category matching
  matchedCategories: text('matched_categories', { mode: 'json' }).$type<string[]>(),
  suggestedTemplate: text('suggested_template'), // APP_TEMPLATES enum
  
  // Status
  status: text('status').default('detected'), // detected | analyzing | approved | rejected | building | completed
  
  // Timestamps
  detectedAt: integer('detected_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  analyzedAt: integer('analyzed_at', { mode: 'timestamp' }),
  approvedAt: integer('approved_at', { mode: 'timestamp' }),
});

/**
 * Apps Table
 * Stores generated app specifications and build status
 * 
 * Per spec: Package naming = com.trendweaver.{appname}
 */
export const apps = sqliteTable('apps', {
  id: text('id').primaryKey(), // UUID
  
  // Source intersection
  intersectionId: text('intersection_id').references(() => intersections.id).notNull(),
  
  // App identity
  name: text('name').notNull(),
  packageName: text('package_name').notNull().unique(), // com.trendweaver.{appname}
  displayName: text('display_name').notNull(),
  description: text('description'),
  
  // Template and category
  template: text('template').notNull(), // APP_TEMPLATES enum
  categoryId: text('category_id').references(() => categories.id),
  
  // AI-generated spec (Claude 3 Haiku output)
  generatedSpec: text('generated_spec', { mode: 'json' }),
  specGeneratedAt: integer('spec_generated_at', { mode: 'timestamp' }),
  
  // Assets
  iconPath: text('icon_path'),
  screenshotPaths: text('screenshot_paths', { mode: 'json' }).$type<string[]>(),
  featureGraphicPath: text('feature_graphic_path'),
  
  // Build information
  versionCode: integer('version_code').default(1),
  versionName: text('version_name').default('1.0.0'),
  buildStatus: text('build_status').default('pending'), // pending | building | success | failed
  buildPath: text('build_path'), // Path to APK/AAB
  buildStartedAt: integer('build_started_at', { mode: 'timestamp' }),
  buildCompletedAt: integer('build_completed_at', { mode: 'timestamp' }),
  buildError: text('build_error'),
  
  // Monetization
  isFree: integer('is_free', { mode: 'boolean' }).default(true),
  price: real('price'),
  hasAds: integer('has_ads', { mode: 'boolean' }).default(true),
  hasInAppPurchases: integer('has_iap', { mode: 'boolean' }).default(false),
  
  // Timestamps
  createdAt: integer('created_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
});

/**
 * Distributions Table
 * Tracks app publishing across distribution channels
 * 
 * Per spec: 5 channels (Google Play, Amazon, Samsung, Aptoide, F-Droid)
 */
export const distributions = sqliteTable('distributions', {
  id: text('id').primaryKey(), // UUID
  
  // Related app
  appId: text('app_id').references(() => apps.id).notNull(),
  
  // Channel information
  channel: text('channel').notNull(), // DISTRIBUTION_CHANNELS enum
  channelAppId: text('channel_app_id'), // ID assigned by the store
  
  // Publishing status
  status: text('status').default('pending'), // pending | submitted | review | approved | rejected | live | suspended
  submittedAt: integer('submitted_at', { mode: 'timestamp' }),
  approvedAt: integer('approved_at', { mode: 'timestamp' }),
  publishedAt: integer('published_at', { mode: 'timestamp' }),
  
  // Rejection handling
  rejectionReason: text('rejection_reason'),
  rejectionCount: integer('rejection_count').default(0),
  
  // Performance metrics
  downloads: integer('downloads').default(0),
  revenue: real('revenue').default(0),
  rating: real('rating'),
  ratingCount: integer('rating_count').default(0),
  
  // Last sync
  lastSyncAt: integer('last_sync_at', { mode: 'timestamp' }),
  
  // Timestamps
  createdAt: integer('created_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
});

/**
 * API Keys Table
 * Encrypted storage for third-party API credentials
 * 
 * Per spec: All API keys stored encrypted at rest
 */
export const apiKeys = sqliteTable('api_keys', {
  id: text('id').primaryKey(),
  service: text('service').notNull().unique(), // google_trends, reddit, newsapi, mastodon, claude, etc.
  encryptedKey: blob('encrypted_key', { mode: 'buffer' }).notNull(),
  iv: blob('iv', { mode: 'buffer' }).notNull(), // Initialization vector for AES
  createdAt: integer('created_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
});

/**
 * Pipeline Runs Table
 * Audit log for automation pipeline executions
 */
export const pipelineRuns = sqliteTable('pipeline_runs', {
  id: text('id').primaryKey(), // UUID
  
  // Pipeline information
  pipelineType: text('pipeline_type').notNull(), // trend_fetch | intersection_detect | app_generate | build | distribute
  
  // Execution details
  status: text('status').default('running'), // running | success | failed | cancelled
  startedAt: integer('started_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  completedAt: integer('completed_at', { mode: 'timestamp' }),
  
  // Results
  itemsProcessed: integer('items_processed').default(0),
  itemsSucceeded: integer('items_succeeded').default(0),
  itemsFailed: integer('items_failed').default(0),
  
  // Error tracking
  errors: text('errors', { mode: 'json' }).$type<Array<{ item: string; error: string }>>(),
  
  // Trigger information
  triggeredBy: text('triggered_by').default('system'), // system | user | schedule
  
  // Metadata
  metadata: text('metadata', { mode: 'json' }),
});

// Type exports for use throughout the application
export type Category = typeof categories.$inferSelect;
export type NewCategory = typeof categories.$inferInsert;

export type Trend = typeof trends.$inferSelect;
export type NewTrend = typeof trends.$inferInsert;

export type Intersection = typeof intersections.$inferSelect;
export type NewIntersection = typeof intersections.$inferInsert;

export type App = typeof apps.$inferSelect;
export type NewApp = typeof apps.$inferInsert;

export type Distribution = typeof distributions.$inferSelect;
export type NewDistribution = typeof distributions.$inferInsert;

export type ApiKey = typeof apiKeys.$inferSelect;
export type NewApiKey = typeof apiKeys.$inferInsert;

export type PipelineRun = typeof pipelineRuns.$inferSelect;
export type NewPipelineRun = typeof pipelineRuns.$inferInsert;
