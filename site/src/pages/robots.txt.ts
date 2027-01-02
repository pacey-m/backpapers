/** /robots.txt: everything may be indexed, except the data files. */
import type { APIRoute } from 'astro';

export const GET: APIRoute = ({ site }) =>
  new Response(`User-agent: *\nAllow: /\nDisallow: /data/\n\nSitemap: ${new URL('sitemap.xml', site)}\n`);
