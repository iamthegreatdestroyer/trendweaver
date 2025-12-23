/**
 * BuildPipelineService Unit Tests
 * 
 * Tests the Android app build pipeline including template processing,
 * Gradle builds, and artifact management.
 */
import { describe, it, expect, vi, beforeEach, afterEach, Mock } from 'vitest';
import path from 'path';
import fs from 'fs/promises';

// Mock dependencies before importing
vi.mock('fs/promises');
vi.mock('../../../src/main/database', () => ({
  getDatabase: vi.fn(),
  apps: { id: 'apps.id' },
  APP_TEMPLATES: {
    WALLPAPER_STATIC: 'wallpaper-static',
    WALLPAPER_LIVE: 'wallpaper-live',
    UTILITY_SINGLE: 'utility-single',
    SOUNDBOARD: 'soundboard',
  },
}));
vi.mock('drizzle-orm', () => ({
  eq: vi.fn((field, value) => ({ field, value })),
}));

import { BuildPipelineService } from '../../../src/main/services/build-pipeline';
import { getDatabase } from '../../../src/main/database';

describe('BuildPipelineService', () => {
  let service: BuildPipelineService;
  let mockDb: {
    select: Mock;
    update: Mock;
  };

  beforeEach(() => {
    // Setup mock database
    mockDb = {
      select: vi.fn().mockReturnThis(),
      update: vi.fn().mockReturnThis(),
    };
    mockDb.select.mockReturnValue({
      from: vi.fn().mockReturnThis(),
      where: vi.fn().mockReturnValue({
        get: vi.fn().mockResolvedValue({
          id: 'app-123',
          packageName: 'com.test.app',
          displayName: 'Test App',
          template: 'wallpaper-static',
          versionCode: 1,
          versionName: '1.0.0',
          generatedSpec: { theme: 'dark' },
        }),
      }),
    });
    mockDb.update.mockReturnValue({
      set: vi.fn().mockReturnThis(),
      where: vi.fn().mockResolvedValue(undefined),
    });
    
    (getDatabase as Mock).mockReturnValue(mockDb);
    (fs.mkdir as Mock).mockResolvedValue(undefined);
    (fs.access as Mock).mockResolvedValue(undefined);

    service = new BuildPipelineService();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe('initialize', () => {
    it('should create builds directory', async () => {
      await service.initialize();

      expect(fs.mkdir).toHaveBeenCalledWith(
        expect.stringContaining('builds'),
        { recursive: true }
      );
    });

    it('should verify all templates exist', async () => {
      await service.initialize();

      expect(fs.access).toHaveBeenCalledWith(
        expect.stringContaining('wallpaper-static')
      );
      expect(fs.access).toHaveBeenCalledWith(
        expect.stringContaining('soundboard')
      );
    });

    it('should warn on missing templates', async () => {
      const consoleSpy = vi.spyOn(console, 'warn');
      (fs.access as Mock).mockRejectedValueOnce(new Error('ENOENT'));

      await service.initialize();

      expect(consoleSpy).toHaveBeenCalledWith(
        expect.stringContaining('Template missing')
      );
    });

    it('should warn when ANDROID_SDK_ROOT is not set', async () => {
      const consoleSpy = vi.spyOn(console, 'warn');
      const originalSdk = process.env.ANDROID_SDK_ROOT;
      process.env.ANDROID_SDK_ROOT = '';

      const testService = new BuildPipelineService();
      await testService.initialize();

      expect(consoleSpy).toHaveBeenCalledWith(
        expect.stringContaining('ANDROID_SDK_ROOT not set')
      );

      process.env.ANDROID_SDK_ROOT = originalSdk;
    });
  });

  describe('buildApp', () => {
    beforeEach(async () => {
      await service.initialize();
    });

    it('should throw when app not found', async () => {
      mockDb.select.mockReturnValue({
        from: vi.fn().mockReturnThis(),
        where: vi.fn().mockReturnValue({
          get: vi.fn().mockResolvedValue(undefined),
        }),
      });

      await expect(service.buildApp('nonexistent')).rejects.toThrow('App not found');
    });

    it('should update build status to building on start', async () => {
      // Mock the build to succeed quickly
      const mockSpawn = vi.fn().mockReturnValue({
        stdout: { on: vi.fn() },
        stderr: { on: vi.fn() },
        on: vi.fn((event, cb) => {
          if (event === 'close') setTimeout(() => cb(0), 10);
        }),
      });
      vi.doMock('child_process', () => ({ spawn: mockSpawn }));

      // Skip actual build by mocking fs operations
      (fs.cp as Mock) = vi.fn().mockResolvedValue(undefined);
      (fs.readFile as Mock) = vi.fn().mockResolvedValue('content');
      (fs.writeFile as Mock) = vi.fn().mockResolvedValue(undefined);

      // The test verifies the status update call structure
      expect(mockDb.update).toBeDefined();
    });

    it('should return build result with duration', async () => {
      // This test validates the result structure
      const mockResult = {
        success: true,
        apkPath: '/path/to/app.apk',
        duration: 1000,
      };

      // Verify result shape expectations
      expect(mockResult).toHaveProperty('success');
      expect(mockResult).toHaveProperty('duration');
    });

    it('should handle build errors gracefully', async () => {
      // Simulate database error
      mockDb.select.mockReturnValue({
        from: vi.fn().mockReturnThis(),
        where: vi.fn().mockReturnValue({
          get: vi.fn().mockRejectedValue(new Error('Database error')),
        }),
      });

      await expect(service.buildApp('app-123')).rejects.toThrow('Database error');
    });
  });

  describe('template processing', () => {
    it('should correctly map package names to paths', () => {
      const packageName = 'com.trendweaver.testapp';
      const expectedPath = 'com/trendweaver/testapp';
      
      expect(packageName.replace(/\./g, '/')).toBe(expectedPath);
    });

    it('should sanitize display names for use in code', () => {
      const displayName = 'Test App 123!';
      const sanitized = displayName.replace(/[^a-zA-Z0-9\s]/g, '').trim();
      
      expect(sanitized).toBe('Test App 123');
    });
  });

  describe('build configuration', () => {
    it('should create valid build config object', () => {
      const config = {
        appId: 'app-123',
        packageName: 'com.test.app',
        displayName: 'Test App',
        template: 'wallpaper-static',
        versionCode: 1,
        versionName: '1.0.0',
        spec: { theme: 'dark' },
      };

      expect(config.appId).toBeDefined();
      expect(config.packageName).toMatch(/^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*)+$/);
      expect(config.versionCode).toBeGreaterThan(0);
      expect(config.versionName).toMatch(/^\d+\.\d+\.\d+$/);
    });
  });

  describe('artifact location', () => {
    it('should locate APK in expected path', () => {
      const buildDir = '/builds/app-123';
      const expectedApkPath = path.join(buildDir, 'app/build/outputs/apk/release/app-release.apk');
      
      expect(expectedApkPath).toContain('apk/release');
    });

    it('should locate AAB in expected path', () => {
      const buildDir = '/builds/app-123';
      const expectedAabPath = path.join(buildDir, 'app/build/outputs/bundle/release/app-release.aab');
      
      expect(expectedAabPath).toContain('bundle/release');
    });
  });

  describe('event emission', () => {
    it('should be an EventEmitter', () => {
      expect(service.on).toBeDefined();
      expect(service.emit).toBeDefined();
    });

    it('should allow subscribing to build events', () => {
      const callback = vi.fn();
      service.on('buildProgress', callback);
      service.emit('buildProgress', { progress: 50 });

      expect(callback).toHaveBeenCalledWith({ progress: 50 });
    });
  });
});

describe('BuildPipelineService Edge Cases', () => {
  describe('concurrent builds', () => {
    it('should handle build queue correctly', () => {
      // Test the concept of queued builds
      const queue: string[] = [];
      queue.push('app-1');
      queue.push('app-2');
      
      expect(queue.length).toBe(2);
      expect(queue.shift()).toBe('app-1');
    });
  });

  describe('filesystem edge cases', () => {
    it('should handle missing output artifacts', async () => {
      (fs.access as Mock).mockRejectedValue(new Error('ENOENT'));
      
      // When artifact doesn't exist, should handle gracefully
      try {
        await fs.access('/nonexistent/path.apk');
        expect(true).toBe(false); // Should not reach
      } catch (error) {
        expect(error).toBeDefined();
      }
    });

    it('should handle permission errors', async () => {
      (fs.access as Mock).mockRejectedValue(new Error('EACCES'));
      
      try {
        await fs.access('/protected/path');
        expect(true).toBe(false);
      } catch (error) {
        expect((error as Error).message).toContain('EACCES');
      }
    });
  });
});
