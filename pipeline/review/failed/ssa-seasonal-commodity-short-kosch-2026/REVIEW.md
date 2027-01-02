# SSA Seasonal Forecast: Short the Weakest Commodity Future (`ssa-seasonal-commodity-short-kosch-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Seasonal Trading in Commodity Futures: Evidence from Regression and Singular Spectrum Signals (Ralph Kosch, Robin Forsberg, 2026). https://arxiv.org/abs/2609.12227
- Found by: arxiv (`arxiv:2609.12227#commodity-ssa-forecast-top-1-short`); text used: full text (https://arxiv.org/html/2609.12227), read in memory, references and proofs removed (6,466 characters)
- One of several strategies in this paper: Commodity SSA forecast, Top-1 short: Same recurrent SSA forecasts (120-month window of first-open-to-last-close returns, embedding 36, 12 components, raw returns) on the 15 commodity futures, monthly: short the one market with the lowest forecast, always invested.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test this short-side Top-1 portfolio on classical SSA forecasts, and all 15 of their commodities are available as CME futures. It holds the lowest-forecast market short, a separate position from a long SSA pick, so it is not a re-parameterised copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.119, annual return: None, annual vol: None
- Where: Table 2, SSA short, classical (raw-return) specification, observed historical path January 2016 to December 2024, net of 8.6 bps one-way costs (cumulative return -35.83%, maximum drawdown -0.799). Table 5 gives a mean Sharpe of 0.161 across 500 bootstrap paths.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction); our own choice: The mapping to CME futures roots.
- Rule 2: found in the paper (Section 2.1.1, Commodities); our own choice: Using the previous close when the open is missing.
- Rule 3: found in the paper (Section 2.2, Empirical design); our own choice: Waiting until all 15 markets have a full window.
- Rule 4: found in the paper (Section 2.2, Singular Spectrum Analysis)
- Rule 5: found in the paper (Section 2.2, Singular Spectrum Analysis); our own choice: The standard textbook recurrence formula, which the paper names but does not write out.
- Rule 6: found in the paper (Section 3.1, Portfolio formation)
- Rule 7: found in the paper (Section 3.2, Return aggregation)

## Notes from extraction to coding
Request enough history for 120 calendar months (about 2,530 sessions, or all history); do not shorten the window. Build monthly returns from the daily open and close of the back-adjusted series as ratios only. Treat an open that is NaN or not positive as missing. A month with no price at all for a market after its first price counts as a zero return (our choice). A market's first month of data counts only if it starts at the beginning of that calendar month. Use np.linalg.svd with full_matrices=False on the 36 x 85 matrix and keep the first 12 components. The sign of the singular vectors does not affect the reconstruction or R. If 1 - v2 is below 1e-8, treat the forecast as not finite. Break ties by universe order. The decision uses only data through the month-end close, and the month just ending is part of the window.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: CJ=F is priced only from 2015-01-02: with lookback 2520 the backtest could start only 2025-01-10, leaving 2.0 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ssa-seasonal-commodity-short-kosch-2026 --match yes` (or `--match no --note "..."`)
