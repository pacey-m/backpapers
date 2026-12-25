# Momentum from Macro-Predicted Stock Returns (`macro-momentum-chordia-2002`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Momentum, Business Cycle, and Time‐varying Expected Returns (Tarun Chordia, Lakshmanan Shivakumar, 2002). https://doi.org/10.1111/1540-6261.00449
- Found by: openalex (`doi:10.2139/ssrn.243807`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea (ranking stocks on the return that lagged macro variables predict, the component the paper says drives momentum) can be tested on S&P 500 members with free market-based proxies for the macro variables. Only the abstract is available, so the details are assumptions and the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- The six non-stock tickers are columns in the same price frame: exclude them from ranking and give them zero weight.
- Month-ends are the last session of each calendar month in the history index; the current decision date is t for the newest cohort. The five earlier cohorts use the previous five month-ends.
- A cohort needs 386 sessions of stock prices up to its month-end (s-5 = t-390 for the oldest of 78 observations, so 391 price rows). Use exactly the 79 points t, t-5, ..., t-390, which give 78 returns. The oldest predictor values need a further 252 sessions of index data.
- Forward-fill the signal series (^TNX, ^IRX, ^GSPC, ^SP500TR, HYG, IEF) over missing days before computing predictors. Do not forward-fill stock prices for the eligibility test.
- The predictor matrix is the same for all stocks, so solve one least-squares problem with many right-hand sides (numpy.linalg.lstsq). Standardising predictors is optional and does not change the forecasts.
- ^TNX and ^IRX are quoted in percent; units do not affect the forecast.
- Decile size is floor(number of eligible stocks / 10). Break ties by ticker name. Skip a cohort with fewer than 50 eligible stocks. If no cohort is available, hold nothing.
- After dropping non-members and re-equal-weighting each cohort, average across the available cohorts and net long and short positions in the same stock.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macro-momentum-chordia-2002 --match yes` (or `--match no --note "..."`)
