# Day-of-the-Week Timing on Malaysian (Shariah-Heavy) Equities: Skip Mondays (`monday-avoid-ewm-nadhirin-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: The Architecture of Islamic Capital: How Screening Frameworks Shape Weekly and Monthly Return Patterns (Nur Fathin Shaida Muhammad Nadhirin, Zetty Zahureen Mohd Yusoff, Siti Nurhidayah Mohd Roslen, Rasidah Mohd‐Rashid, Ani Suryani, 2026). https://doi.org/10.5281/zenodo.24975815
- Found by: openalex (`doi:10.5281/zenodo.24975815`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract studies day-of-the-week and month-of-the-year calendar anomalies in Shariah-compliant equities. A calendar rule needs only daily closes, so a day-of-week timing rule on a Malaysian equity ETF can be tested. The direction and market are our assumptions because only the abstract is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the pandas weekday of the decision date (Thursday=3, Friday=4). Holidays: if Thursday is a holiday, no exit happens that week. If Friday is a holiday, the Thursday exit fills on the following Monday and re-entry happens at the next Friday decision. Accept these edge cases as they are; do not try to look ahead in the calendar. Return 'no change' on Monday, Tuesday and Wednesday.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-avoid-ewm-nadhirin-2026 --match yes` (or `--match no --note "..."`)
