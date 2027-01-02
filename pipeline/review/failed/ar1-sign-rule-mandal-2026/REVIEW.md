# Ridge Next-Day Forecast Sign Rule on NVIDIA and JPMorgan (`ar1-sign-rule-mandal-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels (Sohom Mandal, 2026). https://arxiv.org/abs/2611.40394
- Found by: arxiv (`arxiv:2611.40394`); text used: full text (https://arxiv.org/html/2611.40394), read in memory, references and proofs removed (2,219 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper trades the sign of its next-day forecasts long or short on NVDA and JPM. Its ridge version without sentiment uses only daily prices and volume, so it can be built; the sentiment version needs news headlines we do not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Timing, Prices); our own choice: Deciding one minute before the close and filling at the close.
- Rule 2: found in the paper (Section 4.1, Targets and Features); our own choice: Exact formulas for range, open-to-close return, volume change and the volatility estimator.
- Rule 3: found in the paper (Section 3, Data and Timing, Coverage limits); our own choice: A separate model per stock.
- Rule 4: found in the paper (Section 4.5, Evaluation); our own choice: Continuing the half-year refit schedule outside the paper's two test windows.
- Rule 5: found in the paper (Section 4.4, Models)
- Rule 6: found in the paper (Section 4.4, Models); our own choice: Number of splits, penalty grid, selection by mean squared error and an unpenalised intercept.
- Rule 7: found in the paper (Section 4.5, Evaluation); our own choice: No position when the forecast is exactly zero.
- Rule 8: our own choice: Half of the capital in each stock, with JPM's half in cash before its first model; the paper reports each stock on its own.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules train JPM from 1 December 2016. Section 3 starts JPM's experiments on 17 September 2018, including the technical-only ridge (174 training rows in the first fold). Nothing forces the change. JPM training should start 17 September 2018, NVDA's stays at December 2016, and JPM trading begins once enough rows exist. (the paper: "17 September 2018 to 10 June 2020 for JPM")

## Notes from extraction to coding
Use the intraday option with one bar per day and a single decision time, close-1. Historical rows use complete past sessions; today's row uses the partial bar available at close-1. Make sure prices are split- and dividend-adjusted (NVDA split in 2021 and 2024). Volume should be split-consistent too, otherwise the log volume change on a split day is spurious.

Refit cutoff: the last session before 1 January or 1 July of the decision date's half-year. The first decisions in 2018 use the cutoff at the end of 2017 (NVDA only). JPM returns weight 0 for any cutoff before June 2019. Compute the fit only from data up to the cutoff, so it is deterministic and can be cached by (ticker, cutoff). With sessions indexed so that the cutoff is T, the last training row is T-3 and its target ends at T-2.

Cut each stock's price history to its start date (NVDA 2016-12-01, JPM 2018-09-17) before computing features, including the returns, the 20-day volatility and the volume change. Drop rows with zero or missing volume or non-finite features.

Row-count check against the paper's Table 1: NVDA should have 624 training rows at the June 2019 cutoff and 752 at the December 2019 cutoff; JPM should have 174 and 302.

Cross-validation: with n training rows in time order, set the test size to n // 6. Split k = 1..5 validates on a consecutive block of that size, the five blocks ending at row n, and trains on all rows before the block. Standardise within each split using that split's training rows. Average the five MSEs and break ties in favour of the larger penalty. Ridge objective: sum of squared errors plus alpha times the sum of squared coefficients. A constant feature gets a standard deviation of 1.

Return the target weights at every decision (+0.5, -0.5 or 0 for NVDA and JPM, 0 for SPY).

The paper's Table 6 gives per-stock results for Ridge (technical), July 2019 to June 2020 at 5 bp: NVDA Sharpe 2.98 with 9 trades, JPM Sharpe -0.53 with 11 trades. These are useful as a sanity check only; there is no figure for the combined portfolio.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ar1-sign-rule-mandal-2026 --match yes` (or `--match no --note "..."`)
