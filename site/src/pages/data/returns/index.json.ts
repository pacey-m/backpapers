/**
 * Static endpoint /data/returns/index.json for the portfolio builder: the dates, the cash
 * rate and which file holds each strategy's returns ("shards": shards[k] lists the ids in
 * /data/returns/<k>.json). Written once at build time from results/returns.json.
 */
import type { APIRoute } from 'astro';
import { loadReturns, returnShards } from '../../../lib/data';

export const GET: APIRoute = () => {
  const { dates, rf } = loadReturns();
  return new Response(JSON.stringify({ dates, rf, shards: returnShards() }), {
    headers: { 'Content-Type': 'application/json' },
  });
};
