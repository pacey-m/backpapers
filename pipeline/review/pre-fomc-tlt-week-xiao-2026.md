# Pre-FOMC Week Long Treasuries (TLT) (`pre-fomc-tlt-week-xiao-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Duration-Driven Returns and Institutional Constraints (Song Xiao, 2026). https://doi.org/10.2139/ssrn.7745098
- Found by: ssrn (`doi:10.2139/ssrn.7745098#pre-fomc-long-treasury-duration`); text used: abstract only (no open full text)
- One of several strategies in this paper: Pre-FOMC long Treasury duration: Hold TLT long (or long TLT against short SHY) during the five sessions before each scheduled FOMC announcement and stay in cash otherwise, testing whether the pre-FOMC duration pressure also shows up in long Treasuries; daily rebalance.
- Model: claude-opus-5-5
- Decision: replicate. The abstract reports that duration-sensitive assets earn large returns in the week before scheduled FOMC announcements. A long position in long-dated Treasuries (TLT) held only over the five sessions before each scheduled announcement tests that effect with daily ETF prices and a hard-coded FOMC calendar. It differs from the main equity entry because it trades a different asset class.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Scheduled FOMC announcement dates (YYYY-MM-DD):
2017: 02-01, 03-15, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13.
2018: 01-31, 03-21, 05-02, 06-13, 08-01, 09-26, 11-08, 12-19.
2019: 01-30, 03-20, 05-01, 06-19, 07-31, 09-18, 10-30, 12-11.
2020: 01-29, 04-29, 06-10, 07-29, 09-16, 11-05, 12-16 (March 2020 omitted).
2021: 01-27, 03-17, 04-28, 06-16, 07-28, 09-22, 11-03, 12-15.
2022: 01-26, 03-16, 05-04, 06-15, 07-27, 09-21, 11-02, 12-14.
2023: 02-01, 03-22, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13.
2024: 01-31, 03-20, 05-01, 06-12, 07-31, 09-18, 11-07, 12-18.
2025: 01-29, 03-19, 05-07, 06-18, 07-30, 09-17, 10-29, 12-10.
2026: 01-28, 03-18, 04-29, 06-17, 07-29, 09-16, 10-28, 12-09.

Append the Federal Reserve's officially published 2027 schedule (second meeting day) when it is available. If no future date is known, return weight 0.

Compute k with numpy.busday_count(d + 1 day, t + 1 day), which counts weekdays in (d, t]. Return the full target weight on every decision date, not 'no change'. The first decision needs no history beyond the current date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pre-fomc-tlt-week-xiao-2026 --match yes` (or `--match no --note "..."`)
