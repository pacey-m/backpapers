# Hourly S&P 500 to Bitcoin Lead-Lag (`sp500-crypto-leadlag-yousaf-2021`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: LINKAGES BETWEEN STOCK AND CRYPTOCURRENCY MARKETS DURING THE COVID-19 OUTBREAK: AN INTRADAY ANALYSIS (Imran Yousaf, Shoaib Ali, 2021). https://doi.org/10.1142/s0217590821470019
- Found by: openalex (`doi:10.1142/s0217590821470019`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract reports that S&P 500 returns lead Bitcoin, Ethereum and Litecoin returns on hourly data, which can be traded as an intraday lead-lag rule. The engine cannot mix crypto pairs with stocks, so a US-listed Bitcoin ETF stands in for the coins.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Decision times are "10:30", "11:30", "12:30", "13:30", "14:30", "15:30" and "close-1".
- With 60-minute bars anchored at 09:30, the first bar's signal is close/open - 1 of today's first SPY bar. Later signals are close/previous close - 1 of consecutive bars on the same day.
- Check that the close-1 call really returns zero weight on half days, and that regular decision times after an early close are not used.
- Before BITO has data, stay flat. No warm-up is needed beyond the current day.
- Re-submit the target weight at each decision time. An unchanged sign should not create meaningful turnover.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: BITO: no intraday prices at 2017-12-28 11:30, inside the first decision's lookback; BITO: no trades on 956 session(s), first 2018-01-02

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500-crypto-leadlag-yousaf-2021 --match yes` (or `--match no --note "..."`)
