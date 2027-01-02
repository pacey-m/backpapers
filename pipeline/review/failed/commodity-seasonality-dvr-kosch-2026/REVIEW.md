# Commodity Month-of-Year Regression, Best Single Future (Long) (`commodity-seasonality-dvr-kosch-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Seasonal Trading in Commodity Futures: Evidence from Regression and Singular Spectrum Signals (Ralph Kosch, Robin Forsberg, 2026). https://arxiv.org/abs/2609.12227
- Found by: arxiv (`arxiv:2609.12227`); text used: full text (https://arxiv.org/html/2609.12227), read in memory, references and proofs removed (6,466 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests monthly Top-1 portfolios on 15 commodity futures, and all 15 markets are available as CME futures. I describe the first model it defines in full, the classical dummy-variable regression, on the long side.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.245, annual return: None, annual vol: None
- Where: Table 2: DVR, long, classical, observed historical path January 2016 to December 2024, net of costs (cumulative return 0.2966, max drawdown -0.308). The average over 500 bootstrap paths in Table 3 is a lower 0.095.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1.1); our own choice: CME tickers standing in for the paper's contract histories
- Rule 2: found in the paper (Section 2.1.1); our own choice: fallback when the open or close is missing on the first or last session
- Rule 3: found in the paper (Section 2.2, Empirical design); our own choice: excluding markets with fewer than 120 monthly returns
- Rule 4: found in the paper (Section 2.2, Dummy-variable regression)
- Rule 5: found in the paper (Section 2.2, Dummy-variable regression); our own choice: normal distribution for the p-value and no small-sample correction
- Rule 6: found in the paper (Section 2.2, Dummy-variable regression)
- Rule 7: found in the paper (Section 3.1); our own choice: tie-break by universe order
- Rule 8: found in the paper (Section 3.1)
- Rule 9: found in the paper (Section 3.2)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules compute estimation returns from month-end close to month-end close, calling this our choice. Section 2.1.1 specifies first trading day's open to last trading day's close within each month. Daily opens are available, so each monthly log return should be ln(last close / first open) of that month. (the paper: "measured from the first trading day’s open to the last trading day’s close")

## Notes from extraction to coding
Build monthly returns from the daily open and close frames: for each calendar month, the first valid open and the last valid close of the same back-adjusted series. Do not use the previous month-end close. The decision date is the last session of month t, so month t counts as complete, and 120 monthly returns need 120 months of data. If the first month in the data is only partly covered, drop it. Use price ratios only, never price levels. Skip a market if any month in its window is missing or if last close / first open is not positive. m = (month of decision date % 12) + 1. Regression: X = [1, D]. Residuals e_t, u_t = x_t * e_t. S = sum u_t u_t' + sum over l = 1..3 of (1 - l/4) * sum_t (u_t u_{t-l}' + u_{t-l} u_t'). V = (X'X)^-1 S (X'X)^-1. se = sqrt(V[1,1]). p = math.erfc(abs(beta/se) / math.sqrt(2)). If se is zero or not finite, treat the market as not eligible. Always return a full weight vector each month (all zeros when nothing is eligible), never 'no change'. Before any market has 120 returns the strategy is in cash, and the backtest should start at the first date with enough history.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: CJ=F is priced only from 2015-01-02: with lookback 2545 the backtest could start only 2025-02-18, leaving 1.9 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-seasonality-dvr-kosch-2026 --match yes` (or `--match no --note "..."`)
