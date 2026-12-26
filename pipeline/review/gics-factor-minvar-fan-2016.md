# Minimum-Variance Stock Portfolio with a Sector-Block Factor Covariance (`gics-factor-minvar-fan-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Incorporating Global Industrial Classification Standard Into Portfolio Allocation: A Simple Factor-Based Large Covariance Matrix Estimator With High-Frequency Data (Jianqing Fan, Alex Furger, Dacheng Xiu, 2016). https://doi.org/10.1080/07350015.2015.1052458
- Found by: openalex (`doi:10.1080/07350015.2015.1052458`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes an out-of-sample portfolio allocation using a sector-ETF factor model with sector block-diagonal residual covariance, which can be approximated with daily prices of S&P 500 members and sector ETFs. It is a risk-weighting scheme with no return signal, and the replication is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY and the sector ETFs are columns in the price frame; exclude them from the stock set. Members are the day's S&P 500 columns. Do not forward-fill missing prices to make a stock eligible. Also drop stocks with zero return variance.

Use sample covariances with the same ddof for factors and residuals. Use np.linalg.lstsq for the regressions, since the factors are highly collinear. Ties in sector assignment go to the first ETF in the listed order.

Optimiser (numpy only, deterministic): use FISTA on f(w) = w'Sigma w with step 1/(2*lambda_max(Sigma)). Start from equal weights and run at most about 3000 iterations, stopping when max|delta w| < 1e-7.

Projection of x onto {sum w = 1, sum|w| <= c}, with c = 1.6:
1. Compute w = x - (sum(x) - 1)/n. If sum|w| <= c, return it.
2. Otherwise return P - N. P is the Euclidean projection of x onto the simplex of total (c+1)/2 = 1.3, and N is the projection of -x onto the simplex of total (c-1)/2 = 0.3.

After convergence, set |w| < 1e-5 to zero. Do not renormalise in a way that breaks the gross limit. If fewer than 50 stocks are eligible, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gics-factor-minvar-fan-2016 --match yes` (or `--match no --note "..."`)
