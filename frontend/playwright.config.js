import { defineConfig } from '@playwright/test'

const samples = !!process.env.QLESS_SAMPLE_DIR
const base = process.env.VITE_BASE_PATH || '/'
const compose = process.env.QLESS_LOCAL_COMPOSE === '1'
const origin = compose ? 'http://127.0.0.1:18164' : 'http://127.0.0.1:18152'
const api = 'http://127.0.0.1:18151'
export default defineConfig({
  testDir: './tests',
  testMatch: samples ? 'originals.spec.js' : ['manual.spec.js', 'photos.spec.js', 'limits.spec.js'],
  workers: 1,
  use: {
    baseURL: origin + base,
    channel: process.env.BROWSER_CHANNEL || 'chrome',
    viewport: { width: 1200, height: 960 },
  },
  webServer: compose ? [] : [
    {
      command: (process.platform === 'win32' ? '.venv\\Scripts\\python.exe' : '.venv/bin/python')
        + ' -m uvicorn ' + (samples ? 'photo_preview:app --app-dir tests' : 'backend.api:app')
        + ' --no-access-log --no-proxy-headers --port 18151',
      cwd: '..', port: 18151, env: { OPENAI_API_KEY: '' },
    },
    {
      command: 'npm run preview -- --host 127.0.0.1 --port 18152 --strictPort',
      env: { SOLVER_ORIGIN: api }, url: origin + base,
    },
  ],
})
