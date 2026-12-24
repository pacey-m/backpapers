# Earnings Announcement Scheduling Timing Signal (`earnings-schedule-timing-johnson-2018`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Time Will Tell: Information in the Timing of Scheduled Earnings News (Travis L. Johnson, Eric C. So, 2018). https://doi.org/10.1017/s0022109018000492
- Found by: openalex (`doi:10.1017/s0022109018000492`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the gap between a firm's announced earnings date and the date expected from its past calendar. That needs earnings-calendar disclosure timestamps, which no free daily price series provides, and prices cannot proxy it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review earnings-schedule-timing-johnson-2018 --match yes` (or `--match no --note "..."`)
