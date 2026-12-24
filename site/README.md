# Backpapers website (`site/`)

Static Astro site. It only **reads** engine output (`../results/*.json`, format in
[`docs/RESULTS_FORMAT.md`](../docs/RESULTS_FORMAT.md)) at build time and writes plain HTML to `dist/`.
No UI framework, no Tailwind: Astro components, one stylesheet, small vanilla scripts, Chart.js.

## Commands (run inside `site/`)

| Command | What it does |
|---|---|
| `npm install` | first time only |
| `npm run dev` / `npm run build` | dev server (http://localhost:4321) / static build, using `../results` |
| `npm run dev:fixtures` / `npm run build:fixtures` | same, using the synthetic data in `fixtures/results` |
| `npm run preview` | serve the last build from `dist/` |
| `npm run fixtures` | regenerate `fixtures/results` (`scripts/make-fixtures.mjs`) |

Set `RESULTS_DIR` to build from any other folder (relative paths resolve against `site/`).
The build fails with a clear message if `index.json` is missing.

## Layout

```
src/lib/data.ts        types for every results file + loaders (the only code that reads results)
src/lib/format.ts      pct / num / signed / bps; U+2212 minus; null -> em dash
src/lib/cite.ts        plain-text citation and BibTeX from meta.paper
src/lib/colors.ts      the site's colours (also CSS variables in global.css)
src/styles/global.css  the only stylesheet; design rules at the top
src/layouts/Base.astro header, nav, footer, fonts
src/components/        LineChart (Chart.js figure), StatsTable, MonthlyGrid
src/scripts/charts.ts  Chart.js setup shared by all charts (client side)
src/scripts/portfolio.ts  portfolio builder maths (client side)
src/pages/
  index.astro              library table: filter + sort in the browser via data-* attributes, 100 rows at a time
  strategies/[id].astro    one page per row of index.json
  correlations.astro       groups of similar strategies + a heatmap, loaded when opened
  portfolio.astro          builder; fetches /data/index.json and, for the strategies given a weight, their files of /data/returns/ (10 strategies each) and /data/index.json
  methodology.astro        prose; numeric settings come from index.json "config"
  data/*.json.ts           static copies of index.json and returns.json (split: data/returns/) for client pages
  robots.txt.ts, sitemap.xml.ts   for search engines (address: `site` in astro.config.mjs)
  404.astro
scripts/make-fixtures.mjs  deterministic synthetic results (2018-2019) from the real meta.json files
scripts/with-fixtures.mjs  runs astro with RESULTS_DIR=fixtures/results (cross-platform)
fixtures/results/          generated fixtures (`npm run fixtures`), not committed
```

## Rules

- Design (from the owner): serif (Source Serif 4; IBM Plex Mono for numbers and code), black, white and one
  blue `#1f3a93`. No rounded corners, gradients, shadows or animations. Light mode only.
  Tables scroll inside `.table-wrap`; nothing may scroll the page sideways at 375px.
- Every field in the results can be `null`; every page must still render. Rebuild with fixtures after
  changing a page, since they include the awkward cases (not replicable, benchmarks, live rows, nulls).
- When `docs/RESULTS_FORMAT.md` changes, update the types in `src/lib/data.ts` and `scripts/make-fixtures.mjs`.
- Fixture numbers are fake and a few meta fields are overridden on purpose (see `FIXTURE_OVERRIDES`).
  Never deploy a fixtures build.

## Checking the layout

Headless Edge screenshots (Windows); Edge will not render narrower than about 500px, so check
phone width with a page that holds the site in a 390px-wide `<iframe>`:

```
npm run build:fixtures; npx astro preview --port 4322
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=5000 --screenshot=$env:TEMP\shot.png --window-size=1280,1800 http://localhost:4322/
```
