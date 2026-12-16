# Triple EMA Trend Following (hourly, SPY proxy) (`triple-ema-trend-spy-borole-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: A Triple EMA Trend Following Strategy on the NIFTY 50 Index (Danish Borole, 2026). https://doi.org/10.2139/ssrn.7781382
- Found by: ssrn (`doi:10.2139/ssrn.7781382`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The rule (a DEMA/EMA crossover with a 5-period EMA filter, reversal and a 2% take-profit) can be computed from price bars. NIFTY 50 data is not available, so it is tested on SPY with 60-minute bars, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the 60-minute bars from 09:30 anchored sessions (the last bar of the day is 15:30-16:00; decide at 15:30 using bars completed by then, treating the bar that closes at 15:30 as the latest). Warm up the EMAs on the available history. Track entry price from the fill. After a take-profit stay flat until the next valid signal. Do not use a signal on the first bar if the previous DEMA/OPENEMA relation is unavailable.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review triple-ema-trend-spy-borole-2026 --match yes` (or `--match no --note "..."`)
