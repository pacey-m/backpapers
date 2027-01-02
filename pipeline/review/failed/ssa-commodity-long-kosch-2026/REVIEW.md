# Commodity Futures SSA Forecast, Top-1 Long (`ssa-commodity-long-kosch-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Seasonal Trading in Commodity Futures: Evidence from Regression and Singular Spectrum Signals (Ralph Kosch, Robin Forsberg, 2026). https://arxiv.org/abs/2609.12227
- Found by: arxiv (`arxiv:2609.12227#commodity-ssa-forecast-top-1-long`); text used: full text (https://arxiv.org/html/2609.12227), read in memory, references and proofs removed (6,466 characters)
- One of several strategies in this paper: Commodity SSA forecast, Top-1 long: Monthly, forecast each of the 15 commodity futures' next-month log return (first open to last close) by recurrent singular spectrum analysis (120-month window, embedding 36, first 12 components, raw returns) and hold long the one with the highest forecast, always invested.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a monthly Top-1 long portfolio ranked by recurrent SSA forecasts, and all 15 of its commodity markets are available as CME futures with daily opens and closes. It uses a different signal method from the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.014, annual return: None, annual vol: None
- Where: Table 2: SSA, long, classical (raw returns), historical out-of-sample path January 2016 to December 2024, net of costs (cumulative return -32.41%, maximum drawdown -60.5%). Table 3 gives a mean Sharpe of 0.131 for the same specification across 500 bootstrap paths.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1.1, Commodities)
- Rule 2: found in the paper (Section 2.1.1, Commodities); our own choice: Using the previous session's close when the first session has no valid open.
- Rule 3: found in the paper (Section 2.2, Empirical design); our own choice: Markets without a complete window are left out of the ranking.
- Rule 4: found in the paper (Section 2.2, Singular Spectrum Analysis)
- Rule 5: found in the paper (Section 2.2, Singular Spectrum Analysis); our own choice: The explicit standard recurrence formula and the handling of non-finite forecasts.
- Rule 6: found in the paper (Section 3.1, Portfolio formation)
- Rule 7: found in the paper (Section 3.1, Portfolio formation)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules build monthly log returns from month-end close to month-end close. The paper (2.1.1) measures each month from its first session's open to its last session's close. Daily futures opens are available, so compute each window return as log(last close / first open) on the same back-adjusted contract. (the paper: "measured from the first trading day’s open to the last trading day’s close")

## Notes from extraction to coding
Use all available daily history (at least 120 calendar months of it). Group sessions by calendar month. For each market and month, take the open of the month's first session and the last valid close of the month, both from the same back-adjusted series, and compute log(close / open). An open is valid if it is finite and positive; otherwise use the last valid close before that session. If there is no such close either, the month's return is missing. Do not compute close-to-close monthly returns.

The decision date is the month's last session, so the current month counts as complete. Use only price ratios, never price levels.

A market is eligible only if all 120 latest monthly returns are present and finite. If no market is eligible, return zero weights.

Use np.linalg.svd(X, full_matrices=False) with X[i, j] = x[i + j], shape 36 x 85. The rank-12 matrix is (U[:, :12] * s[:12]) @ Vt[:12]. Diagonal averaging: value n is the mean of all entries with i + j = n, for n = 0..119. The forecast is R @ recon[-35:], with R ordered oldest to newest to match the first 35 rows of U.

Treat v2 >= 1 - 1e-12 as ineligible. Break exact ties by the order of the instrument list.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: CJ=F is priced only from 2015-01-02: with lookback 2540 the backtest could start only 2025-02-10, leaving 1.9 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ssa-commodity-long-kosch-2026 --match yes` (or `--match no --note "..."`)
