# Sin Stocks Hedged Against the Market (`sin-stocks-spy-hedged-blitz-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Sin Stocks Revisited: Resolving the Sin Stock Anomaly (David C. Blitz, Frank J. Fabozzi, 2017). https://doi.org/10.3905/jpm.2017.44.1.105
- Found by: openalex (`doi:10.3905/jpm.2017.44.1.105`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a sin-stock portfolio (alcohol, tobacco, gambling, weapons) whose abnormal return disappears once profitability and investment are controlled for. I test the sin-minus-market spread using a fixed list of liquid sin stocks hedged with SPY.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly rebalance, targets fixed each month-end. All tickers have traded since before 2016. Note that BF-B uses a hyphen in Yahoo. If a ticker has NaN at the decision date, drop it and renormalise the long weights to sum to 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sin-stocks-spy-hedged-blitz-2017 --match yes` (or `--match no --note "..."`)
