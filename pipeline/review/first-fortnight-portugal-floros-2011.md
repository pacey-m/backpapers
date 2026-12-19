# First-Fortnight-of-Month Effect on Iberian Equities (`first-fortnight-portugal-floros-2011`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: On the relationship between weather and stock market returns (Christos Floros, 2011). https://doi.org/10.1108/10867371111110525
- Found by: openalex (`doi:10.1108/10867371111110525`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports higher returns in the first fortnight of the month. The temperature signal needs weather data that is unavailable, but the first-fortnight calendar rule can be tested on a liquid ETF. The earlier Portugal ETF (PGAL) has no Yahoo data, so the closest Iberian market ETF (EWP, Spain) replaces it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the decision date's calendar day-of-month and detect the last session of the month from the next session in the data, or from the date index. EWP has history from long before 2015, so there is enough warm-up. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review first-fortnight-portugal-floros-2011 --match yes` (or `--match no --note "..."`)
