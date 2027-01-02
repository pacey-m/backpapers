# One-Day Autocorrelation (AR(1)) Sign Rule on NVIDIA and JPMorgan (`ar1-autocorr-sign-mandal-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels (Sohom Mandal, 2026). https://arxiv.org/abs/2611.40394
- Found by: arxiv (`arxiv:2611.40394#ar-1-forecast-sign-rule`); text used: full text (https://arxiv.org/html/2611.40394), read in memory, references and proofs removed (2,219 characters)
- One of several strategies in this paper: AR(1) forecast sign rule: Each day, go long or short NVDA and JPM by the sign of a next-day return forecast from a first-order autoregression on each stock's daily returns, with parameters fitted on expanding training windows (NVDA from December 2016, JPM from September 2018). It rests only on one-day return autocorrelation and trades far more often than the ridge rule.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state a long/short rule on the sign of the AR(1) forecast and report its results per stock (Table 6), and it needs only prices for NVDA and JPM. Its signal is one-day return autocorrelation alone, which is distinct from the multi-feature ridge forecast and changes position far more often.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.5, Evaluation); our own choice: Combining the two stocks in equal 50% slices.
- Rule 2: found in the paper (Section 4.1, Targets and Features); our own choice: Deciding one minute before the close and using that price as today's close.
- Rule 3: found in the paper (Section 4.5, Evaluation); our own choice: Continuing the half-yearly refits before and after the paper's two folds.
- Rule 4: found in the paper (Section 4.4, Models (window start dates in Section 3)); our own choice: Applying the 20-session warm-up and three-row purge to the autoregression, inferred from Table 1 counts.
- Rule 5: found in the paper (Section 4.4, Models); our own choice: Ordinary least squares with an intercept as the estimator.
- Rule 6: found in the paper (Section 4.5, Evaluation); our own choice: Staying flat on an exactly zero forecast.
- Rule 7: found in the paper (Section 4.4, Models); our own choice: The first fit dates for each stock (December 2017 for NVDA, June 2019 for JPM).

## Notes from extraction to coding
The function can be stateless. On each decision, find the training end date from the calendar half-year of the next session (the last session of the preceding June or December), cut the close history there, and refit. Next-session dates must come from the calendar only, never from future prices. A simple test is that a decision on the last session of June or December belongs to the new half-year.

The fit never uses the current day's price, because the last three rows are purged. Only the forecast input r_t uses the price at close-1.

Request all history since 2016-12-01. Count the 20-session warm-up from the window start (JPM's window starts 2018-09-17, so earlier JPM data are not used in the fit).

Sanity checks on row counts: NVDA with a window ending 2019-06-28 has 624 rows and JPM has 174. NVDA with a window ending December 2017 has about 249 rows.

Returns must be split-adjusted. NVDA split 4-for-1 (effective 2021-07-20) and 10-for-1 (effective 2024-06-10). If the intraday history is unadjusted, correct those two returns.

If a stock has no price at decision time, return no change for that day.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ar1-autocorr-sign-mandal-2026 --match yes` (or `--match no --note "..."`)
