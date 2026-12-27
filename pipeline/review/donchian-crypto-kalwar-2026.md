# 4-Hour Donchian Breakout on Bitcoin and Ether (`donchian-crypto-kalwar-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a Donchian channel breakout on 4-hour Bitcoin and Ether bars with stops and risk-based sizing, which the engine's intraday crypto data can test. Channel lengths and stop distance are not given, so they are filled with standard values.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.5, annual return: None, annual vol: None
- Where: Abstract: out-of-sample (2024 to 29 November 2026) Sharpe of the 4-hour Donchian breakout on BTC alone. The same rule on ETH alone had a Sharpe of 0.96. No figure is given for a combined two-coin portfolio. The abstract's returns (BTC +13.7%, ETH +37.7%) are not stated as annualised, so they are not entered.

## Notes from extraction to coding
Derive the position state deterministically from the bar history rather than from stored variables: replay the rules from flat over a fixed trailing window (for example the last 60 days of hourly bars, or as much as is available), processing hourly steps in time order, with the stop check before the channel exit and entry at 4-hour boundaries. This gives each open trade's stop level and entry weight. Incomplete 4-hour bars must never be used. If some hourly bars are missing, build the 4-hour bar from those present and skip bars with none. True range is max(high - low, |high - previous close|, |low - previous close|). The signal bar itself is excluded from the 20-bar and 10-bar channels. The stop check starts with the first hourly bar after the signal time. Return no change unless a coin's state changed at this decision time. When one coin changes, keep the other at its current weight if the engine exposes it, otherwise at its entry weight. Do not place trades before 20 prior 4-hour bars exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review donchian-crypto-kalwar-2026 --match yes` (or `--match no --note "..."`)
