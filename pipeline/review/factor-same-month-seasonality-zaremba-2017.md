# Same-Month Seasonality in Factor Premia (US factor ETFs) (`factor-same-month-seasonality-zaremba-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Seasonality in the cross section of factor premia (Adam Zaremba, 2017). https://doi.org/10.1080/10293523.2017.1326219
- Found by: openalex (`doi:10.1080/10293523.2017.1326219`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes ranking equity factor premia by their past same-calendar-month returns and going long the top and short the bottom. This can be approximated with US factor-ETF spreads, using a 2-year window because the engine only supplies about 700 sessions of history.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes taken from the daily history, and keep the window to about 33 months. The return for the target calendar month Y-1 (or Y-2) is close(end of that month) / close(end of the previous month) - 1. Factor return = leg return difference (not a ratio of prices). Early decisions may have only one lag available; apply the stated fallback. Return no position if fewer than 4 factors are rankable.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-same-month-seasonality-zaremba-2017 --match yes` (or `--match no --note "..."`)
