# Month-of-the-Year Seasonal Timing on Malaysian Equities (`month-of-year-ewm-nadhirin-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: The Architecture of Islamic Capital: How Screening Frameworks Shape Weekly and Monthly Return Patterns (Nur Fathin Shaida Muhammad Nadhirin, Zetty Zahureen Mohd Yusoff, Siti Nurhidayah Mohd Roslen, Rasidah Mohd‐Rashid, Ani Suryani, 2026). https://doi.org/10.5281/zenodo.24975815
- Found by: openalex (`doi:10.5281/zenodo.24975815#month-of-the-year-seasonal-timing-on-malaysian-equities`); text used: abstract only (no open full text)
- One of several strategies in this paper: Month-of-the-year seasonal timing on Malaysian equities: At each month-end, hold EWM for the next month only if that calendar month's average EWM return over the past available years (an expanding window of same-month returns) is positive; otherwise stay in cash. Rebalanced monthly.
- Model: claude-opus-5-5
- Decision: replicate. The month-of-the-year effect on Malaysian Shariah-compliant equities can be proxied by timing EWM on its own same-calendar-month history. It uses a monthly calendar signal, unlike the day-of-week main entry, so its returns should differ.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample the daily closes to the last available session of each calendar month. Exclude the current month-end's month only if it is incomplete; on a month-end decision date it is complete and should be included. Compute monthly returns with pct_change and drop the first NaN. The target month is (decision month % 12) + 1. Select past returns whose index month equals the target month, using all within the window. If there are none (early in the backtest), hold cash. Treat an average exactly equal to 0 as cash. Output weight 1.0 or 0.0 for EWM.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review month-of-year-ewm-nadhirin-2026 --match yes` (or `--match no --note "..."`)
