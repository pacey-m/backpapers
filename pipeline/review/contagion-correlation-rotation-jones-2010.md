# Contagion Correlation-Spike Rotation from Equities to Treasuries (`contagion-correlation-rotation-jones-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Lessons on Investment Management from the Global Recession and Bear Market (Frank J. Jones, 2010). https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=1568894
- Found by: openalex (`title:lessons on investment management from the global recession and bear market`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a review and the abstract gives no precise rule. Its quantitative response to contagion (cross-market correlations rising in a crisis) can be turned into a price-only correlation-spike rotation between equities and Treasuries, so I implemented that at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least about 310 sessions of history for the percentile. Compute the rolling 60-day average pairwise correlation as a daily series, then use its last 250 values for the percentile and median. The alarm state persists between decisions, so derive it by iterating over the weekly decision dates in the available window, or recompute the state from the daily series.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review contagion-correlation-rotation-jones-2010 --match yes` (or `--match no --note "..."`)
