# Learning-Induced Momentum and Long-Horizon Mean Reversion on the S&P 500 (`learning-momentum-meanrev-spy-adam-2016`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Stock Market Volatility and Learning (Klaus Adam, Albert Marcet, Juan Pablo Nicolini, 2016). https://doi.org/10.1111/jofi.12364
- Found by: openalex (`doi:10.1111/jofi.12364`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a learning model that yields short-horizon momentum and long-horizon mean reversion in prices, so I implemented a price-only trading proxy of that pattern on SPY. The proxy is a loose test of the paper's idea.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end SPY closes and trading-day offsets of 252 and 630 sessions. If there are fewer than 631 sessions of history, hold weight 0. Weights are applied at the next close via the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review learning-momentum-meanrev-spy-adam-2016 --match yes` (or `--match no --note "..."`)
