import { defineConfig } from 'vite'

const base = process.env.VITE_BASE_PATH || '/'
const proxy = {
  [base + 'api/']: {
    target: process.env.SOLVER_ORIGIN || 'http://127.0.0.1:8000',
    rewrite: path => '/' + path.slice(base.length),
  },
}

export default defineConfig({ base, server: { proxy }, preview: { proxy } })
