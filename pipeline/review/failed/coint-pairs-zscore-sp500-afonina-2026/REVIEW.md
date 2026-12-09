# Cointegrated Stock Pairs with Z-Score Entry, Exit and Stop-Loss (`coint-pairs-zscore-sp500-afonina-2026`)

- Outcome: **failed** on 2026-12-09 (AI-generated, unverified)
- Paper: Developing a Statistical Arbitrage Trading Strategy Based On Cointegrated Stock Pairs (Vera Afonina, Zakhar Pilshchikov, 2026). https://doi.org/10.2139/ssrn.7756859
- Found by: ssrn (`doi:10.2139/ssrn.7756859`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The strategy needs only daily prices: pairs are chosen with Engle-Granger cointegration and half-life filters, then traded on z-score entry, exit and stop thresholds. Moscow Exchange stocks are not available, so the test runs on the point-in-time S&P 500 members, with standard parameter choices taken from the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Distance pre-screen: build a matrix of normalised prices for the eligible stocks (N about 500, T = 500), then get pairwise squared distances through matrix products, using ||x||^2 + ||y||^2 - 2 x·y. Take the upper triangle and the 200 smallest values. Run the regressions with numpy least squares. The Dickey-Fuller t-statistic is b divided by its OLS standard error. Store the pair state between calls: legs, alpha, beta, mu, sd, position sign, stopped flag, and the index of the current trading period. Recompute the formation schedule from the session count since the first eligible date so that it is deterministic. On entry, set the two legs' weights. On exit or stop, set them to 0. Otherwise return no change for those legs. Close all positions on a formation date before applying the new pairs; the new pairs can open on that same date if their z already satisfies the entry rule. If a stock appears in two pairs across periods, the weights are simply replaced at formation.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 626 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review coint-pairs-zscore-sp500-afonina-2026 --match yes` (or `--match no --note "..."`)
