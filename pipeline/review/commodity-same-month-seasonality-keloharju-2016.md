# Commodity Futures Same-Calendar-Month Seasonality (`commodity-same-month-seasonality-keloharju-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398#commodity-futures-same-month-seasonality`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures same-month seasonality: Each month, long the commodity futures (energy, metals, grains, livestock) with the highest average same-calendar-month return in past years and short the lowest, equal weighted, monthly rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The commodity same-calendar-month seasonality can be computed from daily futures returns by averaging each contract's past same-month returns and going long/short the extremes. It uses commodity futures, a different asset class from the main stock entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision-date window is about 700 sessions, roughly 2.8 years, so same-month returns for only about 2-3 past years may fit; use as many as the history allows and require at least 2 if fewer are available (the stated minimum of 3 may need relaxing). Compute month returns from month-end closes (last session of each calendar month). Skip futures with missing history.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 1300 needs 546 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-same-month-seasonality-keloharju-2016 --match yes` (or `--match no --note "..."`)
