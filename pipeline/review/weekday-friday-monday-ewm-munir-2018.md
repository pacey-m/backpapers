# Malaysia Weekday Effect: Long Fridays, Short Mondays (`weekday-friday-monday-ewm-munir-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Revisiting calendar effects in Malaysian finance stocks market: Evidence from threshold GARCH (TGARCH) model (Qaiser Munir, Kok Sook Ching, 2018). https://doi.org/10.1080/03610926.2018.1433846
- Found by: openalex (`doi:10.1080/03610926.2018.1433846`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes exploiting day-of-week seasonality in Malaysian finance stocks. Only the abstract is available, so I implement a Friday-long / Monday-short rule on the Malaysia ETF (EWM), the closest liquid proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Fill lag: weight decided at session t is held from close t+1, so it earns the t+2 return. Wednesday decision gives long that earns Friday's return. Thursday decision gives short that earns Monday's return. All other days return 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-friday-monday-ewm-munir-2018 --match yes` (or `--match no --note "..."`)
