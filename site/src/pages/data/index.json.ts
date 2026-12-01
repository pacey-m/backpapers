/**
 * Static endpoint /data/index.json: a copy of results/index.json for client-side pages.
 */
import type { APIRoute } from 'astro';
import { loadIndex } from '../../lib/data';

export const GET: APIRoute = () =>
  new Response(JSON.stringify(loadIndex()), { headers: { 'Content-Type': 'application/json' } });
