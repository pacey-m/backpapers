# Strong-Calendar-Months Long in Russell 2000 and S&P 500 Futures (`strong-months-index-futures-dzhabarov-2010`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Do Seasonal Anomalies Still Work? (Constantine Dzhabarov, William T. Ziemba, 2010). https://doi.org/10.3905/jpm.2010.36.3.093
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.093#monthly-effect`); text used: abstract only (no open full text)
- One of several strategies in this paper: Monthly effect: Calendar-month pattern in Russell 2000 and S&P 500 returns: hold the index only in the historically strong months (or overweight them) and stay in cash otherwise, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The monthly-effect rule can be tested on Russell 2000 and S&P 500 futures with a fixed calendar-month schedule. The paper's exact month list is unavailable (abstract only), so a standard list of strong months is assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On the last session of month m, look at the calendar month m+1 and set weights accordingly. Futures roll costs are handled by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review strong-months-index-futures-dzhabarov-2010 --match yes` (or `--match no --note "..."`)
