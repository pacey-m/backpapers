# Prior Earnings-Jump Reversal into the Next Announcement (Price Proxy, Long-Short S&P 500) (`earnings-reversal-proxy-ls-milian-2015`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Unsophisticated Arbitrageurs and Market Efficiency: Overreacting to a History of Underreaction? (Jonathan A. Milian, 2015). https://doi.org/10.1111/1475-679x.12070
- Found by: openalex (`doi:10.1111/1475-679x.12070`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core signal (the previous earnings-announcement abnormal return, traded into the next announcement) needs earnings dates, which free price data does not give. A price-only proxy is possible, since earnings days show up as the largest abnormal-return jump each quarter, so I implement it with low confidence on the S&P 500 point-in-time universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only; reports a 1.59% (prior announcement abnormal return) and 1.43% (prior surprise) top-minus-bottom decile underperformance at the next announcement, no Sharpe.

## Notes from extraction to coding
Age 0 = current decision date. For a window of ages 53..73 compute |AR| and take argmax per stock (NaN-safe); then sum AR over ages e+1, e, e-1 (the day before and after in time). Use pandas with returns of the closes DataFrame; SPY column excluded from the ranking. Decile size = max(1, round(n*0.1)). If fewer than 50 valid stocks, return no change/flat. Weights: longs +0.5/k, shorts -0.5/k.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review earnings-reversal-proxy-ls-milian-2015 --match yes` (or `--match no --note "..."`)
