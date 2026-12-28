import { defineConfig } from '@playwright/test'

const base = process.env.VITE_BASE_PATH || '/'
const origin = 'http://127.0.0.1:18152'
const api = 'http://127.0.0.1:18151'
export default defineConfig({
  testDir: './tests',
  workers: 1,
  use: {
    baseURL: origin + base,
    channel: process.env.BROWSER_CHANNEL || 'chrome',
    viewport: { width: 1200, height: 960 },
  },
  webServer: [
    {
      command: (process.platform === 'win32' ? '.venv\\Scripts\\python.exe' : '.venv/bin/python')
        + ' -m uvicorn backend.api:app --no-access-log --no-proxy-headers --port 18151',
      cwd: '..', port: 18151,
    },
    {
      command: 'npm run preview -- --host 127.0.0.1 --port 18152 --strictPort',
      env: { SOLVER_ORIGIN: api }, url: origin + base,
    },
  ],
})
