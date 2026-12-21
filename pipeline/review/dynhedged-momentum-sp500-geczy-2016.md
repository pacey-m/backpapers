# Dynamically Market-Hedged Price Momentum on S&P 500 Stocks (`dynhedged-momentum-sp500-geczy-2016`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Two Centuries of Price-Return Momentum (Christopher Charles Geczy, Mikhail Samonov, 2016). https://doi.org/10.2469/faj.v72.n5.1
- Found by: openalex (`doi:10.2469/faj.v72.n5.1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a long-short price momentum strategy with a market hedge that reacts to the trailing market state. That can be tested on S&P 500 members plus SPY with daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hedge beta: use the new target stock weights times the last 126 daily returns of each stock (fill missing returns with 0) to form the stock leg's daily return, then compute cov with SPY returns divided by SPY variance. If there is insufficient history, use SPY weight 0. SPY is never ranked.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dynhedged-momentum-sp500-geczy-2016 --match yes` (or `--match no --note "..."`)
