# Bollinger Lower-Band Rebound Longs on 15-Minute Crypto Bars in Six UTC Hours (`bb-lowerband-reversion-15m-liu-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: A Bollinger-Band Mean-Reversion Long Strategy on 15-Minute OKX Perpetual Futures: Signal Construction, Quality Tiers, and Out-of-Sample Decay (Junhao Liu, DeepSeek Harness, 2026). https://doi.org/10.5281/zenodo.24807120
- Found by: openalex (`doi:10.5281/zenodo.24807120`); text used: open-access PDF (https://zenodo.org/records/24807121/files/paper_en.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The rule needs only 15-minute OHLCV bars, and the engine's intraday crypto data (Coinbase 1-minute bars for BTC-USD, ETH-USD and LTC-USD) supplies them. Every signal, tier and exit parameter is stated explicitly in the paper, so it can be implemented closely. The differences are spot instead of perpetuals, three coins instead of ten, and position sizing mapped to fixed weights.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only per-trade statistics, not an annualised Sharpe ratio. Table 3, main dataset: 364 trades, mean +0.346% per trade, win rate 50.3%, PF 1.75. Table 9: per-trade Sharpe 0.310.

## Notes from extraction to coding
Use 15-minute bars with open-time labels. The bar opening at hh:00 closes at hh:15, so a decision at hh:15, hh:30, hh:45 or (hh+1):00 evaluates a bar whose open hour is hh, and the time-window check uses that open hour. Compute indicators over the available window of closed bars with sufficient warm-up: at least 96+40 bars, preferably several hundred so the Wilder smoothing and KDJ converge. Skip a coin if a 15-minute bar is missing or has zero range, and set RSV to 50 when the highest high equals the lowest low. Track entry time, entry reference price E, stop, target and bar count per position. Count bars held from the first closed bar after entry; exit when the count reaches 60. Weights for coins without a position are 0. Return 'no change' when nothing enters or exits.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bb-lowerband-reversion-15m-liu-2026 --match yes` (or `--match no --note "..."`)
