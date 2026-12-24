/**
 * Portfolio builder (client-side), used by src/pages/portfolio.astro.
 *
 * Model: a fixed-weight mix rebalanced every day. On each date
 *   r_p = sum_i w_i * r_i + (1 - sum_i w_i) * rf
 * so unallocated weight earns the cash rate rf (zero by default, see engine/config.py
 * RISK_FREE_TICKER; weight above 100% borrows at it).
 * Only dates where rf, the benchmark and every selected series are non-null are used.
 * Each strategy's returns are already net of its own trading costs; the daily rebalancing
 * between strategies is assumed free.
 */
import { lineChart } from './charts';
import { pct, num, DASH } from '../lib/format';
import { BLUE, INK } from '../lib/colors';

interface Returns { dates: string[]; rf: (number | null)[]; series: Record<string, (number | null)[]> }
interface ReturnsIndex { dates: string[]; rf: (number | null)[]; shards: string[][] }

/**
 * results/returns.json, served in pieces: /data/returns/index.json (dates, which file holds which
 * strategy) and /data/returns/<k>.json. `need(ids)` loads the files of `ids` that are not here yet.
 */
async function openReturns(base: string) {
  const get = (name: string | number) => fetch(`${base}/data/returns/${name}.json`).then((r) => {
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
  });
  const head: ReturnsIndex = await get('index');
  const ret: Returns = { dates: head.dates, rf: head.rf, series: {} };
  const shardOf = new Map<string, number>();
  head.shards.forEach((ids, k) => ids.forEach((id) => shardOf.set(id, k)));
  const asked = new Map<number, Promise<void>>();
  function load(k: number): Promise<void> {
    let p = asked.get(k);
    if (!p) {
      p = get(k).then((part: { series: Returns['series'] }) => { Object.assign(ret.series, part.series); })
        .catch((e) => { asked.delete(k); throw e; });      // a failed download may be tried again
      asked.set(k, p);
    }
    return p;
  }
  return {
    ret,
    has: (id: string) => shardOf.has(id),
    need: (ids: string[]) => Promise.all([...new Set(ids.filter((id) => shardOf.has(id)).map((id) => shardOf.get(id)!))].map(load)),
  };
}
interface IndexFile { benchmark_id: string; strategies: { id: string; name: string; is_benchmark: boolean; status: string }[] }

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

function mean(a: number[]) { return a.reduce((s, x) => s + x, 0) / a.length; }
function std(a: number[]) {
  if (a.length < 2) return NaN;
  const m = mean(a);
  return Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / (a.length - 1));
}
function corr(a: number[], b: number[]) {
  if (a.length < 3) return NaN;
  const ma = mean(a), mb = mean(b);
  let ab = 0, aa = 0, bb = 0;
  for (let i = 0; i < a.length; i++) { ab += (a[i] - ma) * (b[i] - mb); aa += (a[i] - ma) ** 2; bb += (b[i] - mb) ** 2; }
  return ab / Math.sqrt(aa * bb);
}

/** Calendar years between two "YYYY-MM-DD" dates: days / 365.25, as in engine/metrics.py. */
function yearsBetween(first: string, last: string) {
  return (Date.parse(last) - Date.parse(first)) / (365.25 * 86_400_000);
}

/**
 * CAGR, volatility, Sharpe (vs rf), max drawdown and the growth-of-$1 curve.
 * `dates` are the dates of `r`; CAGR uses calendar years so that a 100% weight in one
 * strategy reproduces the CAGR on its strategy page exactly.
 */
function summarise(r: number[], rf: number[], dates: string[]) {
  const curve: number[] = [];
  let v = 1, peak = 1, mdd = 0;
  for (const x of r) { v *= 1 + x; curve.push(v); peak = Math.max(peak, v); mdd = Math.min(mdd, v / peak - 1); }
  const ex = r.map((x, i) => x - rf[i]);
  const years = dates.length > 1 ? yearsBetween(dates[0], dates[dates.length - 1]) : 0;
  return {
    curve,
    cagr: years > 0 && v > 0 ? v ** (1 / years) - 1 : NaN,
    vol: std(r) * Math.sqrt(252),
    sharpe: (mean(ex) / std(ex)) * Math.sqrt(252),
    mdd,
  };
}

export async function initPortfolio(base: string) {
  const status = $('pf-status');
  let data: Awaited<ReturnType<typeof openReturns>>, idx: IndexFile;
  try {
    [data, idx] = await Promise.all([
      openReturns(base),
      fetch(`${base}/data/index.json`).then((r) => r.json()),
    ]);
  } catch {
    status.textContent = 'Could not load return data.';
    return;
  }
  const { ret } = data;
  const names = new Map(idx.strategies.map((s) => [s.id, s.name]));
  const benchId = idx.benchmark_id;
  const benchName = (names.get(benchId) ?? 'Benchmark').replace(/\s*\(Benchmark\)\s*$/, '');
  const all = Array.from(document.querySelectorAll<HTMLInputElement>('input[data-id]'));
  const inputs = all.filter((el) => data.has(el.dataset.id!));
  all.forEach((el) => { if (!data.has(el.dataset.id!)) el.closest('tr')!.remove(); });
  // Annualised volatility, from the table (the strategy pages' figure).
  const ownVol = new Map(inputs.map((el) =>
    [el.dataset.id!, Number(el.closest('tr')!.querySelector<HTMLElement>('[data-vol]')?.dataset.v || NaN)]));

  $<HTMLInputElement>('pf-find').addEventListener('input', (e) => {
    const q = (e.target as HTMLInputElement).value.trim().toLowerCase();
    for (const el of inputs) {
      const row = el.closest('tr')!;
      row.hidden = !!q && weightOf(el) === 0 && !(names.get(el.dataset.id!) ?? '').toLowerCase().includes(q);
    }
  });

  // Weight as a fraction. Buttons store the exact weight in data-exact so that six
  // rounded 16.7% inputs still add up to exactly 100%; typing a new value overrides it.
  const weightOf = (el: HTMLInputElement) => {
    if (el.dataset.exact && el.dataset.shown === el.value) return Number(el.dataset.exact);
    const v = parseFloat(el.value);
    return Number.isFinite(v) ? v / 100 : 0;
  };
  const selected = () => inputs.filter((el) => weightOf(el) !== 0);

  function setWeights(targets: HTMLInputElement[], w: Map<HTMLInputElement, number>) {
    for (const el of inputs) {
      const x = targets.includes(el) ? w.get(el) ?? 0 : 0;
      el.value = x ? (100 * x).toFixed(1) : '';
      el.dataset.exact = String(x);
      el.dataset.shown = el.value;
    }
    update();
  }
  $('pf-equal').addEventListener('click', () => {
    const t = selected();
    setWeights(t, new Map(t.map((el) => [el, 1 / t.length])));
  });
  $('pf-invvol').addEventListener('click', () => {
    const t = selected().filter((el) => (ownVol.get(el.dataset.id!) ?? 0) > 0);
    const inv = t.map((el) => 1 / ownVol.get(el.dataset.id!)!);
    const total = inv.reduce((s, x) => s + x, 0);
    setWeights(t, new Map(t.map((el, i) => [el, inv[i] / total])));
  });
  $('pf-clear').addEventListener('click', () => { inputs.forEach((el) => { el.value = ''; }); update(); });
  inputs.forEach((el) => el.addEventListener('input', update));

  const canvas = $<HTMLCanvasElement>('pf-chart');
  const out = (id: string, v: string) => { $(id).textContent = v; };

  let turn = 0;            // only the newest change may draw its result
  async function update() {
    const mine = ++turn;
    const sel = selected();
    const total = sel.reduce((s, el) => s + weightOf(el), 0);
    const cash = Math.abs(1 - total) < 1e-9 ? 0 : 1 - total;
    out('pf-total', `${pct(total)} allocated; ${pct(cash)} in cash${cash < 0 ? ' (borrowed)' : ''}.`);
    const corrBox = $('pf-corr');
    if (!sel.length) {
      status.textContent = 'Enter a weight for at least one strategy.';
      ['pf-cagr', 'pf-vol', 'pf-sharpe', 'pf-mdd', 'pf-beta', 'pf-period'].forEach((id) => out(id, DASH));
      Chart_clear();
      corrBox.innerHTML = '';
      return;
    }
    const ids = sel.map((el) => el.dataset.id!);
    const w = sel.map(weightOf);
    status.textContent = 'Loading returns...';
    try {
      await data.need([...ids, benchId]);
    } catch {
      if (mine === turn) status.textContent = 'Could not load return data. Change a weight to try again.';
      return;
    }
    if (mine !== turn) return;
    const bench = ret.series[benchId] ?? null;
    const rows: number[] = [];
    for (let t = 0; t < ret.dates.length; t++) {
      if (ret.rf[t] === null) continue;
      if (bench && bench[t] === null) continue;
      if (ids.every((id) => ret.series[id][t] !== null)) rows.push(t);
    }
    if (rows.length < 2) {
      status.textContent = 'The selected strategies have no dates in common.';
      Chart_clear();
      return;
    }
    status.textContent = '';
    const rf = rows.map((t) => ret.rf[t] as number);
    const pr = rows.map((t, k) => ids.reduce((s, id, i) => s + w[i] * (ret.series[id][t] as number), 0) + (1 - total) * rf[k]);
    const labels = rows.map((t) => ret.dates[t]);
    const p = summarise(pr, rf, labels);
    out('pf-cagr', pct(p.cagr));
    out('pf-vol', pct(p.vol));
    out('pf-sharpe', num(p.sharpe));
    out('pf-mdd', pct(p.mdd));
    out('pf-period', `${ret.dates[rows[0]]} to ${ret.dates[rows[rows.length - 1]]}`);
    const series = [{ label: 'Portfolio', values: p.curve, color: BLUE }];
    if (bench) {
      const br = rows.map((t) => bench[t] as number);
      out('pf-beta', num(corr(pr, br)));
      series.push({ label: benchName, values: summarise(br, rf, labels).curve, color: INK });
    } else {
      out('pf-beta', DASH);
    }
    lineChart(canvas, { labels, series, format: 'growth' });

    // correlation mini-table of the selected strategies, on the same dates
    if (ids.length < 2) { corrBox.innerHTML = '<p class="muted small">Select two or more strategies to see their correlations.</p>'; return; }
    const cols = ids.map((id) => rows.map((t) => ret.series[id][t] as number));
    let html = '<div class="table-wrap"><table class="compact"><thead><tr><th></th>';
    ids.forEach((_, j) => { html += `<th class="n" title="${esc(names.get(ids[j]) ?? ids[j])}">${j + 1}</th>`; });
    html += '</tr></thead><tbody>';
    ids.forEach((id, i) => {
      html += `<tr><th scope="row"><span class="mono muted">${i + 1}.</span> ${esc(names.get(id) ?? id)}</th>`;
      ids.forEach((_, j) => { html += `<td class="n">${num(i === j ? 1 : corr(cols[i], cols[j]))}</td>`; });
      html += '</tr>';
    });
    html += '</tbody></table></div>';
    corrBox.innerHTML = html;
  }

  function Chart_clear() {
    lineChart(canvas, { labels: [], series: [{ label: 'Portfolio', values: [] }] });
  }
  function esc(s: string) {
    return s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
  }

  update();
}
