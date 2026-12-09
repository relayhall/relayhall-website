import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { siteVariant } from './src/config/siteVariant';

// Static output only: built as plain files for any static host or reverse proxy.
export default defineConfig({
  site: siteVariant.siteUrl,
  output: 'static',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
  compressHTML: true,
  integrations: [sitemap()],
});
