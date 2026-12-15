# BTC Hour-of-Day Seasonality (Long Best UTC Hours) (`btc-hour-of-day-seasonality-delpino-2026`)

- Outcome: **failed** on 2026-12-15 (AI-generated, unverified)
- Paper: What Survives? A Pre-registered Evaluation of 30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs, Multiple Testing and Survivorship Controls (Manuel Marco Del Pino, 2026). https://doi.org/10.2139/ssrn.7745838
- Found by: ssrn (`doi:10.2139/ssrn.7745838#crypto-intraday-seasonality`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto intraday seasonality: Go long BTC-USD (or ETH-USD) during the hours of the UTC day that were historically strongest and stay flat otherwise, using hourly bars. Rebalanced intraday; the paper reports no reliable net edge after costs.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a rule of going long BTC or ETH only in the historically strongest UTC hours, which can be built with hourly crypto bars. The paper's exact hours and parameters are not in the abstract, so a standard trailing-window version is implemented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build a table of hourly returns by (date, UTC hour) from 60-minute closes. At decision time t, use only complete hours before t, for the last 180 days. If fewer than 90 days are available, stay flat. Break ties in the ranking by earlier hour. Because trades are costly at 25 bps, expect up to about 8 trades per day if selected hours are non-adjacent.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 4400 60Min bars needs 3656 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-hour-of-day-seasonality-delpino-2026 --match yes` (or `--match no --note "..."`)
