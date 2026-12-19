# First-Fortnight Effect on US Equity Index Futures (ES and NQ) (`first-fortnight-us-index-futures-floros-2011`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: On the relationship between weather and stock market returns (Christos Floros, 2011). https://doi.org/10.1108/10867371111110525
- Found by: openalex (`doi:10.1108/10867371111110525#first-fortnight-effect-on-us-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: First-fortnight effect on US equity index futures: Long ES=F and NQ=F (equal weights of 0.5) from the last session of the month through the first session on or after the 15th, and flat otherwise. Rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The first-fortnight (first half of month) effect can be tested with daily US equity index futures. It differs from the main PSI 20 entry in instruments and market, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the last session of each month and the first session with day-of-month >= 15 from the session index. Hold the target from the month-end session up to but excluding the exit session. Use returns from back-adjusted prices, not levels. On the first decision dates, start flat if the history does not include the prior month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review first-fortnight-us-index-futures-floros-2011 --match yes` (or `--match no --note "..."`)
