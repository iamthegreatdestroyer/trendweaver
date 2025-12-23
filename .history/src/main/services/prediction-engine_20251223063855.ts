/**
 * TrendWeaver Prediction Engine Service
 * Bridge between Electron main process and Python prediction engine
 * 
 * @architecture Subprocess management for Python engine
 * @communication JSON-RPC over stdin/stdout
 */

import { spawn, ChildProcess } from 'child_process';
import path from 'path';
import { v4 as uuidv4 } from 'uuid';
import { EventEmitter } from 'events';

interface PendingRequest {
  resolve: (value: unknown) => void;
  reject: (error: Error) => void;
  timeout: NodeJS.Timeout;
}

interface RPCMessage {
  jsonrpc: '2.0';
  id?: string;
  method?: string;
  params?: unknown;
  result?: unknown;
  error?: { code: number; message: string; data?: unknown };
}

/**
 * Service class for managing the Python prediction engine subprocess
 */
export class PredictionEngineService extends EventEmitter {
  private process: ChildProcess | null = null;
  private pendingRequests: Map<string, PendingRequest> = new Map();
  private isReady = false;
  private buffer = '';
  private readonly REQUEST_TIMEOUT = 30000; // 30 seconds

  /**
   * Initializes the prediction engine subprocess
   */
  async initialize(): Promise<void> {
    return new Promise((resolve, reject) => {
      const pythonPath = this.getPythonPath();
      const enginePath = path.join(__dirname, '../../prediction/main.py');

      console.log(`[PredictionEngine] Starting: ${pythonPath} ${enginePath}`);

      this.process = spawn(pythonPath, [enginePath], {
        cwd: path.join(__dirname, '../../prediction'),
        stdio: ['pipe', 'pipe', 'pipe'],
        env: {
          ...process.env,
          PYTHONUNBUFFERED: '1',
        },
      });

      // Handle stdout (JSON-RPC responses)
      this.process.stdout?.on('data', (data: Buffer) => {
        this.handleStdout(data);
      });

      // Handle stderr (logs and errors)
      this.process.stderr?.on('data', (data: Buffer) => {
        const message = data.toString().trim();
        if (message) {
          console.log(`[PredictionEngine] ${message}`);
        }
      });

      // Handle process exit
      this.process.on('exit', (code, signal) => {
        console.log(`[PredictionEngine] Exited with code ${code}, signal ${signal}`);
        this.isReady = false;
        this.rejectAllPending(new Error('Prediction engine process exited'));
      });

      // Handle process errors
      this.process.on('error', (error) => {
        console.error('[PredictionEngine] Process error:', error);
        reject(error);
      });

      // Wait for ready signal
      const readyTimeout = setTimeout(() => {
        reject(new Error('Prediction engine startup timeout'));
      }, 10000);

      this.once('ready', () => {
        clearTimeout(readyTimeout);
        this.isReady = true;
        console.log('[PredictionEngine] Ready');
        resolve();
      });
    });
  }

  /**
   * Gets the Python executable path
   */
  private getPythonPath(): string {
    const isDev = process.env.NODE_ENV === 'development';
    
    if (process.platform === 'win32') {
      return isDev 
        ? path.join(process.cwd(), 'venv', 'Scripts', 'python.exe')
        : path.join(process.resourcesPath!, 'python', 'python.exe');
    }
    
    return isDev
      ? path.join(process.cwd(), 'venv', 'bin', 'python')
      : path.join(process.resourcesPath!, 'python', 'bin', 'python');
  }

  /**
   * Handles stdout data from the Python process
   */
  private handleStdout(data: Buffer): void {
    this.buffer += data.toString();
    
    // Process complete JSON messages (newline-delimited)
    const lines = this.buffer.split('\n');
    this.buffer = lines.pop() || '';

    for (const line of lines) {
      if (!line.trim()) continue;

      try {
        const message: RPCMessage = JSON.parse(line);
        this.handleRPCMessage(message);
      } catch (error) {
        console.error('[PredictionEngine] Failed to parse message:', line);
      }
    }
  }

  /**
   * Handles a parsed JSON-RPC message
   */
  private handleRPCMessage(message: RPCMessage): void {
    // Handle notifications (no id)
    if (!message.id) {
      if (message.method === 'ready') {
        this.emit('ready');
      } else if (message.method === 'log') {
        console.log(`[PredictionEngine] ${message.params}`);
      }
      return;
    }

    // Handle responses
    const pending = this.pendingRequests.get(message.id);
    if (!pending) {
      console.warn(`[PredictionEngine] Received response for unknown request: ${message.id}`);
      return;
    }

    clearTimeout(pending.timeout);
    this.pendingRequests.delete(message.id);

    if (message.error) {
      pending.reject(new Error(message.error.message));
    } else {
      pending.resolve(message.result);
    }
  }

  /**
   * Sends a JSON-RPC request to the Python engine
   */
  private async call<T>(method: string, params?: unknown): Promise<T> {
    if (!this.isReady || !this.process?.stdin) {
      throw new Error('Prediction engine not ready');
    }

    const id = uuidv4();
    const message: RPCMessage = {
      jsonrpc: '2.0',
      id,
      method,
      params,
    };

    return new Promise((resolve, reject) => {
      const timeout = setTimeout(() => {
        this.pendingRequests.delete(id);
        reject(new Error(`Request timeout: ${method}`));
      }, this.REQUEST_TIMEOUT);

      this.pendingRequests.set(id, {
        resolve: resolve as (value: unknown) => void,
        reject,
        timeout,
      });

      this.process!.stdin!.write(JSON.stringify(message) + '\n');
    });
  }

  /**
   * Rejects all pending requests
   */
  private rejectAllPending(error: Error): void {
    for (const [id, pending] of this.pendingRequests) {
      clearTimeout(pending.timeout);
      pending.reject(error);
    }
    this.pendingRequests.clear();
  }

  // ============ Public API ============

  /**
   * Fetches latest trends from all configured sources
   */
  async fetchLatestTrends(): Promise<unknown> {
    return this.call('fetch_trends');
  }

  /**
   * Analyzes a specific trend
   */
  async analyzeTrend(trendId: string): Promise<unknown> {
    return this.call('analyze_trend', { trend_id: trendId });
  }

  /**
   * Detects intersections among active trends
   */
  async detectIntersections(): Promise<unknown> {
    return this.call('detect_intersections');
  }

  /**
   * Scores an intersection for app viability
   */
  async scoreIntersection(intersectionId: string): Promise<unknown> {
    return this.call('score_intersection', { intersection_id: intersectionId });
  }

  /**
   * Generates an app specification using Claude AI
   */
  async generateAppSpec(intersectionId: string): Promise<unknown> {
    return this.call('generate_app_spec', { intersection_id: intersectionId });
  }

  /**
   * Updates Bloom filter signatures for categories
   */
  async updateBloomFilters(): Promise<unknown> {
    return this.call('update_bloom_filters');
  }

  /**
   * Gets current engine status and statistics
   */
  async getStatus(): Promise<unknown> {
    return this.call('get_status');
  }

  /**
   * Gracefully shuts down the prediction engine
   */
  async shutdown(): Promise<void> {
    if (!this.process) return;

    try {
      await this.call('shutdown');
    } catch {
      // Ignore errors during shutdown
    }

    this.process.kill('SIGTERM');
    this.process = null;
    this.isReady = false;
    this.rejectAllPending(new Error('Engine shutdown'));
  }
}
