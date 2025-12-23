/**
 * TrendWeaver Database Initialization
 * SQLite database connection and migration handling
 */

import Database from 'better-sqlite3';
import { drizzle, BetterSQLite3Database } from 'drizzle-orm/better-sqlite3';
import { migrate } from 'drizzle-orm/better-sqlite3/migrator';
import path from 'path';
import { app } from 'electron';
import * as schema from './schema';

let db: BetterSQLite3Database<typeof schema> | null = null;
let sqlite: Database.Database | null = null;

/**
 * Gets the database file path
 * In development: ./data/trendweaver.db
 * In production: userData/trendweaver.db
 */
function getDatabasePath(): string {
  const isDev = process.env.NODE_ENV === 'development';
  
  if (isDev) {
    return path.join(process.cwd(), 'data', 'trendweaver.db');
  }
  
  return path.join(app.getPath('userData'), 'trendweaver.db');
}

/**
 * Initializes the SQLite database connection
 */
export async function initializeDatabase(): Promise<BetterSQLite3Database<typeof schema>> {
  if (db) {
    return db;
  }

  const dbPath = getDatabasePath();
  console.log(`[Database] Connecting to: ${dbPath}`);

  // Create database connection
  sqlite = new Database(dbPath);
  
  // Enable WAL mode for better concurrent access
  sqlite.pragma('journal_mode = WAL');
  
  // Enable foreign keys
  sqlite.pragma('foreign_keys = ON');

  // Create Drizzle ORM instance
  db = drizzle(sqlite, { schema });

  // Run migrations
  const migrationsPath = path.join(__dirname, 'migrations');
  try {
    migrate(db, { migrationsFolder: migrationsPath });
    console.log('[Database] Migrations completed');
  } catch (error) {
    console.warn('[Database] No migrations to run or migrations folder not found');
  }

  return db;
}

/**
 * Gets the database instance
 * Throws if not initialized
 */
export function getDatabase(): BetterSQLite3Database<typeof schema> {
  if (!db) {
    throw new Error('Database not initialized. Call initializeDatabase() first.');
  }
  return db;
}

/**
 * Closes the database connection
 */
export async function closeDatabase(): Promise<void> {
  if (sqlite) {
    sqlite.close();
    sqlite = null;
    db = null;
    console.log('[Database] Connection closed');
  }
}

/**
 * Executes a raw SQL query (for advanced operations)
 */
export function executeRaw(sql: string, params?: unknown[]): unknown {
  if (!sqlite) {
    throw new Error('Database not initialized');
  }
  
  const stmt = sqlite.prepare(sql);
  
  if (sql.trim().toUpperCase().startsWith('SELECT')) {
    return params ? stmt.all(...params) : stmt.all();
  }
  
  return params ? stmt.run(...params) : stmt.run();
}

// Re-export schema for convenience
export * from './schema';
