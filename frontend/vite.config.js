import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const proxyTarget = (port) => ({
  target: `http://127.0.0.1:${port}`,
  changeOrigin: true,
  rewrite: (path) => path.replace(/^\/api-proxy\/[^/]+/, '')
})

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    host: '0.0.0.0',
    port: 6006,
    strictPort: true,
    open: false,
    allowedHosts: true,
    proxy: {
      '/api-proxy/login-service': proxyTarget(5000),
      '/api-proxy/paper-marking-service': proxyTarget(5001),
      '/api-proxy/paper-composition-service': proxyTarget(5002),
      '/api-proxy/achievement-analysis-service': proxyTarget(5003),
      '/api-proxy/code-correction-service': proxyTarget(5004),
      '/api-proxy/prompt-arena-service': proxyTarget(5005),
      '/api-proxy/study-assistant-service': proxyTarget(5017),
      '/api': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true
      },
      '/classroom': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true,
        ws: true
      },
      '/generation-preview': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true,
        ws: true
      },
      '/_next': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true,
        ws: true
      },
      '/avatars': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true
      },
      '/logos': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true
      },
      '/logo-horizontal.png': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true
      },
      '/apple-icon.png': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true
      },
      '/favicon.ico': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true
      },
      '/openmaic': {
        target: 'http://127.0.0.1:5006',
        changeOrigin: true,
        ws: true,
        rewrite: (path) => path.replace(/^\/openmaic/, '') || '/',
        configure: (proxy) => {
          proxy.on('proxyRes', (proxyRes) => {
            const location = proxyRes.headers.location
            if (typeof location === 'string') {
              proxyRes.headers.location = location.replace(
                /^https?:\/\/([^/]+):3000(\/.*)?$/i,
                (_, host, path = '/') => `https://${host}${path}`
              )
            }
          })
        }
      },
      '/vtuber': {
        target: 'http://127.0.0.1:12393',
        changeOrigin: true,
        ws: true,
        rewrite: (path) => path.replace(/^\/vtuber/, '') || '/'
      },
      '/client-ws': {
        target: 'ws://127.0.0.1:12393',
        changeOrigin: true,
        ws: true
      },
      '/live2d-models': {
        target: 'http://127.0.0.1:12393',
        changeOrigin: true
      },
      '/libs': {
        target: 'http://127.0.0.1:12393',
        changeOrigin: true
      },
      '/assets': {
        target: 'http://127.0.0.1:12393',
        changeOrigin: true,
        bypass: (req) => {
          if (req.headers.accept?.includes('text/html')) return req.url
        }
      },
      '/bg': {
        target: 'http://127.0.0.1:12393',
        changeOrigin: true
      }
    }
  },
  preview: {
    host: '0.0.0.0',
    port: 6006,
    strictPort: true,
    allowedHosts: true
  }
})
