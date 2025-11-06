import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

export default defineConfig({
  plugins: [vue()],
  server: {
    hmr: {
      overlay: false, // overlay xabarini o'chiradi
    },
    port: 3000,
    host: true, // allow external access (0.0.0.0)
    allowedHosts: [
      'clergylike-rocky-collegiately.ngrok-free.dev', // add your ngrok host
    ],
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
})
