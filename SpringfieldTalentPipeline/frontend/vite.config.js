import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

/**
 * The proxy is the whole reason this config exists.
 *
 * The browser talks only to the Vite dev server, which forwards /api to Spring Boot on 8081. That
 * makes every request same-origin from the browser's point of view, so there is no CORS
 * preflight to satisfy and no need to add @CrossOrigin or a CorsConfigurationSource to the
 * backend just to support local development.
 */
export default defineConfig({
  plugins: [react()],
  server: {
    // Left to default, Vite binds only the IPv6 loopback and http://127.0.0.1:5173 is refused.
    host: '127.0.0.1',
    proxy: {
      '/api': {
        target: process.env.VITE_API_TARGET || 'http://localhost:8081',
      },
    },
  },
});
