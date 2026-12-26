/**
 * Static endpoints /data/returns/<k>.json: the daily returns of the strategies listed in
 * shards[k] of /data/returns/index.json, as { series: { id: [...] } }. Written at build
 * time from results/returns.json (lib/data.ts: RETURNS_PER_SHARD strategies per file).
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { loadReturns, returnShards } from '../../../lib/data';

export const getStaticPaths: GetStaticPaths = () =>
  returnShards().map((_, k) => ({ params: { shard: String(k) } }));

export const GET: APIRoute = ({ params }) => {
  const all = loadReturns().series;
  const ids = returnShards()[Number(params.shard)] ?? [];
  const series = Object.fromEntries(ids.map((id) => [id, all[id]]));
  return new Response(JSON.stringify({ series }), { headers: { 'Content-Type': 'application/json' } });
};
