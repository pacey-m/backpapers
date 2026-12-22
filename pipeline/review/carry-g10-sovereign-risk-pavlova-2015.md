# G10 Currency Carry Basket (proxy for Asia-Pacific Carry Trades) (`carry-g10-sovereign-risk-pavlova-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Carry Trades and Sovereign CDS Spreads: Evidence from Asia‐Pacific Markets (Ivelina Pavlova, Maria Eugenia De Boyrie, 2015). https://doi.org/10.1002/fut.21694
- Found by: openalex (`doi:10.1002/fut.21694`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract studies currency carry trade returns, which can be tested as a G10 carry basket sorted by interest-rate differentials. Asia-Pacific emerging currencies and CDS data are unavailable, so the test is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Reverse the sign of the rate difference for pairs with USD as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK) when ranking, and reverse the weight sign when converting a currency position into a pair position. Rank ties by pair order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-g10-sovereign-risk-pavlova-2015 --match yes` (or `--match no --note "..."`)
