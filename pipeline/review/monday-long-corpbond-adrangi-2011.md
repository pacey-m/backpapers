# Reverse Weekend Effect: Long Corporate Bonds on Mondays (`monday-long-corpbond-adrangi-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Corporate Bond Returns And Weekday Seasonality (Bahram Adrangi, Farrokh Ghazanfari, 2011). https://doi.org/10.19030/jabr.v13i1.5768
- Found by: openalex (`doi:10.19030/jabr.v13i1.5768`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a reverse weekend effect in corporate bonds (positive Monday returns), which can be tested with corporate bond ETFs using daily closes and a weekday rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The engine fills at the next session's close. To earn Monday's close-to-close return (Friday close to Monday close), the order must be sent on the Thursday decision (fills Friday close) and the exit decided on Friday (fills Monday close). Preferred implementation: on Thursday's decision set weights 0.5/0.5; on Friday's decision, keep them; on Monday's decision set to 0 only if the fill would then be Tuesday; to avoid the extra day, instead set 0 on the Friday decision made after... Since a decision on Friday fills Monday close, use: Thursday decision -> long (fills Friday close); Friday decision -> flat (fills Monday close). Then the position earns exactly Friday close to Monday close. Use this version. If Friday is a holiday, treat the last session of the week as Friday and the one before as Thursday.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-long-corpbond-adrangi-2011 --match yes` (or `--match no --note "..."`)
