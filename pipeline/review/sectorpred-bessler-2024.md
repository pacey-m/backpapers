# Sector Return Forecasts in a Black-Litterman Portfolio (`sectorpred-bessler-2024`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Portfolio Optimization with Sector Return Prediction Models (Wolfgang Bessler, Dominik Wolff, 2024). https://doi.org/10.3390/jrfm17060254
- Found by: openalex (`doi:10.3390/jrfm17060254`); text used: open-access PDF (https://www.mdpi.com/1911-8074/17/6/254/pdf?version=1718886577), read in memory, references and proofs removed (13,966 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forecasts US sector returns and turns the forecasts into monthly Black-Litterman weights, which can be tested on sector ETFs. About half of its predictors can be built from free daily prices and yields, while the accounting, macroeconomic and volume variables must be dropped.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.1, annual return: 0.1692, annual vol: 0.1233
- Where: Table 8 (p. 22), TRF forecast, unconstrained Black-Litterman portfolio of six sectors, January 1989 to December 2013, before transaction costs.

## Notes from extraction to coding
Work on integer positions within the price window (t = last row). Forward-fill ^TNX and ^IRX; they are quoted in percent. Never trade the signal-only tickers (weight 0).

A training observation at s is valid if s >= 252 (positional index in the window) and s + 21 <= u. With 650 to 700 rows, the oldest reliability forecast (u = t-252) has about 25 to 35 observations. If any sector has fewer than 24 observations at any of the 13 forecast dates, return zero weights.

In pass 1 the regressor is the target and the dependent variable is the predictor. If var(target) or var(phi across predictors) is about zero, or var(F) is about zero, use the training mean of the target as the forecast. Use np.linalg.solve or pinv for the matrix inversions. The predictor matrix for all sessions can be computed once per call and reused across the 13 forecast dates.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sectorpred-bessler-2024 --match yes` (or `--match no --note "..."`)
