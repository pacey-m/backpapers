# Turn of the Month in Uptrends (SPY, 10-Month Trend Filter) (`tom-uptrend-mthembu-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Six Remixed Anomalies, One Frozen Test: Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the Month Does Not (Sihlangu Mthembu, 2026). https://doi.org/10.5281/zenodo.24629009
- Found by: openalex (`doi:10.5281/zenodo.24629009#turn-of-the-month-in-uptrends`); text used: abstract only (no open full text)
- One of several strategies in this paper: Turn of the month in uptrends: Hold SPY only over the turn-of-the-month window (last trading day of the month through the first few trading days of the next) and only when the market is in an uptrend, for example SPY above its 10-month moving average; hold cash otherwise. This was the paper's finalist, and it failed in the holdout. Daily rebalancing.
- Model: claude-opus-5-5
- Decision: replicate. The rule needs only SPY daily closes: a turn-of-the-month calendar window, active only when SPY is above its 10-month moving average. It is a calendar effect gated by trend, so it differs from the main entry, which is volatility-managed momentum.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
To know whether a date is session -3, -2, -1 or +1, the code needs the NYSE session calendar. Use the engine's session calendar if it exposes future sessions. Otherwise use pandas business days with an NYSE holiday list built from numpy/pandas only: New Year, MLK, Presidents, Good Friday (Easter computed with the anonymous Gregorian algorithm), Memorial, Juneteenth from 2022, Independence, Labor, Thanksgiving, Christmas, with weekend observance rules. Sessions +1, +2, +3 can be identified from history alone: count the sessions since the last month change in the price index. Sessions -3, -2, -1 need a look ahead at the calendar, never at prices. For the first decisions, skip any turn of the month whose trend filter lacks 9 completed prior month-ends. If an entry date -3 is missed (for example at the start of the backtest), treat that window as flat. Unscheduled closures (such as 2018-12-05) may shift the window by one day; this is acceptable.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-uptrend-mthembu-2026 --match yes` (or `--match no --note "..."`)
