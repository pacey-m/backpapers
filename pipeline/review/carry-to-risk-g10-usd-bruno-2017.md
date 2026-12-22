# G10 Carry-to-Risk Currency Spread (Dollar Carry Favourability) (`carry-to-risk-g10-usd-bruno-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Global Dollar Credit and Carry Trades: A Firm-Level Analysis (Valentina Giulia Bruno, Hyun Song Shin, 2017). https://doi.org/10.1093/rfs/hhw099
- Found by: openalex (`doi:10.1093/rfs/hhw099`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes borrowing in dollars when the dollar carry trade is favourable, which can be tested as a G10 carry-to-risk currency strategy with funding in the cheap currency. The emerging-market and firm-level details are not replicable, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's per-pair annual interest-rate difference in the sign where positive means a long position in the pair earns carry. If volatility is zero or NaN, exclude that pair. Skip the decision if fewer than 6 pairs are valid.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-to-risk-g10-usd-bruno-2017 --match yes` (or `--match no --note "..."`)
