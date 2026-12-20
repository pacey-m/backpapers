# Ramadan Effect in Muslim-Majority Country ETFs (`ramadan-10-muslim-countries-sonjaya-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Ramadan effect: Illusion or reality? (Azwar Ramadhana Sonjaya, Imam Wahyudi, 2016). https://doi.org/10.1016/j.aebj.2016.03.001
- Found by: openalex (`doi:10.1016/j.aebj.2016.03.001`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2214462515300785/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar effect, higher stock returns during Ramadan in Muslim-majority countries, which can be tested with country ETFs and hard-coded Ramadan dates. Only the abstract was available, so the details are assumptions. EGPT has no Yahoo data and is removed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Ramadan dates are listed in the rules. If an ETF has no price on a date, exclude it and renormalise to the available ones. Go long on the last session before the start date and exit after the session before the end date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-10-muslim-countries-sonjaya-2016 --match yes` (or `--match no --note "..."`)
