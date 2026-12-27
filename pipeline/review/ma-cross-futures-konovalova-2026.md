# 20/50-Day Moving-Average Crossover on Non-Currency Futures (`ma-cross-futures-konovalova-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75#moving-average-crossover-on-non-currency-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Moving-average crossover on non-currency futures: Apply the 20/50-day moving-average crossover, long or short and checked daily, to ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F and LE=F with equal notional weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A 20/50-day moving-average crossover needs only daily settlement prices, which the engine has for all nine futures. It applies the technical rule to equity-index, Treasury, energy, metal, grain and livestock markets rather than currencies, so its returns should differ from a forex version.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each market's averages on its own non-missing closes (drop NaNs per column before taking the last 20 and 50). Compare the direction (-1, 0, +1) with the sign of the currently held weight, treating no position as 0; return 'no change' only if all nine match. At the first decision the holdings are empty, so any non-zero direction triggers a full set of weights. Treat the averages as equal only on exact equality.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-cross-futures-konovalova-2026 --match yes` (or `--match no --note "..."`)
