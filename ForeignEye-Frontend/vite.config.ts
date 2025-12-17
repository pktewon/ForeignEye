import { defineConfig } from 'vite'

// https://vitejs.dev/config/
export default defineConfig({
  server: {
    proxy: {
      // '/api'로 시작하는 요청이 오면, 타겟 서버(GCP)로 보냅니다.
      '/api': {
        //target: 'http://34.22.66.248', // GCP 서버 IP
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
    },
  },
})