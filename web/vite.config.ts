import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Relative base works both locally and on GitHub Pages (<user>.github.io/<repo>/)
export default defineConfig({
  plugins: [react()],
  base: './',
})
