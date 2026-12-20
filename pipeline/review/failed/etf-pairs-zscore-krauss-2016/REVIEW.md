# ETF Pairs Trading on Rolling-Hedge-Ratio Spread Z-Scores (`etf-pairs-zscore-krauss-2016`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: STATISTICAL ARBITRAGE PAIRS TRADING STRATEGIES: REVIEW AND OUTLOOK (Christopher Krauß, 2016). https://doi.org/10.1111/joes.12153
- Found by: openalex (`doi:10.1111/joes.12153`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The survey reviews pairs trading (distance, cointegration, time-series approaches). Only the abstract was available, so I implemented the cointegration/time-series variant on liquid ETF pairs, which differs from the S&P 500 stock pairs strategies already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track per-pair state (direction, entry date, entry weights). Each ticker belongs to exactly one pair so weights do not overlap. Skip a pair if fewer than 250 sessions of history. Spread z uses the current regression b over the 60-day window; entry weights use b at entry.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review etf-pairs-zscore-krauss-2016 --match yes` (or `--match no --note "..."`)
