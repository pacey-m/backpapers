# Market Intraday Momentum on SPY (First Half-Hour Predicts Last Half-Hour) (`intraday-momentum-spy-radev-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: What Survives at a Retail Broker? Four Published Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight Financing (Vladimir Radev, 2026). https://doi.org/10.2139/ssrn.7772040
- Found by: ssrn (`doi:10.2139/ssrn.7772040#market-intraday-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Market intraday momentum: Intraday on SPY (or another index ETF): the sign of the return from the previous close to 10:00 ET sets a long or short position, entered at 15:30 and closed at the close. Rebalance I.
- Model: claude-opus-5-5
- Decision: replicate. Market intraday momentum needs only intraday prices of a US index ETF. The engine's intraday mode (1-minute SPY bars from 2016) can compute the first-half-hour signal and trade the last half hour. The signal and holding period differ from the library's daily CFD entries for this paper (time-series momentum, short-term reversal, turn of the month).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 1-minute bars. Previous close = close of the last regular-hours bar of the prior session (15:59-16:00 bar). The 10:00 signal price = close of the bar ending at 10:00 (the 09:59-10:00 minute). On the first session with no prior close available, do not trade. On early-close days (13:00 close) the 15:30 and close-1 times may fall after the session end: do not open a position that day, and make sure any open position is flat by the close (with the close-1 decision of that session if the engine provides it). If the 10:00 bar is missing, skip the day. Re-check at close-1 that the weight is 0 even if no position was opened.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-momentum-spy-radev-2026 --match yes` (or `--match no --note "..."`)
