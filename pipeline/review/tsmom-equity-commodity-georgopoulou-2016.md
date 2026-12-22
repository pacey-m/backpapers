# Time-Series Momentum on Equity-Index and Commodity Futures (12-1) (`tsmom-equity-commodity-georgopoulou-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Trend Is Your Friend: Time-Series Momentum Strategies across Equity and Commodity Markets (Athina Athina Georgopoulou, Jiaguo (George) Wang, 2016). https://doi.org/10.1093/rof/rfw048
- Found by: openalex (`doi:10.1093/rof/rfw048`); text used: open-access PDF (https://pure.manchester.ac.uk/ws/files/39718724/The_Trend_is_Your_Friend_Time_Series_Momentum_Strategies_Across_Equity_and_Commodity_Markets.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 12-1 time-series momentum on equity and commodity markets can be tested with CME equity-index and commodity futures using daily settlement prices, all on one futures calendar.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Futures only. Signal = close[t-21]/close[t-252]-1 in sessions on back-adjusted prices, evaluated on the last session of each month. Weight = sign * 0.5 / N_available in the sleeve. Skip instruments with insufficient history; if a sleeve has none, its weight is 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tsmom-equity-commodity-georgopoulou-2016 --match yes` (or `--match no --note "..."`)
