/**
 * Number formatting used everywhere (server-rendered pages and client scripts).
 *   pct(0.1234)      -> "12.3%"
 *   pct(-0.05, 0)    -> "−5%"      (U+2212 minus sign, not a hyphen)
 *   num(1.234)       -> "1.23"
 *   anything null/undefined/NaN -> "—" (em dash)
 */
export const DASH = '—';
export const MINUS = '−';

const isNum = (x: unknown): x is number => typeof x === 'number' && Number.isFinite(x);

function fixed(x: number, dp: number): string {
  const s = Math.abs(x).toLocaleString('en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp });
  // Avoid "−0.0": a value that rounds to zero is shown without a sign.
  const isZero = Number(Math.abs(x).toFixed(dp)) === 0;
  return (x < 0 && !isZero ? MINUS : '') + s;
}

/** Fraction as a percentage. */
export function pct(x: number | null | undefined, dp = 1): string {
  return isNum(x) ? fixed(x * 100, dp) + '%' : DASH;
}

/** Plain number, 2 decimals by default. */
export function num(x: number | null | undefined, dp = 2): string {
  return isNum(x) ? fixed(x, dp) : DASH;
}

/** Number with an explicit sign (+ or −), for deltas. */
export function signed(x: number | null | undefined, dp = 2): string {
  if (!isNum(x)) return DASH;
  const s = fixed(x, dp);
  return x > 0 && Number(x.toFixed(dp)) !== 0 ? '+' + s : s;
}

/** Basis points, e.g. "40 bps". */
export function bps(x: number | null | undefined, dp = 0): string {
  return isNum(x) ? fixed(x, dp) + ' bps' : DASH;
}

/** Text value or em dash. */
export function text(x: string | null | undefined): string {
  return x === null || x === undefined || x === '' ? DASH : x;
}

/** Numeric value for data-sort attributes: '' for null so it sorts last. */
export function sortVal(x: number | null | undefined): string {
  return isNum(x) ? String(x) : '';
}
