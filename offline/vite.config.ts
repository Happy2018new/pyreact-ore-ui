import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

const GATEWAY_TARGET = 'http://127.0.0.1:4173';

const PROXY_PATHS = [
  '/hbui',
  '/ui',
  '/pack',
  '/id',
  '/qr',
  '/profile-img',
  '/structure',
  '/minimap',
  '/geo-item',
  '/paperdoll',
  '/harness',
  '/harness-static',
  '/api',
] as const;

const proxy = Object.fromEntries(
  PROXY_PATHS.map((prefix) => [
    prefix,
    {
      target: GATEWAY_TARGET,
      changeOrigin: true,
    },
  ]),
);

export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy,
  },
  preview: {
    host: '127.0.0.1',
    port: 5173,
    proxy,
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
    sourcemap: true,
  },
});
