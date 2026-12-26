# Annual Shrinkage Max-Sharpe Portfolio across Ten Futures Markets (`maxsharpe-futures-shetty-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Mean -Variance Optimization of NSE Large Cap Portfolios-A Seven Cycle Out -of-Sample Test against Nifty 50 TRI (2019-2026) (Sumanth Shetty, 2026). https://doi.org/10.2139/ssrn.7682542
- Found by: ssrn (`doi:10.2139/ssrn.7682542#annual-shrinkage-max-sharpe-across-futures-asset-classes`); text used: abstract only (no open full text)
- One of several strategies in this paper: Annual shrinkage max-Sharpe across futures asset classes: Apply the same annual long-only max-Sharpe optimisation (half-shrunk means, Ledoit-Wolf covariance, 1% floor, 25% cap, three-year window) to ten futures from different asset classes: ES=F, NQ=F, ZN=F, ZB=F, GC=F, CL=F, HG=F, ZC=F, 6E=F and 6J=F. Weights are formed once a year and checked monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The annual shrinkage max-Sharpe rule needs only daily returns, so it can be run on the ten listed CME futures. It differs from the main entry in instruments and asset classes, although the abstract alone leaves several details to assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Formation-date test: the current decision date is in March (month-end call with rebalance M). If no position is held and the date is not in March, truncate the history at the last session of the most recent March before estimating; if the truncated history has fewer than 500 complete returns, hold nothing.

Returns are computed from the back-adjusted series with pct_change and no forward filling across missing values; drop rows with any NaN, then take the last 690.

Ledoit-Wolf: X = demeaned T x N returns, S = X'X/T, m = trace(S)/N, d2 = ||S - m I||_F^2, b2 = min(d2, (1/T^2) * sum_t ||x_t x_t' - S||_F^2), Sigma = (b2/d2) * m I + (1 - b2/d2) * S.

Optimiser (numpy only, deterministic): projected gradient ascent starting at equal weights, with a backtracking step size, on the Sharpe ratio. Project onto {sum w = 1, 0.01 <= w <= 0.25} by bisection on a shift tau in clip(v - tau, 0.01, 0.25). The Sharpe ratio is quasi-concave where the expected return is positive, so start from the feasible portfolio with the highest expected return if equal weights have a non-positive one. That highest-return portfolio (fill the best assets to 0.25, others at 0.01) also tells whether the minimum-variance fallback applies. Scaling mu and Sigma (for example annualising) helps the step size and does not change the solution.

Return 'no change' on non-formation months; do not re-send the target weights, which would rebalance the drifted positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review maxsharpe-futures-shetty-2026 --match yes` (or `--match no --note "..."`)
