# Turn-of-the-Month Effect on the Dow (`turn-of-month-lakonishok-1988`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Are Seasonal Anomalies Real? A Ninety-Year Perspective (Josef Lakonishok, Seymour Smidt, 1988). https://doi.org/10.1093/rfs/1.4.403
- Found by: openalex (`doi:10.1093/rfs/1.4.403`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The turn-of-month, holiday, weekend and turn-of-year patterns depend only on the calendar and daily index closes. The turn-of-month rule can be traded directly on a Dow Jones ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the NYSE holiday calendar in code (Easter by the Gregorian computus for Good Friday). A holiday on Sunday is observed on Monday and one on Saturday on the preceding Friday. The exception is New Year's Day on a Saturday, which is not observed on 31 December. Also treat 2018-12-05 and 2025-01-09 as ordinary scheduled sessions for forecasting (they were unscheduled closures). For each date t, generate the scheduled sessions after t, take the second one (s), and count its position within its month over the full scheduled calendar of that month. It is in the window if it is the month's last scheduled session or has an ordinal of 3 or less. Return the target on every call, including the first.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review turn-of-month-lakonishok-1988 --match yes` (or `--match no --note "..."`)
