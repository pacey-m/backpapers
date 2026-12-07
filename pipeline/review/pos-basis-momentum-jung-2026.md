# Long-Only Positive Basis Momentum in Commodities (ETF Curve Proxy) (`pos-basis-momentum-jung-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: The Asymmetry of Basis Momentum in Commodity Futures (Dennis Jung, Björn Uhl, 2026). https://doi.org/10.2139/ssrn.7688304
- Found by: ssrn (`doi:10.2139/ssrn.7688304`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core signal (12-month return of a front-month commodity position minus that of a deferred position, traded only when positive) can be roughly proxied with US commodity ETF pairs that hold different points of the futures curve. True first and second nearby contract prices are not available, so this is a loose, low-confidence proxy implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end prices come from the last available session of each calendar month in the price window. A pair needs 13 month-end observations (the current one plus 12 back); if fewer are available, its weight is 0. If any ETF of a pair has a missing price at either date, that pair's weight is 0. Treat a basis momentum of exactly 0 as not positive. All tickers have data from before 2016, so the full backtest is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pos-basis-momentum-jung-2026 --match yes` (or `--match no --note "..."`)
