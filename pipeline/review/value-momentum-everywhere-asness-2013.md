# Value and Momentum Everywhere (futures, price-only value proxy) (`value-momentum-everywhere-asness-2013`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but value and momentum are cross-sectional price-based signals that can be run long-short on CME futures across four asset classes. Price-only value proxies (long-term reversal) are the paper's own approach for commodities and currencies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns from the back-adjusted price series (ratios), never price levels. Skip a market on a date if any needed lagged price is missing. Ranks should be average ranks for ties. Weights for markets in groups with fewer than 3 valid markets are 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-momentum-everywhere-asness-2013 --match yes` (or `--match no --note "..."`)
