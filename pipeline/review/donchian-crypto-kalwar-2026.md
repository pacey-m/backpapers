# 4-Hour Donchian Breakout on Bitcoin and Ether (`donchian-crypto-kalwar-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182`); text used: full text (https://zenodo.org/records/24689183/files/tradingresearch.pdf), read in memory, references and proofs removed (2,067 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main strategy, a long-only 4-hour Donchian breakout on Bitcoin and Ether with fixed parameters for each coin, needs only intraday prices. These are available for BTC-USD and ETH-USD.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.5, annual return: None, annual vol: None
- Where: Table I: out-of-sample (1 Jan 2024 to late Nov 2026), long-only 4h Donchian on BTC (100/20, 2 ATR). The same table gives 0.96 for ETH (55/50, 2 ATR). The paper reports no figure for the two coins combined.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.B, Strategies); our own choice: Building the 4-hour bars from 60-minute bars with UTC alignment.
- Rule 2: found in the paper (Section VI, Testnet-only paper trading (also Table I))
- Rule 3: our own choice: ATR length of 14 bars and Wilder smoothing.
- Rule 4: found in the paper (Section III.B, Strategies)
- Rule 5: found in the paper (Section III.C, Execution model); our own choice: Half of the portfolio per coin, and the signal close as the entry-price proxy.
- Rule 6: found in the paper (Section III.C, Execution model); our own choice: Hourly stop checks and the ATR taken from the signal bar.
- Rule 7: found in the paper (Section III.B, Strategies)
- Rule 8: found in the paper (Section VI, Testnet-only paper trading); our own choice: The estimate of time spent flat.

## Notes from extraction to coding
Decision times are every full hour in UTC: "01:00" to "23:00" plus "close" (24:00). The 4-hour signal logic runs only at 04:00, 08:00, 12:00, 16:00, 20:00 and close; the other hours check stops only.

Aggregate 60-minute bars into 4-hour bars (first open, max high, min low, last close). Use only completed blocks. If some hours are missing, build the bar from those available.

The channels need N+1 completed 4-hour bars (101 for BTC). Run the Wilder ATR over several hundred bars so it has converged, seeded with the simple mean of the first 14 true ranges.

Stop: recover the signal-bar ATR as the ATR of the last 4-hour bar completed at or before the entry decision (the entry time minus the one-minute fill delay). Only consider 60-minute bars that start at or after the fill, so that pre-entry lows never trigger the stop.

If a stop fires at a 4-hour boundary, do not re-enter that coin at the same decision.

When nothing changes, return "no change". When one coin trades while the other is held, leave the held coin's position as it is (pass its current weight, not a newly sized one). There is no initial position: enter only on a fresh qualifying close.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 3000 60Min bars needs 2256 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review donchian-crypto-kalwar-2026 --match yes` (or `--match no --note "..."`)
