# Day-of-the-Week Effect on Turkish Equities (TUR ETF) (`weekday-long-short-tur-kamath-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: An Investigation of the Day-of-the-Week Effect on the Istanbul Stock Exchange of Turkey (Ravindra R. Kamath, Chinpiao Liu, 2010). https://www.questia.com/library/journal/1G1-235628400/an-investigation-of-the-day-of-the-week-effect-on
- Found by: openalex (`title:an investigation of the day of the week effect on the istanbul stock exchange of turkey`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a day-of-the-week effect on Turkish stocks. It can be traded as a weekday rule on the Turkey ETF (TUR) using daily closes, with the specific weekday rule filled in from the standard literature.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight chosen at close of day t is held over day t+1's return (fills at the next close). So: Thursday close +1 captures Friday; Friday close +1 captures Monday (long over Monday is intended as a hold through the weekend); Monday close -1 captures Tuesday; Tuesday and Wednesday closes 0. If this is judged inconsistent, treat the mapping in rules as the specification. Use the sessions' weekday from the index dates.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-long-short-tur-kamath-2010 --match yes` (or `--match no --note "..."`)
