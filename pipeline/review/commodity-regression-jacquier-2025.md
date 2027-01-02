# Commodity Futures Forecasts from a Full Regression on Momentum Sharpe Signals (`commodity-regression-jacquier-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: In-Sample and Out-of-Sample Sharpe Ratios for Linear Predictive Models (Antoine Jacquier, Johannes Muhle-Karbe, Joseph Mulligan, 2025). https://arxiv.org/abs/2501.03938
- Found by: arxiv (`arxiv:2501.03938`); text used: full text (https://arxiv.org/pdf/2501.03938), read in memory, references and proofs removed (5,925 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 5 forms a daily Markowitz portfolio from a linear regression on momentum-style Sharpe-ratio signals in commodity futures and reports its out-of-sample Sharpe ratio on real data. The signals can be computed from our futures data, but four of the 12 markets are missing and the real-data estimation scheme is not stated, so this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.3, annual return: None, annual vol: None
- Where: Section 5, text before 5.1: out-of-sample Sharpe ratio of the full (not panel) regression model on the real commodity data, 12 markets (in-sample 3.6). The split dates and cost treatment are not stated there.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, Predicting Commodity Futures); our own choice: The set of 8 stand-in futures replacing the paper's 12 commodities.
- Rule 2: found in the paper (Section 5); our own choice: Mean over sample standard deviation, with windows of 5, 252 and 1260 sessions.
- Rule 3: found in the paper (Section 5); our own choice: Standardisation over the training sample of each fit.
- Rule 4: found in the paper (Section 5); our own choice: Ordinary least squares rather than ridge; 25 regressors because we have 8 markets.
- Rule 5: found in the paper (Section 5.1); our own choice: Monthly walk-forward refit, rolling 2520-pair window and 756-pair minimum.
- Rule 6: found in the paper (Section E, Estimated Covariance); our own choice: Daily rebalancing at the next close.
- Rule 7: our own choice: Constant scaling to an average gross exposure of 1 and a cap of 2.

## Notes from extraction to coding
Rebalance D. Request all history available (expanding). The model needs up to 1260 + 2520 returns plus the days of the current month.

Returns: r_t = P_t / P_{t-1} - 1 per market. If a market has no price on a session, forward-fill the price (return 0). Start the common sample where all 8 markets have prices.

Signals: s_t holds the mean/std(ddof=1) of r over windows of 5, 252 and 1260 returns ending at t, for all 8 markets (24 columns). A zero standard deviation (possible in the 5-day window) gives a signal of 0. s_t is defined only once 1260 returns exist.

Fit date F: the last session in the history whose calendar month is earlier than the decision date's month. This holds also when the decision date is itself a month-end, so the code stays stateless. Training pairs are (s_t, r_{t+1}) with t+1 <= F. Keep the last 2520. With fewer than 756, return all-zero weights.

Standardise with the training rows' mean and std(ddof=1); a zero std gives a column of 0. Solve the OLS with np.linalg.lstsq on X = [1, Z], with all 8 markets as targets, giving B of shape 25x8.

Residual covariance: Sigma = E'E / (n - 25). The scale constant makes the exact divisor irrelevant. Use np.linalg.solve, or pinv if Sigma is singular.

Raw positions: w_t = Sigma^-1 (B' x_t). Compute them for every training x_t, set c = 1 / mean(sum(|w_t|)), and return c * w for today's x. If sum(|weights|) > 2, multiply by 2 / sum.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-regression-jacquier-2025 --match yes` (or `--match no --note "..."`)
