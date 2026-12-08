# Pre-FOMC Equity Duration Spread (Growth minus Value) (`pre-fomc-duration-spread-xiao-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Duration-Driven Returns and Institutional Constraints (Song Xiao, 2026). https://doi.org/10.2139/ssrn.7745098
- Found by: ssrn (`doi:10.2139/ssrn.7745098`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a calendar-timed long-minus-short equity-duration trade held in the week before scheduled FOMC announcements. The FOMC schedule is published in advance and can be hard-coded, and long-duration versus short-duration equities can be proxied with growth and value ETFs. Only the abstract is available, so every detail is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Scheduled FOMC statement dates to hard-code:
- 2015: 01-28, 03-18, 04-29, 06-17, 07-29, 09-17, 10-28, 12-16
- 2016: 01-27, 03-16, 04-27, 06-15, 07-27, 09-21, 11-02, 12-14
- 2017: 02-01, 03-15, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13
- 2018: 01-31, 03-21, 05-02, 06-13, 08-01, 09-26, 11-08, 12-19
- 2019: 01-30, 03-20, 05-01, 06-19, 07-31, 09-18, 10-30, 12-11
- 2020: 01-29, 04-29, 06-10, 07-29, 09-16, 11-05, 12-16 (03-03 and 03-15 were unscheduled and 03-18 was cancelled; all three are excluded)
- 2021: 01-27, 03-17, 04-28, 06-16, 07-28, 09-22, 11-03, 12-15
- 2022: 01-26, 03-16, 05-04, 06-15, 07-27, 09-21, 11-02, 12-14
- 2023: 02-01, 03-22, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13
- 2024: 01-31, 03-20, 05-01, 06-12, 07-31, 09-18, 11-07, 12-18
- 2025: 01-29, 03-19, 05-07, 06-18, 07-30, 09-17, 10-29, 12-10
- 2026: 01-28, 03-18, 04-29, 06-17, 07-29, 09-16, 10-28, 12-09
- 2027 (tentative; verify against federalreserve.gov and keep the list updated for live tracking): 01-27, 03-17, 04-28, 06-09, 07-28, 09-22, 10-27, 12-08

Session counting:
- The decision function only sees history up to today, so it cannot count future sessions from data. Instead, derive future NYSE sessions with pandas business days excluding NYSE holidays, or count forward approximately with pandas.bdate_range plus a small hard-coded NYSE holiday list.
- Logic: on each day t, compute the number of sessions n from t to the next announcement A (n = 7 means enter, n = 2 means exit).

Edge cases:
- To be robust to missed days, compute the desired state on every day instead of relying only on the trigger days: target is long/short when 2 < n <= 7, otherwise flat. Return 'no change' when the current holdings already match the desired state.
- Back-to-back meetings never overlap, since they are about six weeks apart.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pre-fomc-duration-spread-xiao-2026 --match yes` (or `--match no --note "..."`)
