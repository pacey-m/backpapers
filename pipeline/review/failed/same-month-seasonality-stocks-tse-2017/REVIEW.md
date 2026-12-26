# Same-Calendar-Month Seasonality in S&P 500 Stocks (`same-month-seasonality-stocks-tse-2017`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Return seasonality in the foreign exchange market (Yiuman Tse, 2017). https://doi.org/10.1080/13504851.2017.1290766
- Found by: openalex (`doi:10.1080/13504851.2017.1290766#same-calendar-month-seasonality-in-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Same-calendar-month seasonality in stocks: Each month-end, rank S&P 500 members by their return in the coming calendar month in the previous one to two years, then go long the top decile and short the bottom decile, equal-weighted and rebalanced monthly. This adapts the paper's stock-portfolio test, following Keloharju et al., to individual stocks.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The same-calendar-month signal needs only past monthly stock returns, which the S&P 500 point-in-time universe provides. It trades individual stocks cross-sectionally, so it is distinct from the currency-futures main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group the daily price frame by calendar (year, month) and take each column's last non-NaN close in each group. The row for the decision month is complete because decisions fall on its last session. Look up months by (year, month) label, not by row offset. If a label is not in the frame (for example December 2015), the two-year return is simply unavailable. When M is January, the prior month of each same-month return is December of the previous year. Do not forward-fill a missing month-end from an earlier month. Restrict to current members with a non-NaN close on the decision date. Sort by score descending with ticker ascending as the tie-break to pick longs, and by score ascending with ticker ascending to pick shorts. With at least 100 eligible names the two sets cannot overlap unless scores are massively tied; if they do, exclude longs from the short candidates.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 507 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review same-month-seasonality-stocks-tse-2017 --match yes` (or `--match no --note "..."`)
