# Cointegrated Stock Pairs with Static Hedge Ratio (`coint-pairs-static-hedge-afonina-2026`)

- Outcome: **failed** on 2026-12-16 (AI-generated, unverified)
- Paper: Developing a Statistical Arbitrage Trading Strategy Based On Cointegrated Stock Pairs (Vera Afonina, Zakhar Pilshchikov, 2026). https://doi.org/10.2139/ssrn.7756859
- Found by: ssrn (`doi:10.2139/ssrn.7756859`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a cointegration pairs strategy with z-score entry, exit and stop thresholds and a static hedge ratio. It can be tested on point-in-time S&P 500 stocks with daily closes, with the pair-selection details filled in as assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The ADF test must be implemented manually with numpy: regress the spread difference on the lagged spread with a constant, and use the t-statistic of the slope. The critical value -3.34 is approximate and only for the Engle-Granger residual test. Selection is a deterministic function of the decision date's year, so no state is needed. Open positions carry over via the engine's position information. A stopped-out pair must stay out until the next selection date: if its |z| remains above 4 or no position is open and the pair was stopped, re-entry is not allowed. If that cannot be tracked statelessly, approximate it by requiring |z| < 4 for entry. Use 4 pairs maximum and skip stocks with NaNs in the window.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review coint-pairs-static-hedge-afonina-2026 --match yes` (or `--match no --note "..."`)
