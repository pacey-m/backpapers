# Pre-Holiday Effect on the Dow (`preholiday-lakonishok-1988`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Are Seasonal Anomalies Real? A Ninety-Year Perspective (Josef Lakonishok, Seymour Smidt, 1988). https://doi.org/10.1093/rfs/1.4.403
- Found by: openalex (`doi:10.1093/rfs/1.4.403#pre-holiday-effect`); text used: abstract only (no open full text)
- One of several strategies in this paper: Pre-holiday effect: Hold DIA only for the return of the last session before each scheduled NYSE holiday (entered at the previous session's close, exited at the pre-holiday close) and stay in cash otherwise. Daily rebalancing with a rule-based holiday calendar.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The pre-holiday effect depends only on the exchange holiday calendar and daily closes, so it can be tested directly with DIA. It is a distinct calendar signal that is invested only about nine or ten sessions a year.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute holidays from the date alone, never from the price index, since s1 and s2 lie in the future. Start from t + 1 calendar day and step forward, skipping weekends and holidays, to find s1, s2 and s3. s2 is a pre-holiday session if any weekday strictly between s2 and s3 is a holiday (equivalently, a holiday falls between them). Generate holidays for years t.year and t.year + 1. A Saturday New Year's Day produces no holiday. Use the anonymous Gregorian (Meeus/Jones/Butcher) algorithm for Easter. Return the target weight (1.0 or 0.0) on every decision date; no lookback or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review preholiday-lakonishok-1988 --match yes` (or `--match no --note "..."`)
