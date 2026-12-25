# Slow-to-React Altcoins: Price Delay Long-Short in Crypto (`crypto-price-delay-hou-2005`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Market Frictions, Price Delay, and the Cross-Section of Expected Returns (Kewei Hou, Tobias J. Moskowitz, 2005). https://doi.org/10.1093/rfs/hhi023
- Found by: openalex (`doi:10.1093/rfs/hhi023#crypto-price-delay`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto price delay: Apply the delay measure to liquid altcoin pairs (ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, XMR-USD, DASH-USD, ETC-USD and similar), with BTC-USD as the market, weekly returns and 4 weekly lags over the past 52 weeks. Each month, go long the most delayed third and short the least delayed third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The price delay measure needs only weekly prices of each coin and of a market proxy, so it can be computed from free daily crypto data. It applies the signal to a different asset class from the stock-based main entry, though it is a loose transfer of an abstract-only paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Index the weekly closes by position on the daily crypto calendar: iloc[-1 - 7*j] for j = 0..56, which needs at least 393 rows; with fewer, return all zeros. Do not forward-fill across missing data: a coin with a NaN at any of the 57 points is ineligible. Use numpy.linalg.lstsq with an intercept column. Skip a coin if its total sum of squares is 0. Clip D to [0, 1] against rounding error. Break ties in D by ticker name so the result is deterministic. The long and short groups cannot overlap because k = floor(N/3). Always return weight 0 for BTC-USD.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-price-delay-hou-2005 --match yes` (or `--match no --note "..."`)
