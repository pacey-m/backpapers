# Donchian 20/10 Channel Breakout on Multi-Asset Futures (`donchian-futures-kalwar-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Simple Rule-Based Trading Strategies on Bitcoin and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot (Muhammad Afzal Kalwar, 2026). https://doi.org/10.5281/zenodo.24689182
- Found by: openalex (`doi:10.5281/zenodo.24689182#donchian-breakout-on-multi-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Donchian breakout on multi-asset futures: The channel breakout applied long and short on daily closes to futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F): enter on a 20-day high or low, exit on the opposite 10-day extreme, volatility-scaled, checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A 20/10-day close-based channel breakout needs only daily futures prices. Applied long and short to thirteen markets, it differs from the main crypto entry in instruments and holding horizon.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Make the function stateless: on each call, rebuild each market's state by walking through the whole price window supplied, in date order, starting flat at the first session that has 20 prior closes. Do not rely on stored positions.

Compute the channels with rolling max/min shifted by one session. Drop each market's NaNs before computing channels, returns and volatility, so the windows count that market's own observations.

Prices are back-adjusted. Use them only for comparisons within the series and for simple returns. If a market has fewer than 61 valid prices, has zero or non-finite volatility, or has no price on the decision date, give it weight 0.

The divisor is always 13. Apply the per-market cap first, then the gross cap.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review donchian-futures-kalwar-2026 --match yes` (or `--match no --note "..."`)
