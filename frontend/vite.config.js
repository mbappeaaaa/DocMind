import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    proxy: {
      // 须与 uvicorn 端口一致（本机 8000 在 Windows 保留端口段内，改用 8888）
      '/api': {
        target: 'http://127.0.0.1:8888',
        changeOrigin: true,
      },
      '/healthz': {
        target: 'http://127.0.0.1:8888',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
  },
})