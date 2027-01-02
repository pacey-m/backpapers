#!/usr/bin/env node
/**
 * make-fixtures.mjs: write deterministic SYNTHETIC results to site/fixtures/results/
 * so the website can be built and checked without running the Python engine.
 *
 *   node scripts/make-fixtures.mjs        (or: npm run fixtures)
 *
 * What it produces (same file names and shapes as ../results, see docs/RESULTS_FORMAT.md):
 *   index.json, strategies/<id>.json, returns.json, correlation.json
 *
 * How:
 *   - Strategy metadata is read from the real ../strategies/<id>/meta.json files (plus
 *     strategy.py when it exists). A few FIXTURE_OVERRIDES below change meta fields only to
 *     exercise site code paths (a non-null paper Sharpe, an AI-generated label).
 *   - Daily returns for 2018-01-02..2019-12-31 (weekday NYSE sessions) come from a seeded
 *     PRNG: a synthetic "market", "bond" and five style factors, combined per strategy.
 *   - Statistics are computed here with simple formulas resembling the engine's (plain OLS
 *     t-stats instead of Newey-West). The numbers are NOT real and must never be published.
 *
 * Deliberate edge cases: a not_replicable strategy (all performance null), two benchmarks,
 * one strategy with 40 live ledger rows in two versions (gtaa-faber-2007; version 1 has
 * settings null like an old registry entry), all others live.days = 0 with one version,
 * current_weights.last_rebalance null for sixty-forty,
 * factors null for turn-of-month, breakeven null for industry momentum (negative excess
 * return), leading nulls in industry momentum's return series, paper_sharpe mostly null,
 * a backtest split into in sample / out of sample (turn-of-month, "published" 2018) and one
 * with no out-of-sample data yet (dual momentum, "published" 2019).
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const REPO = path.resolve(SITE, '..');
const STRATEGIES_DIR = path.join(REPO, 'strategies');
const OUT = path.join(SITE, 'fixtures', 'results');

/** Average cost of a trade in the synthetic library, in bps. */
const COST = 4;

const CONFIG = {
  oos_start: '2018-01-01', exec_lag: 1, cost_bps: 1.0, half_spread_bps: 5.0, short_borrow_bps: 50.0, hard_to_borrow_bps: 500.0,
  borrow_spread_bps: 150.0, max_gross_leverage: 2.0,
  factor_model: 'FF5+MOM', factor_se: 'Newey-West HAC, 5 lags', cluster_threshold: 0.5,
  oos_min_days: 63, min_backtest_years: 3,
  forex: {
    cost_bps: 1.0, financing_spread_bps: 100.0, days_per_year: 260, benchmark_id: 'fx-dollar-basket',
    currencies: ['USD', 'EUR', 'JPY', 'GBP', 'CHF', 'CAD', 'AUD', 'NZD', 'NOK', 'SEK'],
    rate_series: { USD: 'DFF', EUR: 'ECBDFR', GBP: 'IUDSOIA' },
  },
  universes: { SP500: { name: 'S&P 500', data_start: '2016-01-04', members_today: 503, stocks: 771 } },
};
const BENCHMARK_ID = 'spy-buy-hold';
const START = '2018-01-02';
const END = '2019-12-31';
const FACTOR_END = '2019-10-31'; // Ken French data lags by a month or two
const LIVE_ID = 'gtaa-faber-2007';
const LIVE_START = '2019-11-01'; // first ledger row is the session after this
const LIVE_V2_FROM = '2019-12-02'; // gtaa's code "changed": version 2 is credited from this session
const ADDED = END; // every other strategy "entered the library" on the last date
const NULL_LEAD = { 'industry-momentum-moskowitz-1999': 5 }; // leading nulls in returns
const NO_FACTORS = new Set(['turn-of-month-mcconnell-2008']);

/** Meta changes that exist only in fixtures, to exercise site code paths. */
const FIXTURE_OVERRIDES = {
  'tsmom-moskowitz-2012': (m) => {
    m.paper.reported = { sharpe: 1.2, annual_return: null, annual_vol: null,
      source_note: 'FIXTURE ONLY: synthetic value used to test the site. Not from the paper.' };
  },
  'vol-managed-moreira-2017': (m) => {
    m.paper.reported = { sharpe: 0.52, annual_return: null, annual_vol: null,
      source_note: 'FIXTURE ONLY: synthetic value used to test the site. Not from the paper.' };
  },
  // FIXTURE ONLY publication years, to exercise the in-sample / out-of-sample split:
  // published 2018 -> 2018 in sample, 2019 out of sample; published 2019 -> no out-of-sample data yet.
  'turn-of-month-mcconnell-2008': (m) => { m.origin = 'ai-generated'; m.paper.year = 2018; },
  'dual-momentum-antonacci-2012': (m) => { m.paper.year = 2019; },
};

/** Per-strategy synthetic knobs: annual two-sided turnover and average gross exposure. */
const TRADING = {
  'spy-buy-hold': [0.02, 1.0], 'sixty-forty': [0.15, 1.0],
  'tsmom-moskowitz-2012': [3.4, 1.35], 'dual-momentum-antonacci-2012': [1.6, 1.0],
  'gtaa-faber-2007': [1.1, 0.78], 'vol-managed-moreira-2017': [2.3, 1.05],
  'turn-of-month-mcconnell-2008': [24.0, 0.2], 'industry-momentum-moskowitz-1999': [4.2, 1.0],
};

const HOLIDAYS = new Set([
  '2018-01-01', '2018-01-15', '2018-02-19', '2018-03-30', '2018-05-28', '2018-07-04',
  '2018-09-03', '2018-11-22', '2018-12-05', '2018-12-25',
  '2019-01-01', '2019-01-21', '2019-02-18', '2019-04-19', '2019-05-27', '2019-07-04',
  '2019-09-02', '2019-11-28', '2019-12-25',
]);

// ---------------------------------------------------------------- random numbers
function mulberry32(seed) {
  return function () {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
/** A standard-normal generator seeded from a string, so each series is stable. */
function normalStream(key) {
  const seed = parseInt(crypto.createHash('sha256').update(key).digest('hex').slice(0, 8), 16);
  const u = mulberry32(seed);
  return () => {
    let a = 0;
    while (a === 0) a = u();
    return Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * u());
  };
}

// ---------------------------------------------------------------- small math helpers
const sum = (a) => a.reduce((s, x) => s + x, 0);
const mean = (a) => sum(a) / a.length;
function std(a) {
  const m = mean(a);
  return Math.sqrt(sum(a.map((x) => (x - m) ** 2)) / (a.length - 1));
}
function corr(a, b) {
  const ma = mean(a), mb = mean(b);
  let sab = 0, saa = 0, sbb = 0;
  for (let i = 0; i < a.length; i++) {
    sab += (a[i] - ma) * (b[i] - mb); saa += (a[i] - ma) ** 2; sbb += (b[i] - mb) ** 2;
  }
  return sab / Math.sqrt(saa * sbb);
}
function erf(x) { // Abramowitz-Stegun 7.1.26
  const s = Math.sign(x); x = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * x);
  const y = 1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
  return s * y;
}
const normCdf = (x) => 0.5 * (1 + erf(x / Math.SQRT2));
function normInv(p) { // Acklam's rational approximation
  const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239];
  const b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572];
  const c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
  const d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
  const pl = 0.02425;
  if (p < pl) { const q = Math.sqrt(-2 * Math.log(p)); return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
  if (p > 1 - pl) { const q = Math.sqrt(-2 * Math.log(1 - p)); return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
  const q = p - 0.5, r = q * q;
  return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
}
/** Invert a square matrix (Gauss-Jordan). Small sizes only. */
function invert(M) {
  const n = M.length;
  const A = M.map((row, i) => [...row, ...Array.from({ length: n }, (_, j) => (i === j ? 1 : 0))]);
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
    [A[c], A[p]] = [A[p], A[c]];
    const pv = A[c][c];
    for (let j = 0; j < 2 * n; j++) A[c][j] /= pv;
    for (let r = 0; r < n; r++) {
      if (r === c) continue;
      const f = A[r][c];
      for (let j = 0; j < 2 * n; j++) A[r][j] -= f * A[c][j];
    }
  }
  return A.map((row) => row.slice(n));
}
/** sha256 hex, first 12 chars (like engine/loader.code_hash). */
const codeHash = (s) => crypto.createHash('sha256').update(s).digest('hex').slice(0, 12);
const round = (x, dp) => (x === null || !Number.isFinite(x) ? null : Math.round(x * 10 ** dp) / 10 ** dp);

// ---------------------------------------------------------------- calendar
function sessions() {
  const out = [];
  const d = new Date(START + 'T00:00:00Z');
  const end = new Date(END + 'T00:00:00Z');
  while (d <= end) {
    const iso = d.toISOString().slice(0, 10);
    const wd = d.getUTCDay();
    if (wd !== 0 && wd !== 6 && !HOLIDAYS.has(iso)) out.push(iso);
    d.setUTCDate(d.getUTCDate() + 1);
  }
  return out;
}
const dates = sessions();
const N = dates.length;
const month = (d) => d.slice(0, 7);
const isMonthEnd = dates.map((d, i) => i === N - 1 || month(dates[i + 1]) !== month(d));
const sessionOfMonth = [];
dates.forEach((d, i) => sessionOfMonth.push(i > 0 && month(dates[i - 1]) === month(d) ? sessionOfMonth[i - 1] + 1 : 1));
const inRange = (d, a, b) => d >= a && d <= b;

// ---------------------------------------------------------------- base series
// Cash earns nothing in the engine, so rf is zero.
const rf = dates.map(() => 0);
const zm = normalStream('market');
const mkt = dates.map((d) => {
  let mu = 0.0009, sig = 0.008;
  if (inRange(d, '2018-02-01', '2018-02-09')) { mu = -0.008; sig = 0.02; }
  else if (inRange(d, '2018-10-01', '2018-12-24')) { mu = -0.0025; sig = 0.016; }
  else if (inRange(d, '2018-12-26', '2019-01-31')) { mu = 0.003; sig = 0.012; }
  else if (inRange(d, '2019-05-01', '2019-05-31')) { mu = -0.002; sig = 0.01; }
  else if (inRange(d, '2019-08-01', '2019-08-31')) { mu = -0.0005; sig = 0.013; }
  else if (inRange(d, '2019-11-01', '2019-12-31')) { mu = -0.0006; sig = 0.009; }
  return mu + sig * zm();
});
const zb = normalStream('bond');
const bond = dates.map((d, i) => 0.00015 + 0.0028 * zb() - 0.08 * (mkt[i] - 0.0005));
const factorNames = ['SMB', 'HML', 'RMW', 'CMA', 'MOM'];
const fac = {};
for (const f of factorNames) {
  const z = normalStream('factor-' + f);
  fac[f] = dates.map(() => 0.00005 + 0.004 * z());
}
fac.MOM = fac.MOM.map((x, i) => x - 0.3 * fac.HML[i]);

// Volatility-managed weight: 0.15^2 / realised variance of the last 22 sessions, cap 1.5.
const vmWeight = new Array(N).fill(1);
for (let i = 0, w = 1; i < N; i++) {
  vmWeight[i] = w;
  if (isMonthEnd[i] && i >= 21) {
    const win = mkt.slice(i - 21, i + 1);
    const rv = (sum(win.map((x) => x * x)) * 252) / 22;
    w = Math.min(1.5, 0.15 ** 2 / rv);
  }
}

/** Synthetic daily return generators, one per active strategy id. */
function makeSeries(id) {
  const z = normalStream('strategy-' + id);
  return dates.map((d, i) => {
    const m = mkt[i], b = bond[i], r = rf[i];
    switch (id) {
      case 'spy-buy-hold': return m;
      case 'sixty-forty': return 0.6 * m + 0.4 * b;
      case 'tsmom-moskowitz-2012':
        return r + 0.15 * (m - r) + 0.6 * (b - r) + 0.25 * fac.MOM[i] + 0.0001 + 0.0055 * z();
      case 'dual-momentum-antonacci-2012':
        return inRange(d, '2018-11-01', '2019-02-28') ? b + 0.0004 * z() : 0.97 * m + 0.002 * z();
      case 'gtaa-faber-2007':
        return inRange(d, '2018-10-31', '2019-02-28')
          ? 0.2 * m + 0.3 * b + 0.5 * r + 0.003 * z()
          : 0.5 * m + 0.3 * b + 0.2 * r + 0.1 * fac.HML[i] + 0.004 * z();
      case 'vol-managed-moreira-2017': return r + vmWeight[i] * (m - r) - 0.00002 + 0.0008 * z();
      case 'turn-of-month-mcconnell-2008':
        return (isMonthEnd[i] || sessionOfMonth[i] <= 3 ? m : r) - 0.00001;
      case 'industry-momentum-moskowitz-1999':
        return 1.05 * m + 0.4 * fac.MOM[i] - 0.0003 + 0.004 * z();
      default: return r + 0.01 * z();
    }
  });
}

// ---------------------------------------------------------------- statistics
/**
 * Compute the stats object (keys as in docs/RESULTS_FORMAT.md backtest.stats) for daily
 * returns `r` with matching `rfx` and `dts`; `bench` is the benchmark's returns on the same
 * dates (or null); `sr0` is the deflated-Sharpe hurdle per day (or null).
 */
function computeStats(r, rfx, dts, bench, id, sr0) {
  const n = r.length;
  const ex = r.map((x, i) => x - rfx[i]);
  const eq = []; let v = 1;
  for (const x of r) { v *= 1 + x; eq.push(v); }
  const total = v - 1;
  const years = (Date.parse(dts[n - 1]) - Date.parse(dts[0])) / (365.25 * 86_400_000); // as engine/metrics.py
  const cagr = (1 + total) ** (1 / years) - 1;
  const sdEx = std(ex);
  const srD = mean(ex) / sdEx;
  const down = Math.sqrt(mean(ex.map((x) => Math.min(x, 0) ** 2)));
  // drawdown
  let peak = 1, peakI = 0, mdd = 0, mddS = 0, mddE = 0;
  eq.forEach((x, i) => {
    if (x > peak) { peak = x; peakI = i; }
    const dd = x / peak - 1;
    if (dd < mdd) { mdd = dd; mddS = peakI; mddE = i; }
  });
  const m3 = mean(ex.map((x) => ((x - mean(ex)) / sdEx) ** 3));
  const m4 = mean(ex.map((x) => ((x - mean(ex)) / sdEx) ** 4)) - 3;
  const monthly = monthlyReturns(r, dts).map((x) => x.return);
  const [turnover, gross] = TRADING[id] ?? [1, 1];
  const exAnnual = mean(ex) * 252;
  const breakeven = exAnnual > 0 ? ((exAnnual + turnover * COST / 1e4) / turnover) * 1e4 : null;
  const psrAt = (s0) => normCdf(((srD - s0) * Math.sqrt(n - 1)) / Math.sqrt(1 - m3 * srD + ((m4 + 2) / 4) * srD * srD));
  let beta = null, cb = null;
  if (bench) {
    const mb = mean(bench);
    beta = sum(r.map((x, i) => (x - mean(r)) * (bench[i] - mb))) / sum(bench.map((x) => (x - mb) ** 2));
    cb = corr(r, bench);
  }
  return {
    total_return: round(total, 6), cagr: round(cagr, 6), vol: round(std(r) * Math.sqrt(252), 6),
    sharpe: round(srD * Math.sqrt(252), 4), sharpe_above_cash: round(srD * Math.sqrt(252) - 0.15, 4), sortino: round((mean(ex) / down) * Math.sqrt(252), 4),
    max_drawdown: round(mdd, 6), max_drawdown_start: dts[mddS], max_drawdown_end: dts[mddE],
    calmar: mdd < 0 ? round(cagr / -mdd, 4) : null, skew: round(m3, 4), kurtosis: round(m4, 4),
    best_month: round(Math.max(...monthly), 6), worst_month: round(Math.min(...monthly), 6),
    pct_positive_months: round(monthly.filter((x) => x > 0).length / monthly.length, 4),
    avg_gross_exposure: round(gross, 4), turnover: round(turnover, 4), breakeven_bps: round(breakeven, 1),
    psr: round(psrAt(0), 4), deflated_sharpe: sr0 === null ? null : round(psrAt(sr0), 4),
    beta_to_benchmark: round(beta, 4), correlation_to_benchmark: round(cb, 4),
  };
}
function monthlyReturns(r, dts) {
  const out = [];
  r.forEach((x, i) => {
    const m = month(dts[i]);
    if (!out.length || out[out.length - 1].month !== m) out.push({ month: m, g: 1 });
    out[out.length - 1].g *= 1 + x;
  });
  return out.map((o) => ({ month: o.month, return: round(o.g - 1, 6) }));
}
function annualReturns(r, dts) {
  const g = {};
  r.forEach((x, i) => { const y = +dts[i].slice(0, 4); g[y] = (g[y] ?? 1) * (1 + x); });
  return Object.keys(g).map((y) => ({ year: +y, value: g[y] - 1 }));
}
/** decay.in_sample / decay.out_of_sample, like engine/metrics.period_block (null if empty). */
function periodBlock(r, rfx, dts, b) {
  if (!r.length) return null;
  const enough = r.length >= CONFIG.oos_min_days;
  const ex = r.map((x, i) => x - rfx[i]);
  const total = r.reduce((g, x) => g * (1 + x), 1) - 1;
  const yrs = (Date.parse(dts[dts.length - 1]) - Date.parse(dts[0])) / (365.25 * 864e5);
  let v = 1, peak = 1, mdd = 0;
  for (const x of r) { v *= 1 + x; peak = Math.max(peak, v); mdd = Math.min(mdd, v / peak - 1); }
  const sr = (e) => (mean(e) / std(e)) * Math.sqrt(252);
  return {
    start: dts[0], end: dts[dts.length - 1], days: r.length, total_return: round(total, 6),
    cagr: enough && yrs > 0 ? round((1 + total) ** (1 / yrs) - 1, 6) : null,
    vol: enough ? round(std(r) * Math.sqrt(252), 6) : null,
    sharpe: enough ? round(sr(ex), 4) : null,
    max_drawdown: round(mdd, 6),
    benchmark_total_return: b ? round(b.reduce((g, x) => g * (1 + x), 1) - 1, 6) : null,
    benchmark_sharpe: b && enough ? round(sr(b.map((x, i) => x - rfx[i])), 4) : null,
  };
}
function curve(r) { const out = []; let v = 1; for (const x of r) { v *= 1 + x; out.push(round(v, 6)); } return out; }
function drawdown(eq) { let p = -Infinity; return eq.map((x) => { p = Math.max(p, x); return round(x / p - 1, 6); }); }

/** OLS of excess returns on Mkt-RF and the five style factors; plain OLS t-stats. */
function factorRegression(r, idx) {
  const use = idx.filter((i) => dates[i] <= FACTOR_END);
  const X = use.map((i) => [1, mkt[i] - rf[i], ...factorNames.map((f) => fac[f][i])]);
  const y = use.map((i, k) => r[idx.indexOf(i)] - rf[i]);
  const k = X[0].length, n = X.length;
  const XtX = Array.from({ length: k }, (_, a) => Array.from({ length: k }, (_, b) => sum(X.map((row) => row[a] * row[b]))));
  const Xty = Array.from({ length: k }, (_, a) => sum(X.map((row, t) => row[a] * y[t])));
  const inv = invert(XtX);
  const coef = inv.map((row) => sum(row.map((v, j) => v * Xty[j])));
  const resid = y.map((v, t) => v - sum(X[t].map((x, j) => x * coef[j])));
  const sse = sum(resid.map((e) => e * e));
  const sst = sum(y.map((v) => (v - mean(y)) ** 2));
  const s2 = sse / (n - k);
  const t = coef.map((c, j) => c / Math.sqrt(s2 * inv[j][j]));
  const names = ['Mkt-RF', ...factorNames];
  return {
    model: CONFIG.factor_model, start: dates[use[0]], end: dates[use[use.length - 1]], n_obs: n,
    alpha_annual: round(coef[0] * 252, 6), alpha_t: round(t[0], 3), r2: round(1 - sse / sst, 4),
    betas: Object.fromEntries(names.map((nm, j) => [nm, { beta: round(coef[j + 1], 4), t: round(t[j + 1], 3) }])),
  };
}

// ---------------------------------------------------------------- build
function readMeta() {
  const ids = fs.readdirSync(STRATEGIES_DIR).filter((d) => fs.existsSync(path.join(STRATEGIES_DIR, d, 'meta.json'))).sort();
  return ids.map((id) => {
    const meta = JSON.parse(fs.readFileSync(path.join(STRATEGIES_DIR, id, 'meta.json'), 'utf8'));
    FIXTURE_OVERRIDES[id]?.(meta);
    const pyPath = path.join(STRATEGIES_DIR, id, 'strategy.py');
    let code = null;
    if (meta.status !== 'not_replicable') {
      code = fs.existsSync(pyPath)
        ? fs.readFileSync(pyPath, 'utf8').replace(/\r\n/g, '\n')
        : `"""FIXTURE placeholder: strategies/${id}/strategy.py did not exist when fixtures were generated."""\nfrom engine.interface import BaseStrategy\n\n\nclass Strategy(BaseStrategy):\n    universe = ${JSON.stringify(meta.instruments)}\n    rebalance = "${meta.rebalance}"\n\n    def weights(self, prices, ctx):\n        n = len(self.universe)\n        return {t: 1.0 / n for t in self.universe}\n`;
    }
    return { id, meta, code };
  });
}

function currentWeights(meta) {
  const ins = meta.instruments;
  const w = {};
  switch (meta.id) {
    case 'tsmom-moskowitz-2012': ins.forEach((t, i) => { w[t] = round((i % 3 === 2 ? -1 : 1) * (0.12 + 0.03 * i), 4); }); break;
    case 'gtaa-faber-2007': ins.forEach((t, i) => { if (i !== 4) w[t] = 0.2; }); break;
    case 'dual-momentum-antonacci-2012': w.SPY = 1; break;
    case 'vol-managed-moreira-2017': w.SPY = 1.2; break;
    case 'turn-of-month-mcconnell-2008': w.SPY = 1; break;
    case 'industry-momentum-moskowitz-1999': ['XLK', 'XLV', 'XLY'].forEach((t) => { w[t] = round(1 / 3, 4); }); break;
    case 'sixty-forty': w.SPY = 0.6; w.AGG = 0.4; break;
    default: ins.forEach((t) => { w[t] = round(1 / ins.length, 4); });
  }
  // last_rebalance: the last decision date before END for the rebalance frequency
  // (null for sixty-forty, to exercise the fallback text on the strategy page).
  let lastRebalance = END;
  if (meta.id === 'sixty-forty') lastRebalance = null;
  else if (meta.rebalance === 'M') lastRebalance = dates.filter((d, i) => isMonthEnd[i] && i < N - 1).pop();
  else if (meta.rebalance === 'W') lastRebalance = '2019-12-27';
  return { date: END, weights: w, cash: round(1 - sum(Object.values(w)), 4), last_rebalance: lastRebalance };
}

/** settings block of a ledger version (ledger/registry.json), as engine/ledger.py writes it. */
function versionSettings() {
  return { cost_bps: CONFIG.cost_bps, exec_lag: CONFIG.exec_lag,
    borrow_spread_bps: CONFIG.borrow_spread_bps, short_borrow_bps: CONFIG.short_borrow_bps };
}

function main() {
  const entries = readMeta();
  const active = entries.filter((e) => e.meta.status === 'active');
  const benchFull = makeSeries(BENCHMARK_ID);

  // 1. daily series (with leading nulls where configured)
  const series = {};
  for (const e of active) {
    const s = makeSeries(e.id).map((x) => round(x, 8));
    for (let i = 0; i < (NULL_LEAD[e.id] ?? 0); i++) s[i] = null;
    series[e.id] = s;
  }

  // 2. deflated-Sharpe hurdle from the dispersion of trial Sharpe ratios (non-benchmarks)
  const trials = active.filter((e) => !e.meta.is_benchmark);
  const srDaily = (s) => {
    const ex = s.map((x, i) => (x === null ? null : x - rf[i])).filter((x) => x !== null);
    return mean(ex) / std(ex);
  };
  const nT = trials.length;
  const vSR = nT > 1 ? std(trials.map((e) => srDaily(series[e.id]))) ** 2 : 0;
  const gamma = 0.5772156649;
  const sr0 = Math.sqrt(vSR) * ((1 - gamma) * normInv(1 - 1 / nT) + gamma * normInv(1 - 1 / (nT * Math.E)));

  // 3. correlation matrix and average-linkage clusters
  const ids = active.map((e) => e.id);
  const matrix = ids.map((a) => ids.map((b) => {
    const idx = dates.map((_, i) => i).filter((i) => series[a][i] !== null && series[b][i] !== null);
    return round(corr(idx.map((i) => series[a][i]), idx.map((i) => series[b][i])), 4);
  }));
  let clusters = ids.map((_, i) => [i]);
  const avgDist = (A, B) => mean(A.flatMap((i) => B.map((j) => 1 - matrix[i][j])));
  for (;;) {
    let best = null;
    for (let a = 0; a < clusters.length; a++)
      for (let b = a + 1; b < clusters.length; b++) {
        const d = avgDist(clusters[a], clusters[b]);
        if (d < 1 - CONFIG.cluster_threshold && (!best || d < best.d)) best = { a, b, d };
      }
    if (!best) break;
    clusters[best.a] = [...clusters[best.a], ...clusters[best.b]].sort((x, y) => x - y);
    clusters.splice(best.b, 1);
  }
  clusters.sort((x, y) => x[0] - y[0]);
  const clusterOf = {};
  clusters.forEach((c, k) => c.forEach((i) => { clusterOf[ids[i]] = k + 1; }));

  // 4. per-strategy files and index rows
  fs.rmSync(OUT, { recursive: true, force: true });
  fs.mkdirSync(path.join(OUT, 'strategies'), { recursive: true });
  const rows = [];
  for (const { id, meta, code } of entries) {
    const isActive = meta.status === 'active';
    const p = meta.paper;
    const paperSharpe = p?.reported?.sharpe ?? null;
    let backtest = null, live = null, factors = null, weights = null, validation = null, oos = null;
    let inSample = null, outOfSample = null, postSample = null;

    if (isActive) {
      const idx = dates.map((_, i) => i).filter((i) => series[id][i] !== null);
      const r = idx.map((i) => series[id][i]);
      const dts = idx.map((i) => dates[i]);
      const rfx = idx.map((i) => rf[i]);
      const b = idx.map((i) => benchFull[i]);
      const isBench = id === BENCHMARK_ID;
      const stats = computeStats(r, rfx, dts, b, id, meta.is_benchmark ? null : sr0);
      const eq = curve(r), beq = curve(b);
      const ann = annualReturns(r, dts);
      const bann = annualReturns(b, dts);
      backtest = {
        start: dts[0], end: dts[dts.length - 1], start_note: null, cost_bps: COST,
        stats,
        benchmark_stats: isBench ? null : computeStats(b, rfx, dts, b, BENCHMARK_ID, null),
        equity: { dates: dts, values: eq, benchmark: isBench ? null : beq },
        drawdown: { dates: dts, values: drawdown(eq), benchmark: isBench ? null : drawdown(beq) },
        annual_returns: ann.map((a, k) => ({ year: a.year, return: round(a.value, 6), benchmark: isBench ? null : round(bann[k].value, 6) })),
        monthly_returns: monthlyReturns(r, dts),
      };
      // Split at publication: out of sample from 1 January of the year after paper.year
      // (benchmarks have no paper: everything is out of sample).
      const cut = p ? `${p.year + 1}-01-01` : '0000';
      const part = (keep) => {
        const k = dts.map((d, i) => i).filter((i) => keep(dts[i]));
        return periodBlock(k.map((i) => r[i]), k.map((i) => rfx[i]), k.map((i) => dts[i]), isBench ? null : k.map((i) => b[i]));
      };
      inSample = part((d) => d < cut);
      outOfSample = part((d) => d >= cut);
      oos = outOfSample?.sharpe ?? null;
      postSample = stats.sharpe;   // every seed paper's data ends before 2018
      const hash = codeHash(code);
      if (id === LIVE_ID) {
        const li = idx.filter((i) => dates[i] > LIVE_START);
        const lr = li.map((i) => series[id][i]);
        const ld = li.map((i) => dates[i]);
        const nav = curve(lr);
        const lstats = computeStats(lr, li.map((i) => rf[i]), ld, li.map((i) => benchFull[i]), id, sr0);
        // Two versions: v1 is an old-style entry without settings (null), v2 the current code.
        const versions = [
          { version: 1, code_hash: codeHash('FIXTURE: earlier strategy.py'), from: LIVE_START, settings: null },
          { version: 2, code_hash: hash, from: LIVE_V2_FROM, settings: versionSettings() },
        ];
        const versionOn = (d) => (d >= LIVE_V2_FROM ? 2 : 1);
        live = {
          start: LIVE_START, end: ld[ld.length - 1], version: 2, versions, days: lr.length,
          stats: lr.length >= 20 ? lstats : null, total_return: round(nav[nav.length - 1] - 1, 6),
          equity: { dates: ld, values: nav },
          recent: ld.slice(-30).map((d, k) => ({ date: d, version: versionOn(d), return: round(lr[lr.length - 30 + k], 8), nav: nav[nav.length - 30 + k] })),
        };
      } else {
        live = { start: ADDED, end: ADDED, version: 1,
          versions: [{ version: 1, code_hash: hash, from: ADDED, settings: versionSettings() }],
          days: 0, stats: null, total_return: null, equity: { dates: [], values: [] }, recent: [] };
      }
      if (!meta.is_benchmark && !NO_FACTORS.has(id)) factors = factorRegression(r, idx);
      weights = currentWeights(meta);
      const n = meta.instruments.length;
      validation = {
        passed: true,
        checks: [
          { name: 'schema', passed: true, detail: 'meta.json matches schemas/meta.schema.json' },
          { name: 'imports', passed: true, detail: 'only math, numpy, pandas, engine.interface' },
          { name: 'universe', passed: true, detail: `Strategy.universe equals meta.instruments (${n} tickers)` },
          { name: 'weights', passed: true, detail: 'finite weights for universe tickers only' },
          { name: 'leverage', passed: true, detail: `max gross ${round(TRADING[id]?.[1] ?? 1, 2)} <= ${CONFIG.max_gross_leverage}` },
          { name: 'determinism', passed: true, detail: 'two runs gave identical weights' },
        ],
      };
    }

    const delta = paperSharpe !== null && oos !== null ? round(oos - paperSharpe, 4) : null;
    const decay = {
      paper_sharpe: paperSharpe,
      paper_sample_end: p?.sample_end ?? null,
      publication_year: p?.year ?? null,
      oos_start: outOfSample?.start ?? null,
      oos_sharpe: oos,
      in_sample: inSample,
      out_of_sample: outOfSample,
      post_sample_start: isActive && p ? backtest.start : null,
      post_sample_sharpe: isActive && p ? postSample : null,
      delta,
      ratio: paperSharpe && oos !== null ? round(oos / paperSharpe, 4) : null,
    };
    const detail = {
      id, meta, code, code_hash: code ? codeHash(code) : null,
      status: meta.status, error: null, validation, backtest, live, decay, factors, current_weights: weights,
    };
    fs.writeFileSync(path.join(OUT, 'strategies', id + '.json'), JSON.stringify(detail));

    rows.push({
      id, name: meta.name, status: meta.status, status_reason: meta.status_reason ?? null,
      origin: meta.origin, verified: meta.verified, is_benchmark: meta.is_benchmark,
      category: meta.category, asset_class: meta.asset_class, instruments: meta.instruments,
      rebalance: meta.rebalance, summary: meta.summary,
      paper: p ? { title: p.title, authors: p.authors, year: p.year, journal: p.journal ?? null, url: p.url } : null,
      backtest: backtest ? { cagr: backtest.stats.cagr, vol: backtest.stats.vol, sharpe: backtest.stats.sharpe, max_drawdown: backtest.stats.max_drawdown, total_return: backtest.stats.total_return, start: backtest.start, start_note: null } : null,
      live: live ? { start: live.start, end: live.end, days: live.days, total_return: live.total_return, sharpe: live.stats?.sharpe ?? null } : null,
      decay: { paper_sharpe: paperSharpe, oos_start: outOfSample?.start ?? null, oos_sharpe: oos, delta },
      deflated_sharpe: backtest?.stats.deflated_sharpe ?? null,
      turnover: backtest?.stats.turnover ?? null,
      breakeven_bps: backtest?.stats.breakeven_bps ?? null,
      cluster: clusterOf[id] ?? null,
    });
  }

  const index = {
    generated_at: '2019-12-31T22:15:00Z', oos_start: CONFIG.oos_start, data_start: dates[0], data_end: END,
    n_trials: nT, benchmark_id: BENCHMARK_ID, config: CONFIG, strategies: rows,
  };
  fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(index, null, 2));
  fs.writeFileSync(path.join(OUT, 'returns.json'), JSON.stringify({ dates, series }));
  fs.writeFileSync(path.join(OUT, 'correlation.json'), JSON.stringify({
    method: 'Pearson correlation of daily net returns since OOS start; average-linkage clustering on 1 - correlation, cut at 1 - threshold',
    threshold: CONFIG.cluster_threshold, ids, names: active.map((e) => e.meta.name), matrix,
    clusters: clusters.map((c, k) => ({ cluster: k + 1, members: c.map((i) => ids[i]) })),
  }, null, 2));
  console.log(`fixtures: ${entries.length} strategies, ${N} sessions, ${clusters.length} clusters -> ${path.relative(SITE, OUT)}`);
}

main();
