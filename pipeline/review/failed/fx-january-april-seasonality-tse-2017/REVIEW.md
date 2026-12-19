# G10 Currency January Short / April Long Seasonality (`fx-january-april-seasonality-tse-2017`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Return seasonality in the foreign exchange market (Yiuman Tse, 2017). https://doi.org/10.1080/13504851.2017.1290766
- Found by: openalex (`doi:10.1080/13504851.2017.1290766`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract documents a January-negative and April-positive pattern across G10 currencies against the dollar. This can be traded directly with G10 currency pairs and a calendar rule. The paper's same-month ranking strategy needs decades of history that the engine does not provide, so it is not used.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision is on the last session of the month; the target for the following month is determined by the decision month: December gives short-foreign, March gives long-foreign, any other month gives flat. Pairs quoted USD_xxx need the sign inverted relative to the foreign-currency direction.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-january-april-seasonality-tse-2017 --match yes` (or `--match no --note "..."`)
