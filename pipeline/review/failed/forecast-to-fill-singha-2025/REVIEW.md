# Forecast-to-Fill Trend and Momentum Timing of Gold Futures (`forecast-to-fill-singha-2025`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Forecast-to-Fill: Benchmark-Neutral Alpha and Billion-Dollar Capacity in Gold Futures (2015-2025) (Mainak Singha, Jose Aguilera-Toste, Vinayak Lahiri, 2025). https://arxiv.org/abs/2511.08571
- Found by: arxiv (`arxiv:2511.08571`); text used: full text (https://arxiv.org/html/2511.08571), read in memory, references and proofs removed (2,649 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a long-or-flat trend and momentum rule on CME gold futures, and its signal can be computed from daily GC settlement, high and low data. Several settings that matter (the smoothing constant, the volatility decay and parts of the sizing floor) are missing or contradictory, so the copy is loose.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.28, annual return: None, annual vol: 0.0079
- Where: Table 4 (Section 13.1), T+1 fill row, net of the paper's costs, 2015-2025; this matches our next-close execution. The headline T+0 figure is Sharpe 2.88 with 0.91% volatility and 2.62% annual return (Section 8.1). Table 3 shows a Sharpe of about 0.94 at baseline costs, which contradicts both.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Methodological Clarifications, Traded instrument); our own choice: Engine's roll rule; long or flat follows Section 6.3.
- Rule 2: found in the paper (Section 1, contribution 2); our own choice: Using the latest monthly estimate where test slices overlap; cash until a full window exists.
- Rule 3: found in the paper (Section 3.2); our own choice: Smoothing constant of 19/21.
- Rule 4: found in the paper (Section 3.4)
- Rule 5: found in the paper (Section 6.3); our own choice: Re-entry from the session after an exit.
- Rule 6: found in the paper (Section 6.3); our own choice: Close-based stop checks and full close on a bearish regime.
- Rule 7: found in the paper (Section 2.4); our own choice: Decay of 19/21 for the 20-day EWMA.
- Rule 8: found in the paper (Section 4.2)
- Rule 9: found in the paper (Section 2.4); our own choice: Definition of the training return series, the 0.25 cut-off and applying the floor when the estimate is zero.
- Rule 10: found in the paper (Section 7.1)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules re-estimate training statistics only each January and July. The paper advances the walk-forward monthly (introduction and Methodological Clarifications), with overlapping 6-month test slices. Re-estimate slope mean/deviation, initial variance and Kelly moments at each month's start from the trailing 10 years, using the latest estimate. (the paper: "We repeat this process month by month and only report results")

## Notes from extraction to coding
Use the GC=F daily high, low and close.

Training window: the 120 calendar months before the current month (for January 2022: 2012-01-01 to 2021-12-31; for February 2022: 2012-02-01 to 2022-01-31). Require the data to start within the first two weeks of the first window. Do not require an exact row count. The statistics use only data before the month's first session and can be recomputed deterministically on every call from the date.

Run the EMA forward from the start of the history passed in. Start the variance recursion at the first day of the current training window with that window's variance of r, and run it forward to today.

For the Kelly series, days without 50 earlier sessions for momentum have s = 0.

The back-adjusted price level may change between calls, so do not store price levels. Take the entry price as the close on the position's entry date in the current history (the fill close), and take the highest close from that date to today. Count the 30 days in sessions from the entry date.

Between the decision to enter and the fill, keep the target weight; do not apply stops before an entry price exists. On an exit day return weight 0 and do not re-enter on the same decision.

Return the new target every day while long, since the weight is recomputed daily.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: GC=F is priced only from 2015-01-02: with lookback 2500 the backtest could start only 2024-12-10, leaving 2.0 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review forecast-to-fill-singha-2025 --match yes` (or `--match no --note "..."`)
