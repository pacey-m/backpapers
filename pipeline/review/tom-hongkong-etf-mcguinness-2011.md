# Hong Kong Turn-of-the-Month Effect via EWH (`tom-hongkong-etf-mcguinness-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Comparison of the ‘turn-of-the-month’ and lunar new year return effects in three Chinese markets: Hong Kong, Shanghai and Shenzhen (Paul B. McGuinness, Richard D. F. Harris, 2011). https://doi.org/10.1080/09603107.2010.548782
- Found by: openalex (`doi:10.1080/09603107.2010.548782`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Hong Kong turn-of-the-month effect and a Chinese Lunar New Year effect, both pure calendar rules. They can be tested with a Hong Kong country ETF (EWH) from daily closes, with fixed Lunar New Year dates supplied for the second rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The month-end session is the last NYSE session in the data for that calendar month. On a decision date, count the sessions back from the next month-end or forward from the previous one. At a decision on session s, set weight 1 if s is one of L-2, L-1, L or d1, else 0. Because the history is capped at 700 sessions, derive the dates from the index only. Make sure a month's last session is identified correctly on live data where the next session is unknown: use the calendar month of the following business day, and treat the date as L if it is within the last 3 weekdays and the next weekday falls in a new month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-hongkong-etf-mcguinness-2011 --match yes` (or `--match no --note "..."`)
