import { resolve } from 'node:path';
import { defineConfig, devices } from '@playwright/test';

const baseURL = 'http://127.0.0.1:3001';

export default defineConfig({
  testDir: './e2e',
  outputDir: '../test-results',
  testMatch: '**/*.e2e.ts',
  use: {
    baseURL,
    trace: 'retain-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: {
    command: 'npm run prototype',
    // Launch the application from the repo root after moving this config into tests/.
    cwd: resolve(__dirname, '..'),
    url: `${baseURL}/prototype`,
    env: { VETSIM_FRONTEND_PORT: '3001', VETSIM_API_PORT: '8001', VETSIM_NEXT_DIST_DIR: '.next-e2e', VETSIM_LOAD_ENV: '0', VETSIM_VOICE_ENABLED: '1' },
    reuseExistingServer: false,
    timeout: 120_000,
  },
});
