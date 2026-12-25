# Price Delay Premium in Stocks (Long Slow Reactors, Short Fast Reactors) (`price-delay-hou-2005`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Market Frictions, Price Delay, and the Cross-Section of Expected Returns (Kewei Hou, Tobias J. Moskowitz, 2005). https://doi.org/10.1093/rfs/hhi023
- Found by: openalex (`doi:10.1093/rfs/hhi023`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The price delay signal needs only weekly stock and market returns, so it can be tested on point-in-time S&P 500 members with SPY as the market. Only the abstract was available, so the construction follows the widely documented version of the paper's measure, and large caps make it a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY may also arrive as a column next to the index members; use it only as the market series and leave it out of the ranking and weights. Request enough history for the worst case (a May month-end, where F is 11 months back and 57 weekly closes precede it): about 560 sessions is sufficient. The first formation used in the backtest is June 2017. Determine F from the dates in the history: the latest month-end session in June at or before the decision date (the current date counts if it is a June rebalance). A Wednesday holiday takes the previous session's close. Do not forward-fill missing stock prices across more than that week; a stock with any missing weekly close among its 53 is ineligible. Break ties in D by ticker name so the result is deterministic. The regressions can be solved for all stocks at once with numpy.linalg.lstsq on a shared design matrix.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-delay-hou-2005 --match yes` (or `--match no --note "..."`)
