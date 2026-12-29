# 4-Hour RSI Pullback Buying on Bitcoin and Ether (`rsi-reversion-crypto-kalwar-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182#rsi-mean-reversion-on-btc-and-eth`); text used: full text (https://zenodo.org/records/24689183/files/tradingresearch.pdf), read in memory, references and proofs removed (2,067 characters)
- One of several strategies in this paper: RSI mean reversion on BTC and ETH: Long-only mean reversion on 4-hour (or 1-hour) BTC-USD and ETH-USD bars: buy when RSI(14) falls below an oversold threshold such as 30, and exit when it rises back above a level such as 50, sized to risk 1% of equity with a stop. The paper reports that it failed out of sample, but it is a counter-trend signal that should be weakly correlated with the breakout rule.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a long-only RSI mean-reversion rule with a 200-bar EMA filter and an ATR stop on 4-hour BTC and ETH bars. It can be built from the intraday crypto data for BTC-USD and ETH-USD.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.32, annual return: None, annual vol: None
- Where: Table I, out of sample (1 Jan 2024 to late Nov 2026), BTC 4h RSI (14, 35/65, 3 ATR), long-only, BTC only. The same table gives -0.09 for ETH 4h. No combined two-coin figure is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.B, Strategies); our own choice: The equal 50/50 split between the coins
- Rule 2: found in the paper (Section III.C, Execution model); our own choice: RSI and ATR smoothing, ATR length of 14, building bars from 60-minute data
- Rule 3: found in the paper (Section III.B, Strategies; parameters in Table I)
- Rule 4: found in the paper (Section III.C, Execution model); our own choice: Using the signal close for sizing and not resizing an open position
- Rule 5: found in the paper (Section III.B, Strategies)
- Rule 6: found in the paper (Section III.C, Execution model); our own choice: Hourly checking and a fixed, non-trailing stop measured from the fill price
- Rule 7: our own choice: No re-entry on the same 4-hour close as an exit; idle capital in cash

## Notes from extraction to coding
Decision times in UTC: "01:00" through "23:00" hourly, plus "close" (24:00). A 4-hour bar is complete only at 04:00, 08:00, 12:00, 16:00, 20:00 and close. Never use a partial 4-hour bar. Aggregate open = first, high = max, low = min, close = last of the hourly bars; tolerate missing hours.

Use all the history the function receives for the EMA, RSI and ATR, and do not trade until at least 200 4-hour bars exist (more is better for convergence). Seed the EMA with alpha = 2/201. Wilder smoothing uses alpha = 1/14. If the average loss is zero, RSI = 100.

The signal bar for an open position is the last 4-hour bar closed before the entry fill; use its ATR for the stop. If the engine gives only an entry date without a time, recover the state by replaying the rules over the available bars.

When only one coin changes, keep the other coin's current weight unchanged so that it is not traded. Return 'no change' when neither coin has a signal. Do not check the stop against price bars from before the entry fill.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 2400 60Min bars needs 1656 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-reversion-crypto-kalwar-2026 --match yes` (or `--match no --note "..."`)
