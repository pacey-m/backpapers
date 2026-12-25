# Macro-Forecast Momentum Across Futures (`macro-forecast-futures-chordia-2002`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Momentum, Business Cycle, and Time‐varying Expected Returns (Tarun Chordia, Lakshmanan Shivakumar, 2002). https://doi.org/10.1111/1540-6261.00449
- Found by: openalex (`doi:10.2139/ssrn.243807#macro-predicted-momentum-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Macro-predicted momentum across futures: Each month, regress each future's past weekly returns on lagged dividend yield, term spread, short rate and credit proxy, then go long the highest and short the lowest forecasts across equity index (ES=F, NQ=F, RTY=F), Treasury (ZN=F, ZB=F), energy (CL=F, NG=F), metals (GC=F, SI=F, HG=F), grain (ZC=F, ZS=F, ZW=F) and currency (6E=F, 6J=F, 6B=F, 6A=F) futures.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea of ranking assets on macro-based return forecasts can be tested on futures, with the macro variables replaced by proxies computed from futures prices. It uses a different signal and universe from a price-momentum stock strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily closes by week (for example the W-FRI period) and take the last non-missing close of each. Do not fill missing history before a market's first price. A market with fewer than 105 weekly closes is ineligible and should not block the others. Use numpy.linalg.lstsq with an intercept column, and no winsorising or shrinkage. Predictors are not standardised. Use ddof=1 for standard deviations. Drop a market whose return standard deviation is zero or not finite. Break ties by the order of the instrument list. ZT=F must always have weight 0. Back-adjusted futures prices are used only through ratios.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macro-forecast-futures-chordia-2002 --match yes` (or `--match no --note "..."`)
