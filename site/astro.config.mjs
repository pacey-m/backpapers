// Astro configuration for the Backpapers static site.
// Output is plain static HTML in dist/, one folder per page (/strategies/<id>/index.html).
// Data comes from ../results (or $RESULTS_DIR) at build time; see src/lib/data.ts.
import { defineConfig } from 'astro/config';

export default defineConfig({
  output: 'static',
  build: { format: 'directory' },
  trailingSlash: 'ignore',
  devToolbar: { enabled: false },
});
