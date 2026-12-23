import { defineConfig } from 'astro/config';

// Adresler, diller ve sitemap: src/lib/site.ts
export default defineConfig({
  site: 'https://www.virtualtarotapp.com',
  build: { inlineStylesheets: 'never' },
});
