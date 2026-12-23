import { defineConfig, devices } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  testIgnore: 'live-backend.spec.ts',
  workers: 1,
  reporter: 'line',
  use: { baseURL: 'http://127.0.0.1:5217', trace: 'off' },
  projects: [
    { name: 'chromium-desktop', use: { ...devices['Desktop Chrome'], viewport: { width: 1365, height: 900 } } },
    { name: 'chromium-mobile', use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: 'npm run dev -- --host 127.0.0.1 --port 5217',
    url: 'http://127.0.0.1:5217',
    reuseExistingServer: false,
    timeout: 30_000,
  },
})