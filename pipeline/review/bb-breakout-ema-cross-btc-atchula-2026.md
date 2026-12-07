# Bitcoin Hourly Bollinger Breakout with EMA 50/200 Trend Filter (`bb-breakout-ema-cross-btc-atchula-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Evaluating Technical Trend Filters for a Bollinger Band Breakout-and-Reversal Strategy Across Multiple Timeframes Empirical comparison of seven technical trend filters across five BTCUSD timeframes 15 October 2026 (Venkata Maheswara Rao Atchula, Pawan Kumar Pareek, 2026). https://doi.org/10.21203/rs.3.rs-11526322/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-11526322/v1`); text used: open-access PDF (https://www.researchsquare.com/article/rs-11526322/latest.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The core rule uses only hourly BTC closes: a 20-bar Bollinger close breakout, gated by an EMA(50)/EMA(200) crossover filter, with stop-and-reverse exits. The engine's intraday crypto mode (Coinbase BTC-USD, 60-minute bars) can implement it directly.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Sharpe is not reported. Section 7.2 gives the 1-hour MA Crossover result: net profit $28,300.30, profit factor 1.579, 30 trades, 14 Oct 2025 to 15 Oct 2026.

## Notes from extraction to coding
Use 60-minute bars, deciding at every hourly decision time in UTC. Compute the EMAs with pandas ewm(span=N, adjust=False) over all hourly closes available in the history window; the longer the history, the closer to Pine's values. Use a ddof=0 standard deviation. Determine the current position from the engine's existing position state, not from internal memory. Return no change unless a filtered signal calls for the opposite (or a new) position. A long signal while already long is no change; a long signal while short means target +1.0. Skip decisions until at least 200 hourly closes exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bb-breakout-ema-cross-btc-atchula-2026 --match yes` (or `--match no --note "..."`)
