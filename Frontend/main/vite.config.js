import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  server: {
    port: 5173,
    open: true,
    proxy: {
      '/api': {
        target: 'http://139.224.222.205',
        changeOrigin: true,
      },
      '/socket.io': {
        target: 'http://139.224.222.205',
        changeOrigin: true,
        ws: true,
        rewrite: (path) => path
      }
    }
  }
})