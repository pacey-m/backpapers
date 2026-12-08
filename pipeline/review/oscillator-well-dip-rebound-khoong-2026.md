# Oscillator Well: Intraday Volatility-Scaled Dip Rebound on Large-Cap Stocks (`oscillator-well-dip-rebound-khoong-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#oscillator-well-normalized-dip-rebound`); text used: arXiv HTML (https://arxiv.org/html/2612.08094)
- One of several strategies in this paper: Oscillator Well (normalized dip rebound): Long-only intraday mean-reversion on single stocks. Buy when the volatility-scaled distance of log price below its N-bar mean (z_t) is at or below -z_in, z is rising, and the bar closed up. Exit when z recovers to at least -z_out, on a flat or down bar, or after 3N bars (baseline N=40, z_in=1.5, z_out=0.25).
- Model: claude-opus-5-5
- Decision: replicate. Oscillator Well needs only OHLC bars of US stocks, and the engine's intraday mode provides 30-minute bars for these tickers. It is a dip-buying mean-reversion rule, a different signal family from the trend-gated Critical Slowing main entry, so its returns should differ.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only family-level medians (Table 2) and per-strategy medians in Figure 3, with no standalone Sharpe for Oscillator Well.

## Notes from extraction to coding
Keep per-stock state: long or flat, entry bar count, entry price. Count holding bars as completed 30-minute bars since the entry fill. The first bar of each day uses the previous day's last close for r_t and U_t. Undefined features: when flat, no entry; when long, still apply the U_t, stop and max-hold exits, and apply the z exit only when z_t is defined. Return 'no change' for stocks whose state did not change. Needs at least N+2 bars of history before the first signal. Use log prices, population of N lagged log prices for mu, and sample std of the N lagged returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review oscillator-well-dip-rebound-khoong-2026 --match yes` (or `--match no --note "..."`)
