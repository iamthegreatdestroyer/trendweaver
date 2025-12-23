/**
 * PredictionEngineService Unit Tests
 * 
 * Tests the Electron-Python bridge for prediction engine communication.
 * Uses mocked child_process for subprocess simulation.
 */
import { describe, it, expect, vi, beforeEach, afterEach, Mock } from 'vitest';
import { EventEmitter } from 'events';
import { spawn, ChildProcess } from 'child_process';

// Import after mocking
import { PredictionEngineService } from '../../../src/main/services/prediction-engine';

describe('PredictionEngineService', () => {
  let service: PredictionEngineService;
  let mockProcess: {
    stdout: EventEmitter;
    stderr: EventEmitter;
    stdin: { write: Mock };
    on: Mock;
    kill: Mock;
  };

  beforeEach(() => {
    // Create mock process with event emitters
    mockProcess = {
      stdout: new EventEmitter(),
      stderr: new EventEmitter(),
      stdin: { write: vi.fn() },
      on: vi.fn(),
      kill: vi.fn(),
    };

    (spawn as Mock).mockReturnValue(mockProcess);
    service = new PredictionEngineService();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe('initialize', () => {
    it('should spawn Python process with correct arguments', async () => {
      const initPromise = service.initialize();
      
      // Simulate ready signal
      setTimeout(() => {
        mockProcess.stdout.emit('data', Buffer.from('{"jsonrpc":"2.0","method":"ready"}\n'));
      }, 10);

      await initPromise;

      expect(spawn).toHaveBeenCalledWith(
        expect.stringContaining('python'),
        expect.arrayContaining([expect.stringContaining('main.py')]),
        expect.objectContaining({
          stdio: ['pipe', 'pipe', 'pipe'],
        })
      );
    });

    it('should reject on startup timeout', async () => {
      vi.useFakeTimers();
      
      const initPromise = service.initialize();
      
      // Fast-forward past timeout
      vi.advanceTimersByTime(11000);

      await expect(initPromise).rejects.toThrow('Prediction engine startup timeout');
      
      vi.useRealTimers();
    });

    it('should reject on process error', async () => {
      const initPromise = service.initialize();

      // Simulate process error
      setTimeout(() => {
        mockProcess.on.mock.calls
          .find((call: any[]) => call[0] === 'error')?.[1]?.(new Error('Spawn failed'));
      }, 10);

      await expect(initPromise).rejects.toThrow('Spawn failed');
    });

    it('should handle stderr logging', async () => {
      const consoleSpy = vi.spyOn(console, 'log');
      const initPromise = service.initialize();

      setTimeout(() => {
        mockProcess.stderr.emit('data', Buffer.from('Test log message'));
        mockProcess.stdout.emit('data', Buffer.from('{"jsonrpc":"2.0","method":"ready"}\n'));
      }, 10);

      await initPromise;

      expect(consoleSpy).toHaveBeenCalledWith(
        expect.stringContaining('Test log message')
      );
    });
  });

  describe('RPC calls', () => {
    beforeEach(async () => {
      const initPromise = service.initialize();
      setTimeout(() => {
        mockProcess.stdout.emit('data', Buffer.from('{"jsonrpc":"2.0","method":"ready"}\n'));
      }, 10);
      await initPromise;
    });

    it('should send JSON-RPC request for fetchLatestTrends', async () => {
      const resultPromise = service.fetchLatestTrends();

      // Simulate response
      setTimeout(() => {
        const request = JSON.parse(mockProcess.stdin.write.mock.calls[0][0]);
        mockProcess.stdout.emit('data', Buffer.from(
          JSON.stringify({ jsonrpc: '2.0', id: request.id, result: { trends: [] } }) + '\n'
        ));
      }, 10);

      const result = await resultPromise;
      expect(result).toEqual({ trends: [] });
    });

    it('should handle RPC error response', async () => {
      const resultPromise = service.analyzeTrend('trend-123');

      setTimeout(() => {
        const request = JSON.parse(mockProcess.stdin.write.mock.calls[0][0]);
        mockProcess.stdout.emit('data', Buffer.from(
          JSON.stringify({
            jsonrpc: '2.0',
            id: request.id,
            error: { code: -32600, message: 'Invalid request' },
          }) + '\n'
        ));
      }, 10);

      await expect(resultPromise).rejects.toThrow('Invalid request');
    });

    it('should timeout on no response', async () => {
      vi.useFakeTimers();
      
      const resultPromise = service.detectIntersections();
      
      vi.advanceTimersByTime(31000);

      await expect(resultPromise).rejects.toThrow('Request timeout');
      
      vi.useRealTimers();
    });

    it('should call scoreIntersection with correct params', async () => {
      const resultPromise = service.scoreIntersection('intersection-456');

      setTimeout(() => {
        const request = JSON.parse(mockProcess.stdin.write.mock.calls[0][0]);
        expect(request.method).toBe('score_intersection');
        expect(request.params).toEqual({ intersection_id: 'intersection-456' });
        
        mockProcess.stdout.emit('data', Buffer.from(
          JSON.stringify({ jsonrpc: '2.0', id: request.id, result: { score: 0.85 } }) + '\n'
        ));
      }, 10);

      const result = await resultPromise;
      expect(result).toEqual({ score: 0.85 });
    });

    it('should call generateAppSpec with correct params', async () => {
      const resultPromise = service.generateAppSpec('intersection-789');

      setTimeout(() => {
        const request = JSON.parse(mockProcess.stdin.write.mock.calls[0][0]);
        expect(request.method).toBe('generate_app_spec');
        
        mockProcess.stdout.emit('data', Buffer.from(
          JSON.stringify({ jsonrpc: '2.0', id: request.id, result: { name: 'TestApp' } }) + '\n'
        ));
      }, 10);

      const result = await resultPromise;
      expect(result).toEqual({ name: 'TestApp' });
    });

    it('should handle buffered multi-line responses', async () => {
      const result1Promise = service.getStatus();

      setTimeout(() => {
        const request = JSON.parse(mockProcess.stdin.write.mock.calls[0][0]);
        // Send partial data, then complete
        mockProcess.stdout.emit('data', Buffer.from('{"jsonrpc":"2.0","id":"'));
        mockProcess.stdout.emit('data', Buffer.from(request.id + '","result":{"status":"ok"}}\n'));
      }, 10);

      const result = await result1Promise;
      expect(result).toEqual({ status: 'ok' });
    });
  });

  describe('shutdown', () => {
    beforeEach(async () => {
      const initPromise = service.initialize();
      setTimeout(() => {
        mockProcess.stdout.emit('data', Buffer.from('{"jsonrpc":"2.0","method":"ready"}\n'));
      }, 10);
      await initPromise;
    });

    it('should send shutdown RPC and kill process', async () => {
      setTimeout(() => {
        const request = JSON.parse(mockProcess.stdin.write.mock.calls[0][0]);
        mockProcess.stdout.emit('data', Buffer.from(
          JSON.stringify({ jsonrpc: '2.0', id: request.id, result: true }) + '\n'
        ));
      }, 10);

      await service.shutdown();

      expect(mockProcess.kill).toHaveBeenCalledWith('SIGTERM');
    });

    it('should reject pending requests on shutdown', async () => {
      const pendingPromise = service.fetchLatestTrends();

      setTimeout(() => {
        // Simulate process exit
        mockProcess.on.mock.calls
          .find((call: any[]) => call[0] === 'exit')?.[1]?.(0, null);
      }, 10);

      await expect(pendingPromise).rejects.toThrow('process exited');
    });
  });

  describe('edge cases', () => {
    it('should throw when calling RPC before initialization', async () => {
      const uninitializedService = new PredictionEngineService();
      
      await expect(uninitializedService.fetchLatestTrends())
        .rejects.toThrow('Prediction engine not ready');
    });

    it('should handle malformed JSON responses gracefully', async () => {
      const consoleSpy = vi.spyOn(console, 'error');
      const initPromise = service.initialize();
      
      setTimeout(() => {
        mockProcess.stdout.emit('data', Buffer.from('not valid json\n'));
        mockProcess.stdout.emit('data', Buffer.from('{"jsonrpc":"2.0","method":"ready"}\n'));
      }, 10);

      await initPromise;

      expect(consoleSpy).toHaveBeenCalledWith(
        expect.stringContaining('Failed to parse'),
        expect.anything()
      );
    });

    it('should ignore responses for unknown request IDs', async () => {
      const consoleSpy = vi.spyOn(console, 'warn');
      const initPromise = service.initialize();
      
      setTimeout(() => {
        mockProcess.stdout.emit('data', Buffer.from('{"jsonrpc":"2.0","method":"ready"}\n'));
      }, 10);

      await initPromise;

      mockProcess.stdout.emit('data', Buffer.from(
        '{"jsonrpc":"2.0","id":"unknown-id","result":{}}\n'
      ));

      expect(consoleSpy).toHaveBeenCalledWith(
        expect.stringContaining('unknown request')
      );
    });
  });
});
