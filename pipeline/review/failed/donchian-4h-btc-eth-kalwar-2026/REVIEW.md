# 4-Hour Donchian Channel Breakout on Bitcoin and Ether (`donchian-4h-btc-eth-kalwar-2026`)

- Outcome: **failed** on 2026-12-06 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The best-documented rule in the abstract, a 4-hour Donchian channel breakout on BTC and ETH, needs only intraday price bars. The engine supports these for BTC-USD and ETH-USD through Coinbase 1-minute data, building 4-hour bars from 60-minute bars. Only the abstract is available, so the channel lengths, stop and sizing details are standard assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 60-minute bars and aggregate them into 4-hour bars aligned to 00:00 UTC; only use 4-hour bars that are fully complete at the decision time. For example, at the 04:00 decision the 00:00-04:00 bar is the latest completed bar, and the 'close' decision completes the 20:00-24:00 bar. Skip a coin until it has at least 21 completed 4-hour bars, enough for the 20-bar channel plus the bar being tested and the ATR. Keep per-coin state for in-position and stop price; you can rebuild it from the engine's entry date and entry price, recomputing ATR at the entry bar if needed. Weights stay fixed between signals (return 'no change'), so the sleeve fraction is not re-targeted as prices drift. If ATR is zero or NaN, skip the entry. Sum of absolute weights is at most 1.0 by construction.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: weights_sane: 2020-04-30: weight for 'BTC-USD', which is not in universe [('high', 'BTC-USD'), ('high', 'ETH-USD'), ('low', 'BTC-USD'), ('low', 'ETH-USD'), ('close', 'BTC-USD'), ('close', 'ETH-USD')]

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review donchian-4h-btc-eth-kalwar-2026 --match yes` (or `--match no --note "..."`)
