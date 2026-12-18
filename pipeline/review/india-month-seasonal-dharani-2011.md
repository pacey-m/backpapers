# India Month-of-Year Seasonality (Nifty Shariah study) (`india-month-seasonal-dharani-2011`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonal Anomalies between S&P CNX Nifty Shariah Index and S&P CNX Nifty Index in India (M. Dharani, P. Natarajan, 2011). https://doi.org/10.22610/jsds.v1i3.633
- Found by: openalex (`doi:10.22610/jsds.v1i3.633`); text used: open-access PDF (https://ojs.amhinternational.com/index.php/jsds/article/download/633/633), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Nifty Shariah index itself has no tradable free proxy, but the paper's month-of-year pattern for the Nifty (strong Jan-Apr, Oct and Dec; weak May-Sep and Nov) can be traded with the INDA India ETF. This is a loose test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision on the last NYSE session of each month; the target month is the next calendar month. Weight is 1.0 or 0.0. INDA has traded since 2012, so warm-up is not an issue.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-month-seasonal-dharani-2011 --match yes` (or `--match no --note "..."`)
