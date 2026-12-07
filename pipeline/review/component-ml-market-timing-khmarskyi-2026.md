# Component-Based Forecast Combination for Market Timing (`component-ml-market-timing-khmarskyi-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Component-Based Machine Learning Forecasting of the Market Risk Premium (Valentyn Khmarskyi, 2026). https://doi.org/10.2139/ssrn.7687839
- Found by: ssrn (`doi:10.2139/ssrn.7687839`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core idea is to forecast components of the market separately and combine the forecasts to time the market. A loose price-only proxy can be tested: S&P sector ETFs stand in for the characteristic clusters, and ridge regressions on lagged-return features stand in for the ML models. Only the abstract is available and the clustering and predictors are proxied, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end series by grouping the daily index by calendar month and taking the last session. A training row at month-end t needs month-end t-3 and the 21 daily returns before t (for the features) and month-end t+1 <= the current date (for the target). The current month-end is used only for prediction, never as a training row. If a feature has zero standard deviation in the training sample, set its standardised value to 0. Use numpy's linalg.solve for the closed-form ridge, (X'X + lambda*I)^-1 X'y, on standardised X and demeaned y; then forecast = y_mean + x_std_current @ b. If SPY's variance is zero or NaN, use weight 1. Return weight 0 for all sector ETFs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review component-ml-market-timing-khmarskyi-2026 --match yes` (or `--match no --note "..."`)
