# Cross-Sectional Momentum Long-Short on S&P 500 Stocks (arbitrage capital paper) (`momentum-capital-ls-sp500-hanson-2014`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: The Growth and Limits of Arbitrage: Evidence from Short Interest (Samuel Hanson, Adi Sunderam, 2014). https://doi.org/10.1093/rfs/hht066
- Found by: openalex (`doi:10.1093/rfs/hht066`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's only price-based tradable strategy is the momentum (and value) long-short arbitrage strategy, and momentum can be built from S&P 500 daily closes. The short-interest capital measure and the book-to-market value leg cannot be built from prices, so only the momentum leg is tested, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 252 and 21 session offsets from the decision date. Each leg is the floor of 20% of the eligible stock count, with a minimum of 10 names per leg; otherwise hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-capital-ls-sp500-hanson-2014 --match yes` (or `--match no --note "..."`)
