# Off-Season Return Reversal in S&P 500 Stocks (Months 13 to 23) (`offseason-reversal-heston-2008`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Seasonality in the cross-section of stock returns☆ (Steve Heston, Ronnie Sadka, 2008). https://doi.org/10.1016/j.jfineco.2007.02.003
- Found by: openalex (`doi:10.1016/j.jfineco.2007.02.003#off-season-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Off-season reversal: Monthly, on S&P 500 members, average each stock's monthly returns from 13 to 23 months back, leaving out the annual same-month lags. Buy the bottom decile and short the top decile, equal-weighted (a short-history version of the paper's off-season long-term reversal).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The off-season reversal signal needs only past monthly stock returns, so it can be computed for point-in-time S&P 500 members. It is a long-short reversal signal built on months outside the annual lags, so it differs from a same-month seasonality entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample the closes to calendar-month last values (without forward-filling across whole missing months) and use the last 24 month-end rows, where the current month is t. Use rows t-23 to t-12 (12 prices, 11 returns) and require all 12 to be non-missing. The first decision, at the end of December 2017, needs the January 2016 month-end, so about 500 sessions of history are enough. Do not require more. Break ties deterministically, for example by a stable sort on ticker name. If n is 0, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review offseason-reversal-heston-2008 --match yes` (or `--match no --note "..."`)
