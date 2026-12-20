/**
 * Static endpoints /data/correlation/<k>.json for the correlations heatmap: rows
 * [k * CORR_ROWS_PER_PART, (k + 1) * CORR_ROWS_PER_PART) of results/correlation.json, each row as
 * integers (correlation x 100, rounded; null where there is no overlap). The matrix grows with the
 * square of the number of strategies, so it is served in parts: one 90 MB HTML table broke the
 * deploy (Cloudflare refuses files over 25 MiB).
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { loadCorrelation, corrPartCount, CORR_ROWS_PER_PART } from '../../../lib/data';

export const getStaticPaths: GetStaticPaths = () =>
  Array.from({ length: corrPartCount() }, (_, k) => ({ params: { part: String(k) } }));

export const GET: APIRoute = ({ params }) => {
  const k = Number(params.part);
  const matrix = loadCorrelation()?.matrix ?? [];
  const rows = matrix.slice(k * CORR_ROWS_PER_PART, (k + 1) * CORR_ROWS_PER_PART)
    .map((row) => row.map((v) => (v === null || !Number.isFinite(v) ? null : Math.round(v * 100))));
  return new Response(JSON.stringify(rows), { headers: { 'Content-Type': 'application/json' } });
};
