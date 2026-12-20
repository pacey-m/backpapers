# Short the Weekend on the Equal-Weight Market (`weekend-short-ew-robins-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: No More Weekend Effect (Russell P. Robins, Geoffrey Peter Smith, 2016). https://doi.org/10.1561/104.00000038
- Found by: openalex (`doi:10.1561/104.00000038`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract documents a weekend effect (negative Friday-close to Monday-close return on the equal-weight market) that vanishes after 1975. A short-weekend rule on an equal-weight ETF is testable with daily closes, and it checks out of sample whether the effect is really gone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the weekday of the decision date: Thursday -> target -1, Friday -> target 0, others 0. Fills happen at the next session's close, so the short covers Friday close to Monday close. Return None or 0 on the first days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-short-ew-robins-2016 --match yes` (or `--match no --note "..."`)
