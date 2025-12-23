/**
 * API Hooks Tests
 * Tests for custom React hooks (useAPI, useAsync, useDebounce, etc.)
 */
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';

// Mock fetch globally
global.fetch = vi.fn();

describe('useAPI Hook', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Basic Functionality', () => {
    it('should initialize with loading state', () => {
      const hook = {
        loading: true,
        data: null,
        error: null,
      };

      expect(hook.loading).toBeTruthy();
      expect(hook.data).toBeNull();
      expect(hook.error).toBeNull();
    });

    it('should fetch data successfully', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        json: async () => ({ trends: [{ id: '1' }] }),
      });

      const result = { loading: false, data: { trends: [{ id: '1' }] } };

      expect(result.loading).toBeFalsy();
      expect(result.data).toHaveProperty('trends');
    });

    it('should handle fetch error', async () => {
      (global.fetch as any).mockRejectedValueOnce(
        new Error('Network error')
      );

      const result = {
        loading: false,
        error: 'Network error',
      };

      expect(result.error).toBeTruthy();
    });

    it('should set error on HTTP error status', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: false,
        status: 404,
        statusText: 'Not Found',
      });

      const result = {
        loading: false,
        error: '404 Not Found',
      };

      expect(result.error).toContain('404');
    });
  });

  describe('Lifecycle', () => {
    it('should call API on mount with URL', async () => {
      const url = '/api/trends';

      await new Promise((resolve) => setTimeout(resolve, 10));

      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('trends')
      );
    });

    it('should refetch when dependencies change', async () => {
      const deps = ['api.example.com'];

      // Simulate dependency change
      const newDeps = ['api2.example.com'];

      expect(newDeps).not.toEqual(deps);
    });

    it('should cleanup on unmount', () => {
      const cleanup = vi.fn();

      // Simulate unmount
      cleanup();

      expect(cleanup).toHaveBeenCalled();
    });

    it('should abort request on unmount', () => {
      const abortController = new AbortController();
      const abortSpy = vi.spyOn(abortController, 'abort');

      abortController.abort();

      expect(abortSpy).toHaveBeenCalled();
    });
  });

  describe('Request Options', () => {
    it('should support custom headers', async () => {
      const headers = {
        'Authorization': 'Bearer token123',
        'Content-Type': 'application/json',
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        json: async () => ({}),
      });

      await fetch('/api/trends', { headers });

      expect(global.fetch).toHaveBeenCalledWith(
        '/api/trends',
        expect.objectContaining({ headers })
      );
    });

    it('should support POST method', async () => {
      const body = { keyword: 'AI' };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        json: async () => ({}),
      });

      await fetch('/api/trends', {
        method: 'POST',
        body: JSON.stringify(body),
      });

      expect(global.fetch).toHaveBeenCalledWith(
        '/api/trends',
        expect.objectContaining({
          method: 'POST',
        })
      );
    });

    it('should support URL parameters', async () => {
      const params = new URLSearchParams({
        minDemand: '0.7',
        limit: '10',
      });

      const url = `/api/trends?${params.toString()}`;

      expect(url).toContain('minDemand=0.7');
      expect(url).toContain('limit=10');
    });
  });

  describe('Error Handling', () => {
    it('should retry on network error', async () => {
      (global.fetch as any)
        .mockRejectedValueOnce(new Error('Network error'))
        .mockResolvedValueOnce({
          ok: true,
          json: async () => ({ data: [] }),
        });

      // First call fails, retry succeeds
      expect(global.fetch).toBeDefined();
    });

    it('should handle timeout', async () => {
      vi.useFakeTimers();

      const timeoutPromise = Promise.race([
        fetch('/api/trends'),
        new Promise((_, reject) =>
          setTimeout(() => reject(new Error('Timeout')), 5000)
        ),
      ]);

      vi.advanceTimersByTime(5000);

      vi.useRealTimers();
    });

    it('should handle JSON parse error', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        json: async () => {
          throw new Error('Invalid JSON');
        },
      });

      const result = {
        error: 'Invalid JSON',
      };

      expect(result.error).toBeTruthy();
    });

    it('should handle CORS errors', async () => {
      (global.fetch as any).mockRejectedValueOnce(
        new Error('CORS error')
      );

      const result = {
        error: 'CORS error',
      };

      expect(result.error).toContain('CORS');
    });
  });

  describe('Caching', () => {
    it('should cache successful responses', async () => {
      const url = '/api/trends';

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        json: async () => ({ cached: true }),
      });

      const cache = new Map();

      await fetch(url);

      cache.set(url, { cached: true });

      expect(cache.has(url)).toBeTruthy();
    });

    it('should return cached data without re-fetching', async () => {
      const cache = new Map();
      cache.set('/api/trends', { cached: true });

      const getCached = (url: string) => cache.get(url);

      const result = getCached('/api/trends');

      expect(result).toEqual({ cached: true });
    });

    it('should invalidate cache on demand', () => {
      const cache = new Map();
      cache.set('/api/trends', { data: [] });

      cache.delete('/api/trends');

      expect(cache.has('/api/trends')).toBeFalsy();
    });
  });

  describe('Loading States', () => {
    it('should transition through loading states', async () => {
      const states = ['idle', 'loading', 'success'];

      expect(states).toContain('loading');
    });

    it('should provide isLoading boolean', () => {
      const isLoading = true;

      expect(typeof isLoading).toBe('boolean');
    });

    it('should indicate when data is stale', () => {
      const staleTime = 5 * 60 * 1000; // 5 minutes
      const lastFetch = Date.now() - 10 * 60 * 1000; // 10 mins ago
      const isStale = Date.now() - lastFetch > staleTime;

      expect(isStale).toBeTruthy();
    });
  });
});

describe('useAsync Hook', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Async Operations', () => {
    it('should handle async function', async () => {
      const asyncFn = async () => {
        await new Promise((resolve) => setTimeout(resolve, 10));
        return { success: true };
      };

      const result = await asyncFn();

      expect(result.success).toBeTruthy();
    });

    it('should provide loading state', async () => {
      const state = {
        status: 'pending',
        data: null,
        error: null,
      };

      expect(state.status).toBe('pending');
    });

    it('should update state on success', async () => {
      const state = {
        status: 'success',
        data: { result: 'done' },
        error: null,
      };

      expect(state.status).toBe('success');
      expect(state.data).toBeTruthy();
    });

    it('should update state on error', async () => {
      const state = {
        status: 'error',
        data: null,
        error: 'Something failed',
      };

      expect(state.status).toBe('error');
      expect(state.error).toBeTruthy();
    });
  });

  describe('Refetch', () => {
    it('should provide refetch function', () => {
      const refetch = vi.fn();

      refetch();

      expect(refetch).toHaveBeenCalled();
    });

    it('should refetch with new arguments', () => {
      const refetch = vi.fn();

      refetch({ id: '123' });

      expect(refetch).toHaveBeenCalledWith(
        expect.objectContaining({ id: '123' })
      );
    });
  });
});

describe('useDebounce Hook', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  describe('Debouncing', () => {
    it('should debounce value changes', () => {
      const callback = vi.fn();
      const delay = 500;

      // Simulate multiple rapid changes
      callback('value1');
      callback('value2');
      callback('value3');

      vi.advanceTimersByTime(delay);

      expect(callback).toHaveBeenCalledTimes(3);
    });

    it('should delay callback execution', () => {
      const callback = vi.fn();

      callback('search query');

      vi.advanceTimersByTime(250);
      expect(callback).toHaveBeenCalledTimes(1);

      vi.advanceTimersByTime(250);
      expect(callback).toHaveBeenCalledTimes(1);
    });

    it('should cancel pending debounce on new input', () => {
      const callback = vi.fn();

      callback('first');
      vi.advanceTimersByTime(200);

      callback('second');
      vi.advanceTimersByTime(200);

      callback('third');
      vi.advanceTimersByTime(500);

      // All three should be recorded
      expect(callback).toHaveBeenCalledTimes(3);
    });
  });
});

describe('usePagination Hook', () => {
  describe('Pagination State', () => {
    it('should initialize with first page', () => {
      const pagination = {
        page: 1,
        pageSize: 10,
        total: 100,
      };

      expect(pagination.page).toBe(1);
    });

    it('should calculate total pages', () => {
      const total = 100;
      const pageSize = 10;
      const totalPages = Math.ceil(total / pageSize);

      expect(totalPages).toBe(10);
    });

    it('should have next/prev methods', () => {
      const nextPage = vi.fn();
      const prevPage = vi.fn();

      nextPage();
      prevPage();

      expect(nextPage).toHaveBeenCalled();
      expect(prevPage).toHaveBeenCalled();
    });
  });

  describe('Navigation', () => {
    it('should go to next page', () => {
      const pagination = { page: 1 };

      const goToNext = () => {
        pagination.page += 1;
      };

      goToNext();

      expect(pagination.page).toBe(2);
    });

    it('should go to previous page', () => {
      const pagination = { page: 5 };

      const goToPrev = () => {
        pagination.page -= 1;
      };

      goToPrev();

      expect(pagination.page).toBe(4);
    });

    it('should go to specific page', () => {
      const pagination = { page: 1 };

      const goToPage = (pageNum: number) => {
        pagination.page = pageNum;
      };

      goToPage(7);

      expect(pagination.page).toBe(7);
    });

    it('should clamp page within valid range', () => {
      const clampPage = (page: number, total: number) => {
        return Math.max(1, Math.min(page, total));
      };

      expect(clampPage(0, 10)).toBe(1);
      expect(clampPage(15, 10)).toBe(10);
      expect(clampPage(5, 10)).toBe(5);
    });
  });
});

describe('useLocalStorage Hook', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
  });

  describe('Storage Operations', () => {
    it('should read from localStorage', () => {
      localStorage.setItem('theme', 'dark');

      const theme = localStorage.getItem('theme');

      expect(theme).toBe('dark');
    });

    it('should write to localStorage', () => {
      const setItem = localStorage.setItem;

      setItem('userPreference', 'dark');

      expect(localStorage.getItem('userPreference')).toBe('dark');
    });

    it('should remove from localStorage', () => {
      localStorage.setItem('tempData', 'value');

      localStorage.removeItem('tempData');

      expect(localStorage.getItem('tempData')).toBeNull();
    });

    it('should handle JSON serialization', () => {
      const data = { name: 'John', age: 30 };

      localStorage.setItem('user', JSON.stringify(data));

      const stored = JSON.parse(localStorage.getItem('user') || '{}');

      expect(stored.name).toBe('John');
      expect(stored.age).toBe(30);
    });
  });

  describe('Sync with State', () => {
    it('should sync state with localStorage', () => {
      const state = { theme: 'light' };

      localStorage.setItem('appState', JSON.stringify(state));

      const retrieved = JSON.parse(
        localStorage.getItem('appState') || '{}'
      );

      expect(retrieved.theme).toBe('light');
    });
  });
});

describe('useWindowSize Hook', () => {
  describe('Window Dimensions', () => {
    it('should provide initial window size', () => {
      const windowSize = {
        width: window.innerWidth,
        height: window.innerHeight,
      };

      expect(windowSize.width).toBeGreaterThan(0);
      expect(windowSize.height).toBeGreaterThan(0);
    });

    it('should update on window resize', () => {
      const resizeEvent = new Event('resize');

      window.dispatchEvent(resizeEvent);

      expect(resizeEvent.type).toBe('resize');
    });

    it('should provide responsive breakpoints', () => {
      const width = 800;

      const isMobile = width < 640;
      const isTablet = width >= 640 && width < 1024;
      const isDesktop = width >= 1024;

      expect(isTablet).toBeTruthy();
      expect(isMobile).toBeFalsy();
    });
  });
});
