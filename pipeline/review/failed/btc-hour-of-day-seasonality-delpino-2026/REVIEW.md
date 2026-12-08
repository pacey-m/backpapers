# BTC Hour-of-Day Seasonality (Best 4-Hour UTC Window) (`btc-hour-of-day-seasonality-delpino-2026`)

- Outcome: **failed** on 2026-12-08 (AI-generated, unverified)
- Paper: What Survives? A Pre-registered Evaluation of 30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs, Multiple Testing and Survivorship Controls (Manuel Marco Del Pino, 2026). https://doi.org/10.2139/ssrn.7745838
- Found by: ssrn (`doi:10.2139/ssrn.7745838#crypto-intraday-seasonality`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto intraday seasonality: Go long BTC-USD (or ETH-USD) during the hours of the UTC day that were historically strongest and stay flat otherwise, using hourly bars. Rebalanced intraday; the paper reports no reliable net edge after costs.
- Model: claude-opus-5-5
- Decision: replicate. The intraday-seasonality rule needs only hourly BTC prices, which the intraday crypto engine provides from Coinbase 1-minute bars. It is a time-of-day timing rule on BTC, clearly distinct from the paper's main token-unlock short entry. Only the abstract is available, so the exact hours and estimation window are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 60-minute bars on the crypto UTC calendar. Re-estimate hour means only at the 'close' decision and store s* and the tradable flag in state for the next day's intraday decisions. If the 365-day trailing window has fewer than 300 valid observations for any hour, treat that day as not tradable. A position opened at the close decision (s* = 0) fills at the next day's open. On days when the window is not tradable, make sure any leftover position is closed (target 0). Do not hold across days unless s* = 0 and the previous window ended at the close: always exit at s*+4 even if the next day's window is adjacent.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 8808 60Min bars needs 8064 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-hour-of-day-seasonality-delpino-2026 --match yes` (or `--match no --note "..."`)
