# Shorting a Commodity in Its Weakest Calendar Month (`commodity-weak-month-short-kosch-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Seasonal Trading in Commodity Futures: Evidence from Regression and Singular Spectrum Signals (Ralph Kosch, Robin Forsberg, 2026). https://arxiv.org/abs/2609.12227
- Found by: arxiv (`arxiv:2609.12227#commodity-month-of-year-regression-short-side`); text used: full text (https://arxiv.org/html/2609.12227), read in memory, references and proofs removed (6,466 characters)
- One of several strategies in this paper: Commodity month-of-year regression, short side: Same 15 commodity futures and 120-month dummy regression on monthly returns (first open to last close), monthly: short the single market with the most negative coefficient for the coming calendar month among those with p-value of 0.10 or lower, otherwise cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a short-side month-of-year regression rule on 15 commodity futures, and all 15 markets and the signal are available. It trades the opposite tail with the opposite sign from a long-side rule, so it is not a parameter copy of another entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.018, annual return: None, annual vol: None
- Where: Table 2, DVR, Short, Classical: historical out-of-sample path January 2016 to December 2024, net of costs (cumulative return -19.94%, max drawdown -49.4%). The average across 500 bootstrap paths in Table 5 is a Sharpe of -0.084.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1.1, Commodities); our own choice: CME futures tickers, front contract in place of the paper's delivery-avoidance contract
- Rule 2: found in the paper (Section 2.1.1, Commodities)
- Rule 3: found in the paper (Section 2.2, Empirical design); our own choice: Excluding markets with fewer than 120 months
- Rule 4: found in the paper (Section 2.2, Dummy-variable regression, Eq. (1))
- Rule 5: found in the paper (Section 2.2, Dummy-variable regression); our own choice: Normal reference distribution and no small-sample correction
- Rule 6: found in the paper (Section 2.2, Dummy-variable regression)
- Rule 7: found in the paper (Section 3.1, Portfolio formation)
- Rule 8: found in the paper (Section 3.1, Portfolio formation)
- Rule 9: found in the paper (Section 3.2, Return aggregation)

## Notes from extraction to coding
Monthly returns: group each market's daily data by calendar month; r = ln(last close / first open). With back-adjusted prices, if needed, compute it equivalently as (first day's close / first day's open) times the chain of close-to-close returns after that day. If the first open is missing or not positive, use the previous month's last close instead. Drop a market's first month of data if its first price falls after the 7th calendar day. The decision date is the last session of the month, so that month counts as complete and is the 120th observation.

The coming month m has 10 dummy observations in the window. With X = [1, D] and residuals e: S = sum_t e_t^2 x_t x_t' + sum_{l=1..3} (1 - l/4) * sum_t e_t e_{t-l} (x_t x_{t-l}' + x_{t-l} x_t'); V = (X'X)^-1 S (X'X)^-1; t = beta / sqrt(V[1,1]); p = math.erfc(abs(t) / sqrt(2)). Skip a market if V[1,1] is not positive or any return in its window is missing.

Break an exact tie in beta by universe order. Return all zeros when no market qualifies. Before any market has 120 months there is no position, and the backtest should start at the first decision where at least one market has a full window. Re-send the -1.0 target every month so the notional resets.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: CJ=F is priced only from 2015-01-02: with lookback 2500 the backtest could start only 2024-12-10, leaving 2.0 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-weak-month-short-kosch-2026 --match yes` (or `--match no --note "..."`)
