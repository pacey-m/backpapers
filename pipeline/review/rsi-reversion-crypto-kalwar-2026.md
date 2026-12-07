# RSI(14) Oversold Mean Reversion on 4-Hour Bitcoin and Ether Bars (`rsi-reversion-crypto-kalwar-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182#rsi-mean-reversion-on-btc-and-eth`); text used: abstract only (no open full text)
- One of several strategies in this paper: RSI mean reversion on BTC and ETH: Long-only mean reversion on 4-hour (or 1-hour) BTC-USD and ETH-USD bars: buy when RSI(14) falls below an oversold threshold such as 30, and exit when it rises back above a level such as 50, sized to risk 1% of equity with a stop. The paper reports that it failed out of sample, but it is a counter-trend signal that should be weakly correlated with the breakout rule.
- Model: claude-opus-5-5
- Decision: replicate. RSI(14) mean reversion on 4-hour BTC and ETH bars needs only price bars. The engine supports intraday crypto for BTC-USD and ETH-USD with 60-minute bars, which the code can aggregate into 4-hour bars. The signal is counter-trend, so it differs from the main entry's Donchian breakout rule on the same coins. Only the abstract is available, so the thresholds, stop and sizing are assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build 4-hour bars only from fully completed hourly bars aligned to the UTC 4-hour boundaries, and ignore any partial 4-hour bar at the start of the window. If fewer than about 60 completed 4-hour bars are available, or RSI or ATR is NaN, take no new entries. RSI edge cases: if the average loss is 0, RSI = 100; if both averages are 0, RSI = 50. State must persist across calls: entry stop price and whether each coin is held. If the engine only exposes the entry date and entry price, recompute ATR(14) as of the entry bar to rebuild the stop, or store the stop at entry if the strategy object can keep state. 'No change' must be applied per coin: when one coin enters or exits, keep the other coin's current weight, i.e. return its current drifted weight, not its entry weight. If both coins signal at the same decision time, size each independently. If ATR is 0, treat d as tiny so the 0.5 cap binds. The 'close' decision at 24:00 UTC completes the 20:00-24:00 bar.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 3000 60Min bars needs 2256 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rsi-reversion-crypto-kalwar-2026 --match yes` (or `--match no --note "..."`)
