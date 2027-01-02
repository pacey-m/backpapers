# Regression-Weighted Moving-Average Momentum in S&P 500 Stocks (`tsmom-duan-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Performance of Time-series Momentum Strategy: US Evidence (Siyao Duan, 2023). https://doi.org/10.54254/2754-1169/35/20231722
- Found by: openalex (`doi:10.54254/2754-1169/35/20231722`); text used: full text (https://aemps.ewaoa.com/article/view/5936.pdf), read in memory, references and proofs removed (1,837 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms a long-short portfolio of S&P 500 stocks from a per-stock regression forecast on a moving average of past returns, and reports its performance, so the signal can be built from our data. It is a loose copy: positions start one day after the forecast day (the index universe trades on daily closes only), the ten-year training period cannot be matched and several details that matter are left open.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.254, annual return: None, annual vol: None
- Where: Table 3 (p. 49), test data after 2010, transaction cost rate 0.001: the regression model with N = 24. The same model without costs has a test Sharpe of 0.439 (Table 1, p. 48).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Data Description); our own choice: Point-in-time membership and simple returns from adjusted closes.
- Rule 2: found in the paper (Section 2.2, The Regression Model); our own choice: Daily decisions, the fill at the next session's close (one day later than the forecast day, forced by the engine) and the January 2024 start.
- Rule 3: found in the paper (Section 2.2, The Regression Model); our own choice: Using a single simple moving average (not exponential or several factors) and requiring all 24 returns.
- Rule 4: found in the paper (Section 2.2, The Regression Model); our own choice: The training window 2016-2023 and the minimum of 250 pairs.
- Rule 5: found in the paper (Section 2.2, The Regression Model); our own choice: Using the per-stock residual variance with n minus 2 degrees of freedom.
- Rule 6: found in the paper (Section 2.3, Portfolio Evaluation)
- Rule 7: our own choice: The whole scaling rule, including 100% gross exposure and cash when nothing is eligible.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules train the regression on only 2016–2017. The paper trains on ten years (2000–2009). Data from 2016 allow a much longer window while still leaving three years of backtest. Train on 2016–2023 (about eight years), keep the coefficients fixed, and trade from January 2024. (the paper: "The training set is set before January 1, 2010, and the test set afterwards.")

## Notes from extraction to coding
Use daily rebalancing with the SP500 universe; do not use intraday bars. Keep the regression target at day s+1 (do not shift it to s+2 to match the fill delay); the engine applies the delay by itself. The training window is fixed at 2016-01-01 to 2023-12-31 and must be available at every later decision, so request all history so far (or enough to reach January 2016 through the last decision). Set the minimum history so that the first decision is the last session of 2023 (2016-2023 is about 2,012 NYSE sessions). The backtest must start in January 2024, not run in cash from 2018. Fit only on rows dated on or before 2023-12-31; both the factor day s and the target day s+1 must be in the window. Compute returns without forward-filling missing prices. The first factor value needs 24 returns, so the first training pairs fall in early 2016. Fit each column independently, dropping NaN pairs (this can be vectorised). Skip a stock if its factor variance or residual variance is zero or non-finite. Estimate from a stock's own price history even if it was not an index member during the training years, as long as the history is supplied. Each call returns a full set of target weights, and names that leave the index go to zero. Do not add caps on single-stock weights.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 is priced only from 2016-01-04: with lookback 2012 the backtest could start only 2024-01-03, leaving 3.0 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsmom-duan-2023 --match yes` (or `--match no --note "..."`)
