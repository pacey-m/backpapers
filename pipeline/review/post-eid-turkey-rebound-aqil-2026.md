# Post-Eid Rebound in Turkish Equities (Islamic Calendar) (`post-eid-turkey-rebound-aqil-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: IMPACT OF ISLAMIC CALENDAR ANOMALIES ON STOCK RETURN: A COMPARATIVE STUDY OF SELECTED COUNTRIES (2000-2026) (Muhammad Aqil, Muhammad Asad Ali, Ibrar Ali Memon, 2026). https://doi.org/10.68156/qypqaf33
- Found by: openalex (`doi:10.68156/qypqaf33`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it identifies Islamic-calendar windows (Ramadan, Ashura, post-Eid) with measurable effects. A calendar rule can be computed from dates alone and traded with a Turkey country ETF, with the assumptions documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the tabular Islamic calendar with pure integer arithmetic (Gregorian to JDN, then the 30-year cycle). Hijri month 10, day 1-10 gives weight 1 on TUR; every other day gives weight 0. Check the converter against known dates: 1 Shawwal 1445 is about 2024-04-10, and 1 Shawwal 1446 is about 2025-03-30/31.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review post-eid-turkey-rebound-aqil-2026 --match yes` (or `--match no --note "..."`)
