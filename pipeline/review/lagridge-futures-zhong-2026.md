# Pooled Lagged-Return Ridge Forecast across Futures (`lagridge-futures-zhong-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Cross-Bond Panel Learning for Next-Day Price Forecasting of Chinese Convertible Bonds: A Reality Check (Derun Zhong, Guolian Wang, Shiqing Wang, Hongjie Feng, 2026). https://arxiv.org/abs/2610.33453
- Found by: arxiv (`arxiv:2610.33453#pooled-lagged-return-ridge-on-futures`); text used: arXiv HTML (https://arxiv.org/html/2610.33453), references and proofs removed (3,374 characters)
- One of several strategies in this paper: Pooled lagged-return ridge on futures: The same daily pooled ridge forecast from 1, 2, 3, 5, 10 and 20-session returns (volatility-scaled), trading long or short by forecast sign across futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F and 6J=F, rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The pooled ridge forecast needs only daily futures returns. Applying it across equity, Treasury, energy, metal, grain, livestock and currency futures gives a test on markets unrelated to the paper's Chinese convertible bonds.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Build returns, sigma, features and targets as date-by-market frames from the price window, then stack the valid (date, market) rows.
- The training dates are the last 500 index positions ending at t-2 (fewer if the history is shorter). A date counts towards the 250 minimum if at least one market has a complete row. Drop any row with a NaN or infinite value or a non-positive sigma.
- Solve the ridge in closed form: with Z the standardised features and y_c = y - mean(y), beta = solve(Z'Z + 10*I, Z'y_c) and intercept = mean(y). Use the population or sample standard deviation consistently; if a feature's standard deviation is zero, set its standardised value to 0.
- Always return the full target weights each day, not 'no change'.
- Returns across a non-positive price (possible around April 2020 in CL=F) should be treated as missing if they are not finite; clipping handles other extremes in the features and targets. For sigma, require all 60 returns to be finite.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lagridge-futures-zhong-2026 --match yes` (or `--match no --note "..."`)
