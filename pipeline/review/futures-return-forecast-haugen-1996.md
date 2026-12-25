# Multi-Characteristic Return Forecast Across Futures Markets (`futures-return-forecast-haugen-1996`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Commonality in the determinants of expected stock returns (Robert A. Haugen, Nardin L. Baker, 1996). https://doi.org/10.1016/0304-405x(95)00868-f
- Found by: openalex (`doi:10.1016/0304-405x(95)00868-f#futures-multi-characteristic-return-forecast`); text used: abstract only (no open full text)
- One of several strategies in this paper: Futures multi-characteristic return forecast: Apply the same method to CME futures (ES, NQ, RTY, ZN, ZB, CL, NG, GC, SI, HG, ZC, ZS, ZW, LE, HE, 6E, 6J, 6B, 6A, 6C): monthly pooled cross-sectional regressions on past 1, 3, 6 and 12-month returns and volatility, with trailing 12-month average slopes. Go long the highest-forecast quarter and short the lowest, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested variant applies the paper's forecasting method (cross-sectional regressions with trailing average slopes) to futures using only price-based characteristics, which daily futures settlements fully support. It trades a different asset class from the stock-based main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the month-end series by taking the last row of each calendar month in the history passed in (the last one is the decision date). At least 25 month-ends are needed: t-24 to t, because the features at t-12 look back to t-24. Use np.linalg.lstsq for the regressions. A market is included at month-end s only if it has prices at s-12 and s (and, for a regression, at s+1). Do not use any return after t: the latest regression uses features at t-1 and the return from t-1 to t. If K is 0 or N is below 10 at t, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-return-forecast-haugen-1996 --match yes` (or `--match no --note "..."`)
