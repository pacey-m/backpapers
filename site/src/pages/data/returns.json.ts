/**
 * Static endpoint /data/returns.json: a copy of results/returns.json for client-side
 * pages (the portfolio builder). Written once at build time.
 */
import type { APIRoute } from 'astro';
import { loadReturns } from '../../lib/data';

export const GET: APIRoute = () =>
  new Response(JSON.stringify(loadReturns()), { headers: { 'Content-Type': 'application/json' } });
