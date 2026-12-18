# First-Half-of-Month Seasonality in Indian Equities (`first-half-month-india-desai-2011`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: A Study of Seasonality Based Trading Strategy for Indian Stocks and Indices (Jay Desai, Nisarg A Joshi, Atul Chokshi, Ashvin R. Dave, 2011). https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1829956
- Found by: openalex (`title:a study of seasonality based trading strategy for indian stocks and indices`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a first-half-of-month and turn-of-month effect in Indian stocks and indices. Both can be tested as a calendar rule on daily closes, using an Indian equity ETF (INDA) as the proxy and, as an alternative, S&P 500 futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
INDA has traded since 2012. Determine month membership from the session dates. Keep a position index within each month (1..N) and a count from the end. Hold if the next session is among the first 10 of its month or among the last 2 of the current month. Return 0 otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review first-half-month-india-desai-2011 --match yes` (or `--match no --note "..."`)
