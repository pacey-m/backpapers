# January Barometer on S&P 500 and Russell 2000 Futures (`january-barometer-futures-dzhabarov-2010`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Do Seasonal Anomalies Still Work? (Constantine Dzhabarov, William T. Ziemba, 2010). https://doi.org/10.3905/jpm.2010.36.3.093
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.093#january-barometer`); text used: abstract only (no open full text)
- One of several strategies in this paper: January barometer: Use the sign of the S&P 500 (or Russell 2000) return in January to decide whether to hold the index or cash for the remaining eleven months of the year; rebalanced at the end of January.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The January barometer needs only the January return of an equity index, which index futures supply. It can be traded as a hold-or-cash rule for February to December, and this version uses a different signal family and horizon from the main entry's strong-months rule. Only the abstract was available, so the details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last available session of each calendar month. For a Feb-Nov decision, find the last session of the prior December and of January in the same year in the history window (about 700 sessions covers this). If the December or January data is missing, hold 0. Weights for ES=F and RTY=F are independent. Do not hold in January: at a December month-end return 0 for both.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-barometer-futures-dzhabarov-2010 --match yes` (or `--match no --note "..."`)
