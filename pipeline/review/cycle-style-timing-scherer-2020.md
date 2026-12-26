# Business-Cycle Long-Short Rotation Across US Equity Style ETFs (`cycle-style-timing-scherer-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Practical Applications of Business Cycle–Related Timing of Alternative Risk Premia Strategies (Bernd Scherer, Matthias Apel, 2020). https://doi.org/10.3905/jai.22.s3.027
- Found by: openalex (`doi:10.3905/jai.22.s3.027#business-cycle-timing-of-equity-style-etfs`); text used: abstract only (no open full text)
- One of several strategies in this paper: Business-cycle timing of equity style ETFs: The same market-based cycle phases used to rank US smart-beta and style ETFs (for example momentum, quality, minimum volatility, value, growth, size and dividend funds) by conditional Sharpe ratio, long the best and short the worst, rebalanced monthly. This removes most market direction, following the paper's smart-beta cross-check.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The cycle phases can be approximated with daily market prices and applied to liquid US style ETFs as a monthly long-short ranking. It trades different instruments from the alternative-risk-premia main entry, though only the abstract was available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the indicators and rolling z-scores on the full history passed in (rolling window 126 with min_periods=126; sample standard deviation). Take month-ends as the last row of each calendar month in that history; the current date is the latest month-end. The composite is valid only when all five z-scores exist. A phase needs valid C(k) and C(k-3). Days following the latest month-end do not exist at decision time, so there is no look-ahead: the last labelled interval ends today and carries the previous month-end's phase. Compute ETF returns without filling gaps before an ETF's first price. If an ETF has no valid conditional Sharpe (zero standard deviation or missing data), exclude it; if fewer than six ETFs are valid, return all zeros. Break ties by ticker order. Return weight 0 for all signal-only tickers. ^IRX and ^TNX are quoted in percent; the z-score makes units irrelevant.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cycle-style-timing-scherer-2020 --match yes` (or `--match no --note "..."`)
