/**
 * TrendWeaver - Generative App Factory with Predictive Intelligence
 * Main Electron Process Entry Point
 * 
 * @architecture Desktop Layer (Electron 28.x)
 * @description Orchestrates trend analysis, app generation, and build pipelines
 * @copyright 2025 TrendWeaver
 */

import { app, BrowserWindow, ipcMain } from 'electron';
import path from 'path';
import { initializeDatabase } from './database';
import { TRPCRouter } from './trpc';
import { PredictionEngineService } from './services/prediction-engine';
import { BuildPipelineService } from './services/build-pipeline';
import { DistributionService } from './services/distribution';

// Service instances
let predictionEngine: PredictionEngineService;
let buildPipeline: BuildPipelineService;
let distribution: DistributionService;
let mainWindow: BrowserWindow | null = null;

/**
 * Window configuration per spec:
 * - Default size: 1400x900
 * - Minimum size: 1024x768
 * - Frame: custom titlebar
 */
const WINDOW_CONFIG = {
  width: 1400,
  height: 900,
  minWidth: 1024,
  minHeight: 768,
  frame: false,
  webPreferences: {
    preload: path.join(__dirname, 'preload.js'),
    contextIsolation: true,
    nodeIntegration: false,
  },
} as const;

/**
 * Creates the main application window
 */
async function createWindow(): Promise<void> {
  mainWindow = new BrowserWindow(WINDOW_CONFIG);

  // Load the renderer
  if (process.env.NODE_ENV === 'development') {
    await mainWindow.loadURL('http://localhost:5173');
    mainWindow.webContents.openDevTools();
  } else {
    await mainWindow.loadFile(path.join(__dirname, '../renderer/index.html'));
  }

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

/**
 * Initializes all application services
 */
async function initializeServices(): Promise<void> {
  console.log('[TrendWeaver] Initializing services...');

  // Initialize SQLite database
  await initializeDatabase();
  console.log('[TrendWeaver] Database initialized');

  // Initialize prediction engine (Python subprocess)
  predictionEngine = new PredictionEngineService();
  await predictionEngine.initialize();
  console.log('[TrendWeaver] Prediction engine ready');

  // Initialize build pipeline
  buildPipeline = new BuildPipelineService();
  await buildPipeline.initialize();
  console.log('[TrendWeaver] Build pipeline ready');

  // Initialize distribution service
  distribution = new DistributionService();
  await distribution.initialize();
  console.log('[TrendWeaver] Distribution service ready');
}

/**
 * Registers IPC handlers for renderer communication
 */
function registerIPCHandlers(): void {
  // Trend operations
  ipcMain.handle('trends:fetch', async () => {
    return predictionEngine.fetchLatestTrends();
  });

  ipcMain.handle('trends:analyze', async (_, trendId: string) => {
    return predictionEngine.analyzeTrend(trendId);
  });

  // Intersection operations
  ipcMain.handle('intersections:detect', async () => {
    return predictionEngine.detectIntersections();
  });

  ipcMain.handle('intersections:score', async (_, intersectionId: string) => {
    return predictionEngine.scoreIntersection(intersectionId);
  });

  // App generation operations
  ipcMain.handle('apps:generate-spec', async (_, intersectionId: string) => {
    return predictionEngine.generateAppSpec(intersectionId);
  });

  ipcMain.handle('apps:build', async (_, appId: string) => {
    return buildPipeline.buildApp(appId);
  });

  // Distribution operations
  ipcMain.handle('distribution:publish', async (_, appId: string, channels: string[]) => {
    return distribution.publishToChannels(appId, channels);
  });

  // Window controls
  ipcMain.on('window:minimize', () => mainWindow?.minimize());
  ipcMain.on('window:maximize', () => {
    if (mainWindow?.isMaximized()) {
      mainWindow.unmaximize();
    } else {
      mainWindow?.maximize();
    }
  });
  ipcMain.on('window:close', () => mainWindow?.close());
}

// Application lifecycle
app.whenReady().then(async () => {
  try {
    await initializeServices();
    registerIPCHandlers();
    await createWindow();
    console.log('[TrendWeaver] Application ready');
  } catch (error) {
    console.error('[TrendWeaver] Failed to initialize:', error);
    app.quit();
  }
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', async () => {
  if (mainWindow === null) {
    await createWindow();
  }
});

// Graceful shutdown
app.on('before-quit', async () => {
  console.log('[TrendWeaver] Shutting down...');
  await predictionEngine?.shutdown();
  await buildPipeline?.shutdown();
  await distribution?.shutdown();
});

export { predictionEngine, buildPipeline, distribution };
