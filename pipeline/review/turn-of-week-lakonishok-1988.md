# Turn-of-Week Effect: Short the Dow Over the Monday Return (`turn-of-week-lakonishok-1988`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Are Seasonal Anomalies Real? A Ninety-Year Perspective (Josef Lakonishok, Seymour Smidt, 1988). https://doi.org/10.1093/rfs/1.4.403
- Found by: openalex (`doi:10.1093/rfs/1.4.403#turn-of-week-monday-effect`); text used: abstract only (no open full text)
- One of several strategies in this paper: Turn-of-week (Monday) effect: Short DIA for the return from the last session's close of each week to the close of the first session of the next week, and stay in cash on all other days. Daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The turn-of-week effect needs only daily closes and a known trading calendar, so it can be tested directly on DIA, which tracks the paper's Dow Jones Industrial Average. It is a short-horizon calendar trade held over the weekend and the first session of the week.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return a target on every session (0 or -1.0); do not rely on the next row of the price data, which is not available at decision time. Build the NYSE holiday calendar in code with numpy/pandas/math only:
- New Year's Day (Jan 1; if Sunday, observed Monday Jan 2; if Saturday, not observed, so Friday Dec 31 is a session).
- MLK Day: third Monday of January.
- Washington's Birthday: third Monday of February.
- Good Friday: Easter Sunday (Gregorian computus) minus 2 days.
- Memorial Day: last Monday of May.
- Juneteenth: June 19, from 2022 (Saturday observed Friday, Sunday observed Monday).
- Independence Day: July 4 (same weekend shift).
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas: December 25 (same weekend shift).
- One-off closures: 2018-12-05 and 2025-01-09.

Compare weeks by ISO year and week, or by the Monday date of each week, so the year boundary is handled correctly. A week with a single session needs no special case: the same rule applies.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review turn-of-week-lakonishok-1988 --match yes` (or `--match no --note "..."`)
