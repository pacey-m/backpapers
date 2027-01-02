/**
 * Build-time data access. The ONLY place the site reads engine output.
 *
 * Files and shapes are defined in docs/RESULTS_FORMAT.md (the engine -> site contract).
 * If a field changes there, update the types below in the same commit.
 *
 * Location: $RESULTS_DIR if set (relative paths resolve against the site folder), else
 * ../results next to site/. `npm run build:fixtures` points RESULTS_DIR at
 * site/fixtures/results (synthetic data from scripts/make-fixtures.mjs).
 *
 * Every numeric field may be null; pages must render with any of them missing.
 */
import fs from 'node:fs';
import path from 'node:path';

// ------------------------------------------------------------------ types

export type Status = 'active' | 'not_replicable' | 'failed' | 'retired';

export interface Config {
  oos_start: string;
  exec_lag: number;
  /** Stocks and ETFs: a trade costs half the ticker's bid-ask spread (half_spread_bps if unknown) + cost_bps. */
  cost_bps: number;
  half_spread_bps: number;
  borrow_spread_bps: number;         // a year on borrowed cash, on top of the cash rate
  short_borrow_bps: number;          // a year on short positions; hard_to_borrow_bps for some funds
  hard_to_borrow_bps: number;
  max_gross_leverage: number;
  factor_model: string;
  factor_se: string;
  cluster_threshold: number;
  /** Sessions a period needs before its Sharpe / CAGR / vol are shown. Missing in older results. */
  oos_min_days?: number;
  min_backtest_years?: number;       // a late-starting strategy needs at least this many years of backtest
  /** Crypto (24/7 calendar) settings. Missing in older results. */
  crypto?: { cost_bps: number; borrow_spread_bps: number; days_per_year: number; benchmark_id: string; intraday_tickers: string[] };
  /** Forex (24/5 calendar) settings. Missing in older results. */
  forex?: {
    cost_bps: number; financing_spread_bps: number; days_per_year: number; benchmark_id: string;
    currencies: string[]; rate_series: Record<string, string>;
  };
  /** Futures (NYSE sessions, CME settlement prices) settings. Missing in older results. */
  futures?: {
    cost_bps: number; days_per_year: number; benchmark_id: string;
    max_rank: number; roll: string; markets: Record<string, string>;
  };
  /** Index universes ("SP500"): point-in-time members. Missing in older results; counts null if not loaded. */
  universes?: Record<string, { name: string; data_start: string; members_today: number | null; stocks: number | null }>;
}

/** "nyse" = exchange-listed (NYSE sessions); "crypto" = every UTC day; "forex" = every weekday;
 *  "futures" = NYSE sessions, futures settings. */
export type Calendar = 'nyse' | 'crypto' | 'forex' | 'futures';

/** decay.in_sample / decay.out_of_sample: one part of the backtest, split at the paper's publication. */
export interface Period {
  start: string; end: string; days: number;
  total_return: number | null; cagr: number | null; vol: number | null; sharpe: number | null;
  max_drawdown: number | null; benchmark_total_return: number | null; benchmark_sharpe: number | null;
}

export interface IndexRow {
  id: string;
  name: string;
  status: Status;
  status_reason: string | null;
  origin: 'hand-coded' | 'ai-generated';
  verified: boolean;
  is_benchmark: boolean;
  category: string;
  asset_class: string[];
  instruments: string[];
  rebalance: 'D' | 'W' | 'M' | 'I';
  /** Missing in older results (= "nyse"). */
  calendar?: Calendar;
  summary: string;
  paper: { title: string; authors: string[]; year: number; journal: string | null; url: string } | null;
  backtest: {
    cagr: number | null; vol: number | null; sharpe: number | null; max_drawdown: number | null; total_return: number | null;
    start?: string; start_note?: string | null;   // start_note: why it starts after the library start (late start), else null
  } | null;
  live: { start: string; end: string; days: number; total_return: number | null; sharpe: number | null } | null;
  /** oos_* = after the paper's publication. oos_start is missing in older results. */
  decay: { paper_sharpe: number | null; paper_sharpe_checked?: boolean; oos_start?: string | null; oos_sharpe: number | null; delta: number | null } | null;
  deflated_sharpe: number | null;
  turnover: number | null;
  breakeven_bps: number | null;
  cluster: number | null;
}

export interface Index {
  generated_at: string;
  oos_start: string;
  data_start: string | null;
  data_end: string | null;
  n_trials: number | null;
  benchmark_id: string;
  config: Config;
  strategies: IndexRow[];
}

/** Keys of backtest.stats / benchmark_stats / live.stats. */
export interface Stats {
  total_return: number | null; cagr: number | null; vol: number | null;
  sharpe: number | null; sharpe_above_cash?: number | null; sortino: number | null;
  max_drawdown: number | null; max_drawdown_start: string | null; max_drawdown_end: string | null;
  calmar: number | null; skew: number | null; kurtosis: number | null;
  best_month: number | null; worst_month: number | null; pct_positive_months: number | null;
  avg_gross_exposure: number | null; turnover: number | null; breakeven_bps: number | null;
  psr: number | null; deflated_sharpe: number | null;
  beta_to_benchmark: number | null; correlation_to_benchmark: number | null;
}

export interface Series { dates: string[]; values: (number | null)[]; benchmark?: (number | null)[] | null }

export interface Meta {
  id: string; name: string; status: Status; status_reason?: string | null;
  origin: 'hand-coded' | 'ai-generated'; verified: boolean; is_benchmark: boolean;
  category: string; asset_class: string[]; instruments: string[]; instrument_description?: string;
  rebalance: 'D' | 'W' | 'M' | 'I'; summary: string; rationale: string; rules: string[];
  paper: {
    title: string; authors: string[]; year: number; journal?: string | null; volume?: string | null;
    pages?: string | null; doi?: string | null; url: string; ssrn_id?: string | null; arxiv_id?: string | null;
    first_public?: string | null; sample_start?: number | null; sample_end?: number | null;
    reported?: { sharpe?: number | null; annual_return?: number | null; annual_vol?: number | null; source_note?: string | null };
    /** Figures the AI found in the paper, not checked by a person. */
    noted?: { sharpe?: number | null; annual_return?: number | null; annual_vol?: number | null; source_note: string };
    citation_verified: boolean;
  } | null;
  replication: { confidence: 'high' | 'medium' | 'low' | 'none'; deviations: string[]; data_needed: string[]; free_data: boolean; /** Date of the last comparison with the whole paper (pipeline). */ compared?: string };
  cost_bps?: number | null; added: string; tags?: string[];
}

export interface Detail {
  id: string;
  meta: Meta;
  code: string | null;
  code_hash: string | null;
  status: Status;
  error: string | null;
  validation: { passed: boolean; checks: { name: string; passed: boolean; detail: string | null }[] } | null;
  backtest: {
    start: string; end: string; cost_bps: number | null;
    /** Why the backtest starts after the library start (an instrument started trading later); null otherwise. */
    start_note?: string | null;
    /** Missing in older results (= "nyse", 252, index.benchmark_id). */
    calendar?: Calendar; periods_per_year?: number; benchmark_id?: string | null;
    stats: Stats | null; benchmark_stats: Stats | null;
    equity: Series | null; drawdown: Series | null;
    annual_returns: { year: number; return: number | null; benchmark: number | null }[] | null;
    monthly_returns: { month: string; return: number | null }[] | null;
  } | null;
  live: {
    start: string; end: string; version: number | null; days: number;
    /** Every ledger version, oldest first. Missing in results written before it existed. */
    versions?: LiveVersion[] | null;
    stats: Stats | null; total_return: number | null;
    equity: Series | null;
    recent: { date: string; version?: number | null; return: number | null; nav: number | null }[] | null;
  } | null;
  decay: {
    paper_sharpe: number | null; paper_sharpe_checked?: boolean; paper_sample_end: number | null; publication_year: number | null;
    /** First out-of-sample session (after publication). Missing in older results. */
    oos_start?: string | null;
    /** Sharpe after the paper's publication. */
    oos_sharpe: number | null;
    /** Backtest split at publication; missing in older results. */
    in_sample?: Period | null; out_of_sample?: Period | null;
    post_sample_start: string | null; post_sample_sharpe: number | null;
    delta: number | null; ratio: number | null;
  } | null;
  factors: {
    model: string; start: string; end: string; n_obs: number | null;
    alpha_annual: number | null; alpha_t: number | null; r2: number | null;
    betas: Record<string, { beta?: number | null; t?: number | null }>;
  } | null;
  current_weights: {
    date: string; weights: Record<string, number>; cash: number | null;
    /** Date of the most recent rebalance; missing in older results. */
    last_rebalance?: string | null;
  } | null;
}

/** One entry of live.versions (ledger/registry.json). settings is null for old entries. */
export interface LiveVersion {
  version: number;
  code_hash: string | null;
  from: string;
  settings: { cost_bps?: number | null; exec_lag?: number | null; borrow_spread_bps?: number | null; short_borrow_bps?: number | null } | null;
}

export interface Returns { dates: string[]; series: Record<string, (number | null)[]> }

export interface Correlation {
  method: string; threshold: number; ids: string[]; names: string[];
  matrix: (number | null)[][]; clusters: { cluster: number; members: string[] }[];
}

// ------------------------------------------------------------------ loading

/** Absolute path of the results folder used for this build. */
export const RESULTS_DIR = process.env.RESULTS_DIR
  ? path.resolve(process.cwd(), process.env.RESULTS_DIR)
  : path.resolve(process.cwd(), '../results');

const cache = new Map<string, unknown>();

function readJson<T>(rel: string, required = true): T | null {
  if (cache.has(rel)) return cache.get(rel) as T;
  const file = path.join(RESULTS_DIR, rel);
  if (!fs.existsSync(file)) {
    if (required) {
      throw new Error(
        `Backpapers site: ${file} not found.\n` +
        `Run the engine first (python run.py from the repo root), or build against the\n` +
        `synthetic fixtures with "npm run build:fixtures". RESULTS_DIR=${process.env.RESULTS_DIR ?? '(unset)'}`,
      );
    }
    return null;
  }
  const value = JSON.parse(fs.readFileSync(file, 'utf8')) as T;
  cache.set(rel, value);
  return value;
}

/** results/index.json (required). */
export function loadIndex(): Index {
  return readJson<Index>('index.json')!;
}

/** results/strategies/<id>.json, or null if the file is missing. */
export function loadDetail(id: string): Detail | null {
  return readJson<Detail>(`strategies/${id}.json`, false);
}

/** results/returns.json, or an empty structure if missing. */
export function loadReturns(): Returns {
  return readJson<Returns>('returns.json', false) ?? { dates: [], series: {} };
}

/**
 * Strategies per file of /data/returns/<k>.json. returns.json grows with every strategy
 * and every day; split like this, no served file comes near Cloudflare's 25 MiB limit
 * per file, and the portfolio page only loads the files of the strategies picked.
 */
export const RETURNS_PER_SHARD = 10;

/** The ids of returns.json's series, in chunks of RETURNS_PER_SHARD (one per /data/returns/<k>.json). */
export function returnShards(): string[][] {
  const ids = Object.keys(loadReturns().series);
  const out: string[][] = [];
  for (let i = 0; i < ids.length; i += RETURNS_PER_SHARD) out.push(ids.slice(i, i + RETURNS_PER_SHARD));
  return out;
}

/** Fewest shared days for a correlation to the benchmark to be shown. */
const MIN_CORR_DAYS = 60;
let benchCorr: Map<string, number> | null = null;

/** Pearson correlation of two return series over the days both have a value. */
function pearson(a: (number | null)[], b: (number | null)[]): number | null {
  const xs: number[] = [], ys: number[] = [];
  for (let i = 0; i < Math.min(a.length, b.length); i++) {
    const x = a[i], y = b[i];
    if (x !== null && y !== null && Number.isFinite(x) && Number.isFinite(y)) { xs.push(x); ys.push(y); }
  }
  if (xs.length < MIN_CORR_DAYS) return null;
  const mx = xs.reduce((s, v) => s + v, 0) / xs.length, my = ys.reduce((s, v) => s + v, 0) / ys.length;
  let sxy = 0, sxx = 0, syy = 0;
  for (let i = 0; i < xs.length; i++) {
    const dx = xs[i] - mx, dy = ys[i] - my;
    sxy += dx * dy; sxx += dx * dx; syy += dy * dy;
  }
  return sxx > 0 && syy > 0 ? sxy / Math.sqrt(sxx * syy) : null;
}

/**
 * Correlation of a strategy's daily returns with its own benchmark's (the S&P 500, Bitcoin or
 * the dollar basket, from its result file), over the backtest days both have, from
 * returns.json. Near 1 means the strategy mostly tracks its benchmark; null if unknown.
 */
export function benchmarkCorrelation(id: string): number | null {
  if (!benchCorr) {
    benchCorr = new Map();
    const ret = loadReturns();
    for (const sid of Object.keys(ret.series)) {
      const bid = loadDetail(sid)?.backtest?.benchmark_id ?? loadIndex().benchmark_id;
      if (!bid || bid === sid || !ret.series[bid]) continue;
      const c = pearson(ret.series[sid], ret.series[bid]);
      if (c !== null) benchCorr.set(sid, c);
    }
  }
  return benchCorr.get(id) ?? null;
}

/** results/correlation.json, or null if missing. */
export function loadCorrelation(): Correlation | null {
  return readJson<Correlation>('correlation.json', false);
}

/** Rows of the correlation matrix per /data/correlation/<k>.json file. */
export const CORR_ROWS_PER_PART = 50;

/** How many /data/correlation/<k>.json files there are (0 without results/correlation.json). */
export function corrPartCount(): number {
  return Math.ceil((loadCorrelation()?.ids.length ?? 0) / CORR_ROWS_PER_PART);
}

// ------------------------------------------------------------------ small shared helpers

export const REBALANCE_LABEL: Record<string, string> = { D: 'Daily', W: 'Weekly', M: 'Monthly', I: 'Intraday' };
export const STATUS_LABEL: Record<string, string> = {
  active: 'active', not_replicable: 'not replicable', failed: 'failed', retired: 'retired',
};

/** Plain labels shown next to a strategy: status (if not active), origin, verification. */
export function strategyLabels(s: {
  status: string; origin: string; verified: boolean; is_benchmark: boolean;
  backtest?: { start?: string; start_note?: string | null } | null;
}): string[] {
  const out: string[] = [];
  if (s.is_benchmark) out.push('benchmark');
  if (s.status !== 'active') out.push(STATUS_LABEL[s.status] ?? s.status);
  if (s.backtest?.start_note && s.backtest.start) out.push(`from ${s.backtest.start.slice(0, 4)}`);
  if (s.origin === 'ai-generated') out.push('AI-generated');
  if (!s.is_benchmark) out.push(s.verified ? 'verified' : 'unverified');
  return out;
}

export const COPY_LABEL = { exact: 'Exact copy', close: 'Close copy', loose: 'Loose copy' } as const;

/**
 * How faithful a strategy is to its paper: exact = the authors' rule in full, on their market; close = in full, on
 * part of their market or with a small change the data force; loose = anything less, or not yet compared with the
 * whole paper. Null for benchmarks and entries without a backtest. A hand-written entry counts as exact if graded so.
 */
export function copyOf(meta: Meta | null | undefined): keyof typeof COPY_LABEL | null {
  if (!meta || meta.is_benchmark || meta.status !== 'active') return null;
  const { confidence, compared } = meta.replication;
  if (confidence === 'high' && (compared || meta.origin === 'hand-coded')) return 'exact';
  return confidence === 'medium' && compared ? 'close' : 'loose';
}

/** "Moskowitz, Ooi & Pedersen" style short author list. */
export function shortAuthors(authors: string[] | undefined | null): string {
  if (!authors || authors.length === 0) return '';
  const last = authors.map((a) => a.trim().split(/\s+/).pop() ?? a);
  if (last.length === 1) return last[0];
  if (last.length === 2) return `${last[0]} & ${last[1]}`;
  if (last.length === 3) return `${last[0]}, ${last[1]} & ${last[2]}`;
  return `${last[0]} et al.`;
}
