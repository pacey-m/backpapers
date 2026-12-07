# OLS Stock Ranking with Long-Only Mean-Variance Portfolio (`ols-rank-mvo-bursa-zubir-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Linear Stock Rankings Survive Execution in a Thin Market: Forecasting, Selection, and Net Performance on Bursa Malaysia* (Ahmad Shauqi Mohamad Zubir, Wan Nurul Nisrin binti Wan Mohd Zamani, 2026). https://doi.org/10.1111/ajfs.70068
- Found by: openalex (`doi:10.1111/ajfs.70068`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/ajfs.70068)
- Model: claude-opus-5-5
- Decision: replicate. The core idea can be tested with daily prices: rank stocks by a linear (OLS) return forecast, then build a long-only mean-variance portfolio from the top-ranked names. Bursa Malaysia stocks and the paper's predictors are unavailable, so the test runs on point-in-time S&P 500 members with price-only features, as a low-confidence proxy built from the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly decision dates:
- Treat the last session of each month in the history window as a month-end date.
- Training uses the 12 most recent prior month-end dates whose 21-session forward return is fully observed at the current date. Use the actual session offsets: the forward return runs from close at that date to the close 21 sessions later.

Training data:
- For past dates, use that date's membership if the engine exposes it. Otherwise use the stocks present in the current price frame that have data at that date, and note the approximation.
- Drop rows with any NaN feature or target.

Rebalance logic:
- If fewer than 6 training months or fewer than 50 eligible stocks are available, return equal weights over the top-ranked available stocks, or no change if no model can be fit.
- Stocks with NaN in the 126-day covariance window are dropped from selection before taking the top 50.

Capped-simplex projection:
- Find tau such that sum(clip(v - tau, 0, 0.10)) = 1, using bisection with 100 iterations.
- Keep everything deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ols-rank-mvo-bursa-zubir-2026 --match yes` (or `--match no --note "..."`)
