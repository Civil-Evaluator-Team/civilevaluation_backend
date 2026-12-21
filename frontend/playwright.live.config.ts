import { defineConfig, devices } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  testMatch: 'live-backend.spec.ts',
  fullyParallel: false,
  workers: 1,
  reporter: 'list',
  use: {
    baseURL: 'http://127.0.0.1:5183',
    trace: 'retain-on-failure',
    ...devices['Desktop Chrome'],
  },
  webServer: [
    {
      command: 'cd .. && rm -f database/civil_evaluator_live_e2e.db database/civil_evaluator_live_e2e.db-shm database/civil_evaluator_live_e2e.db-wal && rm -rf database/civil_evaluator_live_e2e_storage && DATABASE_URL=sqlite:///database/civil_evaluator_live_e2e.db LOCAL_STORAGE_DIR=database/civil_evaluator_live_e2e_storage LOCAL_AUTH_SECRET=isolated-live-e2e-secret-do-not-use-outside-tests APP_ENV=test .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8003 --access-log',
      url: 'http://127.0.0.1:8003/health',
      reuseExistingServer: false,
      timeout: 30_000,
    },
    {
      command: 'npm run dev -- --host 127.0.0.1 --port 5183',
      url: 'http://127.0.0.1:5183',
      reuseExistingServer: false,
      timeout: 30_000,
      env: { CIVIL_EVALUATOR_API_TARGET: 'http://127.0.0.1:8003' },
    },
  ],
})