# Long World Equities on Monday and Wednesday Sessions (`world-monday-wednesday-long-hau-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Day-Of-The-Week Effects in Different Stock Markets: New Evidence on Model-Dependency in Testing Seasonalities in Stock Returns (Le Long Hau, 2010). http://depocenwp.org/upload/pubs/LeLongHau/Day-Of-The-Week%20in%20Different%20Stock%20Markets_DEPOCENWP.pdf
- Found by: openalex (`title:day of the week effects in different stock markets new evidence on model dependency in testing seasonalities in stock returns`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports strong positive MSCI World returns on Monday and Wednesday, which can be turned into a simple weekday-holding rule on a world-equity ETF. Only the abstract was available, so details are assumed and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights on decision date d fill at the close of d+1 and earn the return from d+1 to d+2. Use the NYSE session calendar to find the session two ahead of d. In live use, a future calendar is needed; weekdays are enough, so derive the weekday of d+2 from the next two business days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review world-monday-wednesday-long-hau-2010 --match yes` (or `--match no --note "..."`)
