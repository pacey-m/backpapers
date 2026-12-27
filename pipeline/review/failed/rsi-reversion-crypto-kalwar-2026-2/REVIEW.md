# 4-Hour RSI Oversold Bounce on Bitcoin and Ether (`rsi-reversion-crypto-kalwar-2026-2`)

- Outcome: **failed** on 2026-12-27 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182#rsi-mean-reversion-on-bitcoin-and-ether`); text used: abstract only (no open full text)
- One of several strategies in this paper: RSI mean reversion on Bitcoin and Ether: Long-or-flat BTC-USD and ETH-USD on 4-hour bars: buy when the 14-bar RSI is oversold (below 30) and sell when it recovers (above 50), with a stop and 1% risk sizing. The paper reports that this family failed out of sample.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The RSI mean-reversion rule needs only intraday BTC and ETH prices, which the engine's crypto intraday mode provides. Its oversold-buying signal is distinct from the trend and breakout families in the same paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times: "01:00" through "23:00" plus "close". Confirm how bars are timestamped (start or end) so that a 4-hour block is used only when all of its hours are complete. If a block has missing hours, build it from the hours available once its end time has passed.

Wilder smoothing: seed with the simple mean of the first 14 values, then avg = (13*avg + x)/14. RSI is 100 when average loss is 0, and 50 if both averages are 0.

The function is stateless, so recover each open trade's signal bar from the engine's entry time and entry price. The signal bar is the last 4-hour block that ended at or before the entry decision (the fill is about one minute after it; a decision at the close fills at the next day's open, so entry may be dated the following day). Recompute ATR, stop and weight from that bar.

The stop check uses only hourly bars that start at or after the entry fill.

When one coin trades, return the other coin's existing entry weight (or flat) so it is not resized.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 2500 60Min bars needs 1756 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-reversion-crypto-kalwar-2026-2 --match yes` (or `--match no --note "..."`)
