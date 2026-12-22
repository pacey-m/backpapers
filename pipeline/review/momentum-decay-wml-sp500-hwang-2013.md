# Cross-Sectional Momentum Long-Short on S&P 500 Stocks (Momentum Decay) (`momentum-decay-wml-sp500-hwang-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The disappearance of momentum (Soosung Hwang, Alexandre Rubesam, 2013). https://doi.org/10.1080/1351847x.2013.865654
- Found by: openalex (`doi:10.1080/1351847x.2013.865654`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract concerns the US momentum premium (winners minus losers), which can be tested as a long-short 12-1 momentum strategy on point-in-time S&P 500 members using daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional lookback: price at t-21 divided by price at t-252 minus 1. Number of names per decile = floor(n/10), at least 1. If fewer than 20 stocks have valid history, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-decay-wml-sp500-hwang-2013 --match yes` (or `--match no --note "..."`)
