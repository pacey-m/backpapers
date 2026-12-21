# Distance-Method Pairs Trading on S&P 500 Stocks (`distance-pairs-sp500-rad-2016`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: The profitability of pairs trading strategies: distance, cointegration and copula methods (Hossein Rad, Rand Kwong Yew Low, Robert W. Faff, 2016). https://doi.org/10.1080/14697688.2016.1164337
- Found by: openalex (`doi:10.1080/14697688.2016.1164337`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The distance method in the abstract is a price-only pairs strategy that can be run on point-in-time S&P 500 members; I filled in the unstated details with the standard Gatev-style choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rebuild state each day by replaying from T0, since the engine keeps no state. With about 500 stocks, compute SSD via the matrix identity (sum of squares of the normalised prices, plus the same for the second stock, minus 2 times the dot product). If T0 is closer than 252 sessions to the start of the available history, hold flat. Use only stocks with no NaN in the formation window and trading replay. The 0.05 weights are a fixed choice.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review distance-pairs-sp500-rad-2016 --match yes` (or `--match no --note "..."`)
