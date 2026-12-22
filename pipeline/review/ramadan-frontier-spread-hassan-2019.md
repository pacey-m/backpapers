# Ramadan Window: Indonesia (Muslim-majority) minus US Equities (`ramadan-frontier-spread-hassan-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Ramadan effect on stock market return and trade volume: Evidence from Dhaka Stock Exchange (DSE) (Hashibul Hassan, Md. Shahidullah Kayser, 2019). https://doi.org/10.1080/23322039.2019.1605105
- Found by: openalex (`doi:10.1080/23322039.2019.1605105`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/23322039.2019.1605105?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper finds no Ramadan effect on DSE returns, but the calendar rule can still be tested. Dhaka data is unavailable, and the FM ticker has no Yahoo data, so the test uses the Indonesia ETF EIDO (a large Muslim-majority market) hedged with SPY.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Window membership is by calendar date, inclusive. Return a full target-weight dict every day (0 outside windows). EIDO has traded since 2010, so there is no warm-up issue.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-frontier-spread-hassan-2019 --match yes` (or `--match no --note "..."`)
