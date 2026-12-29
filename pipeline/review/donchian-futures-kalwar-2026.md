# Long-Short Donchian Breakout on Multi-Asset Futures (`donchian-futures-kalwar-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182#donchian-breakout-on-multi-asset-futures`); text used: full text (https://zenodo.org/records/24689183/files/tradingresearch.pdf), read in memory, references and proofs removed (2,067 characters)
- One of several strategies in this paper: Donchian breakout on multi-asset futures: The channel breakout applied long and short on daily closes to futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F): enter on a 20-day high or low, exit on the opposite 10-day extreme, volatility-scaled, checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its Donchian breakout, including a symmetric long/short mode and 1%-risk sizing, precisely enough to apply to futures with daily closes. Daily bars and close-only prices replace its 4-hour bars with highs and lows.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.3, annual return: None, annual vol: None
- Where: Section V, 'Long/short' paragraph: out-of-sample (2024 to November 2026) Sharpe of the long/short 4-hour Donchian rule on BTC. This is a different market and bar size from our futures test, and funding costs are not modelled.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.D, Selection and evaluation); our own choice: The 13 futures markets, daily bars and equal capital slices.
- Rule 2: found in the paper (Section III.B, Strategies); our own choice: ATR period of 14, Wilder smoothing and the close-only range.
- Rule 3: found in the paper (Section III.B, Strategies); our own choice: Closes instead of highs and lows; N=100 taken from the Bitcoin 4-hour selection; daily bars.
- Rule 4: found in the paper (Section III.B, Strategies); our own choice: M=20 applied to daily closes; same-day reversal.
- Rule 5: found in the paper (Table I, BTC 4h Donchian row); our own choice: Stops checked on daily closes only.
- Rule 6: found in the paper (Section III.C, Execution model); our own choice: Applying the 1% and the 1x cap to a 1/13 slice per market.
- Rule 7: found in the paper (Section III.C, Execution model); our own choice: Fill at the next close rather than the next open; no resizing.

## Notes from extraction to coding
Needs at least 101 closes per market before it can enter; a market with less history or a NaN stays flat. Channels exclude the current day, and breakouts are strict inequalities. Compute a as an exponential average with alpha=1/14 of |pct_change| over the available window, taking its value on the entry signal date (the session before the fill date). The stop reference is the engine's entry price (the fill close), and a is from the signal date. Keep each open position's weight equal to the value computed from a on its signal date. If that date has left the history window, keep the current weight. On a day when any market changes state, return the full weight vector, with unchanged markets at their entry weights. Return 'no change' otherwise. An exit and an opposite entry on the same day give the reversed position, with a new entry price and a. After a stop exit, the market may re-enter on a later day whenever the entry condition holds.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review donchian-futures-kalwar-2026 --match yes` (or `--match no --note "..."`)
