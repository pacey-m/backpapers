# Ridge Next-Day Forecast Sign Rule on NVIDIA and JPMorgan (`ar1-sign-rule-mandal-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels (Sohom Mandal, 2026). https://arxiv.org/abs/2611.40394
- Found by: arxiv (`arxiv:2611.40394`); text used: full text (https://arxiv.org/html/2611.40394), read in memory, references and proofs removed (2,219 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's featured trading result is a long/short rule on the sign of ridge next-day forecasts. The technical-only version uses just price and volume data; only the penalty grid, cross-validation splits and exact feature formulas are left for us to fill in.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 6 gives technical-only ridge Sharpe ratios only per stock (NVDA 2.98, JPM -0.53; July 2019 to June 2020, 5 bp cost). No figure is given for the two stocks combined.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Timing); our own choice: Equal 50% weight per stock; bars cut at the decision time
- Rule 2: found in the paper (Section 4.1, Targets and Features); our own choice: Exact formulas for range, volatility and volume change
- Rule 3: found in the paper (Section 4.4, Models); our own choice: Penalty grid, 5 splits, squared-error score, scaler refit per split, unpenalised intercept
- Rule 4: found in the paper (Section 4.5, Evaluation); our own choice: Half-yearly refits outside the paper's two folds; start date of early JPM fits
- Rule 5: found in the paper (Section 4.4, Models); our own choice: 20-session warm-up inferred from the training counts in Table 1
- Rule 6: found in the paper (Section 4.5, Evaluation); our own choice: Flat on an exactly zero forecast
- Rule 7: found in the paper (Section 4.1, Targets and Features); our own choice: Decision one minute before the close, filled at the close

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade AR(1) forecasts. The paper's featured trading result is the ridge sign rule, and technical-only ridge is computable from daily OHLCV and SPY. Use ridge on its ten price features, standardized on training rows, with penalty chosen by time-series cross-validation (grid our choice), long/short by forecast sign. (the paper: "A long/short rule on the ridge forecasts earns a large return for NVDA")

## Notes from extraction to coding
Decision time is "close-1" (one minute before an early close on half days). Aggregate intraday bars into one OHLCV row per session, cutting every session at the same point relative to its close. Prices and volume must be split-adjusted (NVDA split in 2021 and 2024); if the bars are not, adjust before computing returns and volume changes, or the features will be badly wrong. The fold boundary depends on the current date: for January-June of year Y the window ends at the last session of Y-1, and for July-December at the last session of June Y. Refit deterministically from that end date (no state needed; caching per fold is fine). If the history cap cuts off the start of the window, use the oldest available data up to the same end date and take every row with complete features; apply the 20-session skip from the true window start only when that start is visible. Request as long a history as the engine allows. Use contiguous, equal-sized validation blocks for the 5 splits, as in scikit-learn's TimeSeriesSplit; on a tie take the larger alpha. Solve ridge in closed form with numpy on standardised features and a centred target. A feature with zero standard deviation is set to 0. If there are fewer than 60 training rows, stay flat in that stock. Return 'no change' when neither stock's target weight differs from the current position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ar1-sign-rule-mandal-2026 --match yes` (or `--match no --note "..."`)
