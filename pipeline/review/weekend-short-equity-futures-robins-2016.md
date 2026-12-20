# Weekend Short on US Equity Index Futures (`weekend-short-equity-futures-robins-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: No More Weekend Effect (Russell P. Robins, Geoffrey Peter Smith, 2016). https://doi.org/10.1561/104.00000038
- Found by: openalex (`doi:10.1561/104.00000038#weekend-short-on-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Weekend short on equity index futures: Short ES=F, NQ=F and RTY=F in equal weights from Friday's settlement to Monday's settlement (decide Thursday, flatten Friday), daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's weekend effect (negative Friday-close to Monday-close returns) can be tested out of sample by shorting US equity index futures over the weekend. The paper itself finds the effect gone after 1975, which makes this a test of a vanished anomaly.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Entry is decided on the session before the last session of the week; the order fills at the next session's close. Use the NYSE session calendar to find week boundaries. On Friday (the last session of the week) return all zeros, which flattens at the next session's close. Use the same weekly weights each week, and return zero weights on all other days. Futures roll costs are handled by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-short-equity-futures-robins-2016 --match yes` (or `--match no --note "..."`)
