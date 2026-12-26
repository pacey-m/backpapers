# Covariance-Ensemble Minimum-Variance Stocks, Market-Hedged (`covensemble-douzi-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Do Covariance Ensembles Help Carbon-Capped Portfolios? Evidence from US Large-Capitalisation Stocks (Mouhab Douzi, 2026). https://doi.org/10.2139/ssrn.7808819
- Found by: ssrn (`doi:10.2139/ssrn.7808819`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The covariance-ensemble minimum-variance portfolio can be built from daily prices of S&P 500 members. The carbon cap needs emissions data and is left out; the abstract says it barely changes volatility.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Exclude the SPY column from the stock matrix even if it appears among the columns. Drop stocks with any missing close in the last 253 sessions or with zero return variance.

Solve the quadratic programme with numpy only, using a deterministic method such as FISTA (accelerated projected gradient). Use step size 1/L, where L is twice the largest eigenvalue of Sigma. Project onto the capped simplex {0 <= w <= 0.05, sum w = 1} by bisection on the shift. Start from equal weights and iterate until the largest weight change is below 1e-7, with at most about 5000 iterations.

For the clustering, keep a distance matrix and update it by size-weighted averages after each merge (Lance-Williams), breaking ties by the lowest index after sorting tickers alphabetically. A singleton cluster has no within-cluster correlations.

Use the same divisor (252) in all estimators. The Ledoit-Wolf intensity is b2/d2: d2 = ||S - mu*I||_F^2, and b2 = min(d2, (1/T^2) * sum_t ||x_t x_t' - S||_F^2), computed efficiently from the row norms.

If fewer than 50 stocks qualify, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review covensemble-douzi-2026 --match yes` (or `--match no --note "..."`)
