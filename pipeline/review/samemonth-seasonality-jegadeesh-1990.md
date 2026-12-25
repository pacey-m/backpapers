# Twelve-Month Lag Stock Seasonality (Long-Short Deciles) (`samemonth-seasonality-jegadeesh-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Evidence of Predictable Behavior of Security Returns (Narasimhan Jegadeesh, 1990). https://doi.org/10.1111/j.1540-6261.1990.tb05110.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1990.tb05110.x#twelve-month-lag-stock-seasonality`); text used: abstract only (no open full text)
- One of several strategies in this paper: Twelve-month lag stock seasonality: Each month, rank S&P 500 members by their return in the same calendar month one year earlier (the month 12 months before the one about to be held). Go long the top decile and short the bottom decile, equal-weighted, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is each stock's own return in one past calendar month, which needs only daily prices and the point-in-time S&P 500 universe. It is a different signal from the paper's one-month reversal, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available row of each calendar month in the price window; the decision date is the last row of month m. With month-end rows indexed so that [-1] is m, m-11 is [-12] and m-12 is [-13], so at least 13 month-ends are needed; otherwise hold nothing. Do not forward-fill across missing data to make a stock eligible. Guard against floating-point error pushing gross exposure above 2 (for example, scale each leg by 0.999999). The first decision works as usual, because about 13 months of history exist before 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review samemonth-seasonality-jegadeesh-1990 --match yes` (or `--match no --note "..."`)
