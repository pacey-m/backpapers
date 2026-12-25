# 18-Month Cross-Sectional Contrarian in S&P 500 Stocks (`long-contrarian-conrad-1998`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Anatomy of Trading Strategies (Jennifer S. Conrad, Gautam Kaul, 1998). https://doi.org/10.1093/rfs/11.3.489
- Found by: openalex (`doi:10.1093/rfs/11.3.489#long-horizon-contrarian-in-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Long-horizon contrarian in stocks: On S&P 500 members, rebalanced monthly: weight each stock by minus its past 18-month return relative to the cross-sectional average (long losers, short winners), held in overlapping 18-month cohorts as far as the price history allows.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The 18-month weighted contrarian rule needs only past prices of individual stocks, so it can be run on point-in-time S&P 500 members. Its long horizon and reversal signal set it apart from a medium-horizon momentum entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Get month-ends as the last row of each calendar month in the price window; the decision date is the current month-end m. Do not forward-fill missing prices across month-ends; a NaN at any of the three required dates (decision date, cohort start, cohort end) makes the stock ineligible for that cohort. Because raw weights are demeaned, dividing by half the sum of absolute raw weights gives +1 long and -1 short; skip the cohort if that sum is zero. Average over the number of cohorts actually used, not over 18. If floating-point error could push gross exposure above 2, multiply the final weights by 0.99999. Return 0 for any current member with no weight so old positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review long-contrarian-conrad-1998 --match yes` (or `--match no --note "..."`)
