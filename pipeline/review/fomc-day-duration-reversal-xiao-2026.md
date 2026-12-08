# FOMC Announcement-Day Duration Reversal (Value minus Growth) (`fomc-day-duration-reversal-xiao-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Duration-Driven Returns and Institutional Constraints (Song Xiao, 2026). https://doi.org/10.2139/ssrn.7745098
- Found by: ssrn (`doi:10.2139/ssrn.7745098#fomc-announcement-day-duration-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: FOMC announcement-day duration reversal: On each scheduled FOMC announcement day only, hold short IWF and long IWD (short long-duration versus long short-duration equities) to capture the reported reversal; flat otherwise, daily rebalance.
- Model: claude-opus-5-5
- Decision: replicate. The abstract says duration-driven returns reverse on FOMC announcement days. This can be tested with daily closes of a short-duration (value) ETF against a long-duration (growth) ETF and a hard-coded calendar of scheduled FOMC dates. The trade is one day per meeting and takes the opposite side of the pre-FOMC week trade, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code these scheduled FOMC statement dates (YYYY-MM-DD). 2015: 01-28, 03-18, 04-29, 06-17, 07-29, 09-17, 10-28, 12-16. 2016: 01-27, 03-16, 04-27, 06-15, 07-27, 09-21, 11-02, 12-14. 2017: 02-01, 03-15, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13. 2018: 01-31, 03-21, 05-02, 06-13, 08-01, 09-26, 11-08, 12-19. 2019: 01-30, 03-20, 05-01, 06-19, 07-31, 09-18, 10-30, 12-11. 2020: 01-29, 04-29, 06-10, 07-29, 09-16, 11-05, 12-16 (the March 2020 actions were unscheduled and are excluded). 2021: 01-27, 03-17, 04-28, 06-16, 07-28, 09-22, 11-03, 12-15. 2022: 01-26, 03-16, 05-04, 06-15, 07-27, 09-21, 11-02, 12-14. 2023: 02-01, 03-22, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13. 2024: 01-31, 03-20, 05-01, 06-12, 07-31, 09-18, 11-07, 12-18. 2025: 01-29, 03-19, 05-07, 06-18, 07-30, 09-17, 10-29, 12-10. 2026: 01-28, 03-18, 04-29, 06-17, 07-29, 09-16, 10-28, 12-09. Leave a clearly marked spot in the code to append 2027+ dates once the Fed publishes them. To find the next sessions t+1 and t+2, use an NYSE business-day calendar (pandas bdate_range with US federal holidays is an acceptable approximation; make sure it is deterministic). Return explicit zero weights on non-event days so the position is always closed. If two FOMC dates were ever adjacent this rule would conflict, but scheduled meetings are about six weeks apart, so this cannot happen.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fomc-day-duration-reversal-xiao-2026 --match yes` (or `--match no --note "..."`)
