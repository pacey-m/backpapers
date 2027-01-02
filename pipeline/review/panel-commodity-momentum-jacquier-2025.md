# Pooled Panel Regression on Commodity Momentum Sharpe Signals (`panel-commodity-momentum-jacquier-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: In-Sample and Out-of-Sample Sharpe Ratios for Linear Predictive Models (Antoine Jacquier, Johannes Muhle-Karbe, Joseph Mulligan, 2025). https://arxiv.org/abs/2501.03938
- Found by: arxiv (`arxiv:2501.03938#pooled-panel-regression-on-commodity-momentum-signals`); text used: full text (https://arxiv.org/pdf/2501.03938), read in memory, references and proofs removed (5,925 characters)
- One of several strategies in this paper: Pooled panel regression on commodity momentum signals: In Section 5, each commodity's 5-day, 1-year and 5-year Sharpe-ratio signals are given one common coefficient per signal across all markets (3 parameters in total), and the forecasts are traded daily as a mean-variance long-short portfolio of commodity futures. The authors report a higher out-of-sample Sharpe ratio for it than for the full regression.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 5 forms a panel-regression mean-variance portfolio on commodity futures and reports its in-sample and out-of-sample Sharpe ratios on real data, and its signals need only daily prices. With 3 pooled own-asset coefficients instead of the full cross-asset regression, it is a materially different model from the entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.5, annual return: None, annual vol: None
- Where: Section 5 text (real-data comparison of the panel and full regressions): out-of-sample Sharpe ratio of the panel portfolio 0.5, against 0.7 in sample, on 12 commodity futures. The out-of-sample period is not stated.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, p. 15); our own choice: Which 8 of the 12 markets can be traded, the stand-in contracts, and the daily decision at the close.
- Rule 2: found in the paper (Section 5, p. 15)
- Rule 3: found in the paper (Section 5, p. 15); our own choice: Mean over standard deviation of daily returns, windows of 5, 252 and 1260 sessions, and zero for a zero standard deviation.
- Rule 4: found in the paper (Section 5, p. 15); our own choice: Standardising on the data up to the decision date.
- Rule 5: found in the paper (Section 5, p. 16); our own choice: No intercept.
- Rule 6: found in the paper (Section 5.1, p. 17); our own choice: Daily refit on an expanding window with a minimum of 252 sessions.
- Rule 7: found in the paper (Section 2, p. 4); our own choice: Estimating the residual covariance as the sample covariance over the same window.
- Rule 8: our own choice: The whole rule: scaling to an average gross exposure of 1 and capping it at 2.

## Notes from extraction to coding
Order of work at each decision date t:
1. Build returns from all price history given. Forward-fill isolated missing prices, which gives a zero return (our choice).
2. Compute the three rolling signals per future. Use rolling mean / rolling std with ddof=1. Treat a std of zero or below about 1e-12 as a signal of 0, not NaN. A window with fewer than h returns is NaN.
3. Keep the sessions up to t where all 24 signals exist. Standardise each series with its mean and std (ddof=1) over these sessions, including t.
4. The training pairs are (z_u, r_{u+1}) with u <= t-1. If there are fewer than 252 sessions of pairs, return all-zero weights.
5. Stack all pairs over the 8 futures into an N x 3 matrix X and vector y, and solve beta with np.linalg.lstsq.
6. Residuals form a T x 8 matrix E = R_next - Z @ beta. Sigma = np.cov(E, rowvar=False). Solve with np.linalg.solve, or pinv if singular.
7. raw_u = Sigma^-1 (Z_u @ beta) for every u in the window and for t. c = 1 / mean(sum(abs(raw_u))). w = c * raw_t. If sum(abs(w)) > 2, multiply by 2 / sum(abs(w)). If the mean gross is zero or not finite, hold cash.
The window is expanding, so request all available history. The minimum needed is 1513 sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review panel-commodity-momentum-jacquier-2025 --match yes` (or `--match no --note "..."`)
