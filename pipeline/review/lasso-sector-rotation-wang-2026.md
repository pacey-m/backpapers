# LASSO-Forecast Long-Short Sector Rotation (`lasso-sector-rotation-wang-2026`)

- Outcome: **published** on 2026-12-03 (AI-generated, unverified)
- Paper: Sector Return Predictability Revisited: Machine Learning, Traditional Time Series Models and the Fragility of Out-of-Sample Evidence (Kechun Wang, 2026). https://doi.org/10.54254/2754-1169/2026.ab39593
- Found by: openalex (`doi:10.54254/2754-1169/2026.ab39593`); text used: open-access PDF (https://aemps.ewapub.com/article/view/39593.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper's economic test is a monthly long-short rotation across SPDR sector ETFs, ranked by a LASSO forecast built only from daily sector prices (lagged returns, absolute returns, market return, realized volatility, cross-sector returns). All of this can be computed from Yahoo adjusted closes with a numpy coordinate-descent LASSO inside the engine's history window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.54, annual return: 0.0642, annual vol: 0.1193
- Where: Table 7 (sector-rotation backtest, 22-day rebalancing, 22 periods, 2024-2025), LASSO row. Sharpe and return are net of 10 bps costs; volatility is the gross figure. The gross Sharpe is 0.62.

## Notes from extraction to coding
Coordinate descent: initialise beta = 0 and set the intercept to mean(y). Iterate up to 1000 sweeps or until the maximum absolute change in beta is below 1e-6. Soft-threshold update: beta_j = S(x_j'(resid + x_j*beta_j)/n, alpha) / (x_j'x_j/n); with standardised features the denominator is about 1. Re-centre the intercept as mean(y - X beta) after each sweep. If a feature's training standard deviation is 0, set that feature to 0. Drop any rows with NaNs from the warm-up periods (lags and the 21-day volatility). Break forecast ties by ticker order. Keep everything deterministic.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: XLRE: first price 2015-10-08, but warm-up needs prices from 2015-03-23

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lasso-sector-rotation-wang-2026 --match yes` (or `--match no --note "..."`)
