# Call-Put Implied Volatility Spread and OTM Call Option Returns (`callput-ivspread-option-returns-doran-2013`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Call-Put Implied Volatility Spreads and Option Returns (James S. Doran, Andy Fodor, Danling Jiang, 2013). https://doi.org/10.1093/rapstu/rat006
- Found by: openalex (`doi:10.1093/rapstu/rat006`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the call-put implied volatility spread, and its tested trade is on out-of-the-money call option returns, split by customer and firm option volumes. This needs option-level data (implied volatilities, quotes, volumes by investor type) that free daily price series cannot provide.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review callput-ivspread-option-returns-doran-2013 --match yes` (or `--match no --note "..."`)
