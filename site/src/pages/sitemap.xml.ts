/** /sitemap.xml: every page, for search engines. */
import type { APIRoute } from 'astro';
import { loadIndex } from '../lib/data';

export const GET: APIRoute = ({ site }) => {
  const pages = ['', 'correlations/', 'portfolio/', 'methodology/', ...loadIndex().strategies.map((s) => `strategies/${s.id}/`)];
  const urls = pages.map((p) => `<url><loc>${new URL(p, site)}</loc></url>`).join('\n');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml' } });
};
