# Indian Equity Day-of-Week Spread (Friday long, Monday short) (`weekday-spread-inda-pathak-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Stock Market Seasonality: A Study of the Indian Stock Market (NSE) (Manish R Pathak, 2013). https://www.worldwidejournals.com/paripex/article/stock-market-seasonality-a-study-of-the-indian-stock-market-nse/OTY4/?is=1
- Found by: openalex (`title:stock market seasonality a study of the indian stock market nse`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper (abstract only) tests day-of-week and month-of-year effects on the Nifty and finds none. It still implies a testable calendar rule, so I implement a weekday long/short rule on an India ETF, with every detail assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rule 3 is superseded by rule 4; use the schedule in rule 4 only. On each decision date, look at the weekday of the date and return target INDA weight: Wednesday +1.0, Thursday 0.0, Friday -1.0, Monday 0.0, Tuesday 0.0. If a holiday shifts the sessions, use the actual session weekday of the decision date. The previous target is replaced every day, so trades are only issued when the target changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-spread-inda-pathak-2013 --match yes` (or `--match no --note "..."`)
