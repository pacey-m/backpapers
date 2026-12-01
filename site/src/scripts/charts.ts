/**
 * Chart.js helpers shared by every page (client-side only).
 *
 * Design rules (CLAUDE.md): strategy = blue #1f3a93, benchmark = black/grey, no animation,
 * no points, thin lines, category x-axis with date labels (no date adapter needed).
 *
 * Pages embed chart data as <script type="application/json" data-chart="...">, and call
 * lineChart(canvas, spec). See components/LineChart.astro for the usual wiring.
 */
import {
  Chart, LineController, LineElement, PointElement, LinearScale, LogarithmicScale,
  CategoryScale, Tooltip, Legend, Filler,
} from 'chart.js';
import { pct, num } from '../lib/format';
import { BLUE, INK, GREY, RULE } from '../lib/colors';

Chart.register(LineController, LineElement, PointElement, LinearScale, LogarithmicScale, CategoryScale, Tooltip, Legend, Filler);
export { BLUE, INK, GREY };

Chart.defaults.font.family = "'Source Serif 4', Georgia, serif";
Chart.defaults.font.size = 13;
Chart.defaults.color = INK;
Chart.defaults.animation = false;

export interface LineSpec {
  labels: string[];
  series: { label: string; values: (number | null)[]; color?: string; dash?: number[]; fill?: boolean }[];
  /** 'pct' formats ticks/tooltips as percentages, 'growth' as growth of $1, 'num' plain. */
  format?: 'pct' | 'growth' | 'num';
  log?: boolean;
  /** Optional dashed vertical rule at the first label on or after `at` (e.g. the start of out-of-sample). */
  marker?: { at: string; label: string } | null;
}

/** Plugin drawing LineSpec.marker: a thin dashed black rule with a small label, no fills or shadows. */
function markerPlugin(marker: LineSpec['marker']) {
  return {
    id: 'bpMarker',
    afterDatasetsDraw(chart: Chart) {
      if (!marker) return;
      const labels = (chart.data.labels ?? []) as string[];
      const i = labels.findIndex((l) => l >= marker.at);
      if (i < 0) return;
      const x = chart.scales.x.getPixelForValue(i);
      const { top, bottom, left, right } = chart.chartArea;
      const ctx = chart.ctx;
      ctx.save();
      ctx.strokeStyle = INK;
      ctx.lineWidth = 1;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(x, top);
      ctx.lineTo(x, bottom);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = INK;
      ctx.font = "12px 'Source Serif 4', Georgia, serif";
      const w = ctx.measureText(marker.label).width;
      const tx = x + 6 + w > right ? Math.max(left, x - 6 - w) : x + 6;
      ctx.fillText(marker.label, tx, top + 12);
      ctx.restore();
    },
  };
}

/** Draw (or redraw) a line chart in `canvas`. Returns the Chart instance. */
export function lineChart(canvas: HTMLCanvasElement, spec: LineSpec): Chart {
  const existing = Chart.getChart(canvas);
  if (existing) existing.destroy();
  const fmt = (v: number) =>
    spec.format === 'pct' ? pct(v, 0) : spec.format === 'growth' ? num(v, 2) : num(v, 2);
  const tipFmt = (v: number) => (spec.format === 'pct' ? pct(v, 1) : num(v, 3));
  // About one date label per 120px so labels never collide on phones.
  const width = canvas.parentElement?.clientWidth ?? 800;
  const xTicks = Math.max(3, Math.min(8, Math.floor(width / 120)));
  return new Chart(canvas, {
    type: 'line',
    plugins: spec.marker ? [markerPlugin(spec.marker)] : [],
    data: {
      labels: spec.labels,
      datasets: spec.series.map((s, i) => ({
        label: s.label,
        data: s.values,
        borderColor: s.color ?? (i === 0 ? BLUE : INK),
        backgroundColor: s.fill ? 'rgba(31, 58, 147, 0.12)' : 'transparent',
        fill: s.fill ? 'origin' : false,
        borderWidth: i === 0 ? 2 : 1.25,
        borderDash: s.dash ?? [],
        pointRadius: 0,
        pointHoverRadius: 3,
        spanGaps: false,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: {
          display: spec.series.length > 1,
          position: 'top',
          align: 'start',
          labels: { boxWidth: 18, boxHeight: 2, padding: 14 },
        },
        tooltip: {
          backgroundColor: '#ffffff',
          titleColor: INK,
          bodyColor: INK,
          borderColor: INK,
          borderWidth: 1,
          cornerRadius: 0,
          displayColors: true,
          boxWidth: 10,
          boxHeight: 2,
          callbacks: {
            label: (ctx) => `${ctx.dataset.label}: ${ctx.parsed.y === null ? '—' : tipFmt(ctx.parsed.y)}`,
          },
        },
      },
      scales: {
        x: {
          type: 'category',
          grid: { display: false },
          border: { color: INK },
          ticks: { autoSkip: true, autoSkipPadding: 16, maxTicksLimit: xTicks, maxRotation: 0, color: GREY },
        },
        y: {
          type: spec.log ? 'logarithmic' : 'linear',
          grid: { color: RULE },
          border: { display: false },
          ticks: { color: GREY, maxTicksLimit: 7, callback: (v) => fmt(Number(v)) },
        },
      },
    },
  });
}

/** Parse the JSON embedded in <script type="application/json" id="...">. */
export function readJsonScript<T>(id: string): T | null {
  const el = document.getElementById(id);
  if (!el || !el.textContent) return null;
  return JSON.parse(el.textContent) as T;
}
