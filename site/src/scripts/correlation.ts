/**
 * Correlations page: draws the heatmap on a canvas from /data/correlation/<k>.json (50 rows a
 * file) and shows the pair under the pointer. Blue = positive (opacity |corr|), grey = negative.
 */

interface Names { ids: string[]; names: string[]; bench: boolean[] }

const BLUE = [31, 58, 147];
const GREY = [0, 0, 0];

function colour(v: number | null): string {
  if (v === null) return '#fff';
  const a = Math.min(Math.abs(v) / 100, 1);
  const [rgb, alpha] = v >= 0 ? [BLUE, a] : [GREY, a * 0.45];
  return `rgb(${rgb.map((c) => Math.round(255 + (c - 255) * alpha)).join(',')})`;
}

export async function initCorrelation(base: string, rowsPerPart: number, parts: number): Promise<void> {
  const canvas = document.getElementById('heat') as HTMLCanvasElement | null;
  const info = document.getElementById('heat-info');
  const status = document.getElementById('heat-status');
  const meta = document.getElementById('heat-names');
  if (!canvas || !info || !meta) return;
  const { ids, names }: Names = JSON.parse(meta.textContent ?? '{}');
  const n = ids.length;
  const cell = Math.max(1, Math.floor(900 / n));
  canvas.width = canvas.height = n * cell;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const rows: (number | null)[][] = [];

  for (let k = 0; k < parts; k++) {
    if (status) status.textContent = `Loading ${Math.min((k + 1) * rowsPerPart, n)} of ${n} rows…`;
    const part: (number | null)[][] = await (await fetch(`${base}/data/correlation/${k}.json`)).json();
    part.forEach((row, r) => {
      const i = k * rowsPerPart + r;
      rows[i] = row;
      row.forEach((v, j) => {
        ctx.fillStyle = colour(v);
        ctx.fillRect(j * cell, i * cell, cell, cell);
      });
    });
  }
  if (status) status.textContent = '';

  canvas.addEventListener('mousemove', (e) => {
    const box = canvas.getBoundingClientRect();
    const i = Math.floor(((e.clientY - box.top) / box.height) * n);
    const j = Math.floor(((e.clientX - box.left) / box.width) * n);
    const v = rows[i]?.[j];
    if (v === undefined) return;
    info.textContent = `${i + 1}. ${names[i]}  vs  ${j + 1}. ${names[j]}: ${v === null ? 'no overlap' : (v / 100).toFixed(2)}`;
  });
  canvas.addEventListener('click', (e) => {
    const box = canvas.getBoundingClientRect();
    const i = Math.floor(((e.clientY - box.top) / box.height) * n);
    if (ids[i]) window.location.href = `${base}/strategies/${ids[i]}/`;
  });
}
