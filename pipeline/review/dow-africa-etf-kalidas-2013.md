# Day-of-the-Week Effect in an Africa ETF (Long Friday, Short Monday) (`dow-africa-etf-kalidas-2013`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Changing Patterns In The Day-Of-The-Week Effects In African Stock Markets (Shakeel Kalidas, Douglas Mbululu, Chimwemwe Chipeta, 2013). https://doi.org/10.19030/iber.v12i10.8128
- Found by: openalex (`doi:10.19030/iber.v12i10.8128`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a day-of-the-week effect in African index returns, which can be tested with a US-listed Africa ETF using a long-Friday, short-Monday weekday rule. All unstated details are filled with standard choices and listed as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights depend on the decision date's weekday (Mon=0): Wed -> +1, Thu -> -1, otherwise 0. The fill occurs at the next session's close. Use the weekday of the decision date only; do not use history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dow-africa-etf-kalidas-2013 --match yes` (or `--match no --note "..."`)
