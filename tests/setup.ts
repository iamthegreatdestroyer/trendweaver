/**
 * Vitest Global Setup
 * Sets up mocks and test utilities
 */
import { vi } from 'vitest';

// Mock Electron modules
vi.mock('electron', () => ({
  app: {
    getPath: vi.fn().mockReturnValue('/mock/user/data'),
    on: vi.fn(),
    quit: vi.fn(),
  },
  ipcMain: {
    on: vi.fn(),
    handle: vi.fn(),
  },
  ipcRenderer: {
    on: vi.fn(),
    invoke: vi.fn(),
    send: vi.fn(),
  },
  BrowserWindow: vi.fn().mockImplementation(() => ({
    loadURL: vi.fn(),
    on: vi.fn(),
    webContents: {
      on: vi.fn(),
      send: vi.fn(),
    },
  })),
}));

// Mock child_process spawn
vi.mock('child_process', () => ({
  spawn: vi.fn().mockReturnValue({
    stdout: {
      on: vi.fn(),
    },
    stderr: {
      on: vi.fn(),
    },
    stdin: {
      write: vi.fn(),
    },
    on: vi.fn(),
    kill: vi.fn(),
  }),
}));

// Mock uuid
vi.mock('uuid', () => ({
  v4: vi.fn().mockReturnValue('mock-uuid-1234'),
}));

// Set test environment
process.env.NODE_ENV = 'test';
process.env.ANDROID_SDK_ROOT = '/mock/android/sdk';

// Global test utilities
global.mockDate = (date: Date) => {
  vi.useFakeTimers();
  vi.setSystemTime(date);
};

global.restoreDate = () => {
  vi.useRealTimers();
};
